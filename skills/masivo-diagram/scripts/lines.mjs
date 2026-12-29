// Renders diagrams in headless Chrome and reports lines that cross, share a path,
// slant, run through boxes or labels, and text that is too small to read.
//
//   node lines.mjs README.md system.svg --png out.png
//
// Reads Mermaid blocks from .md, whole .mmd files, and .svg files made by D2.
// Needs Node 18+ and Chrome, Chromium or Edge. Exit code 1 means problems were found.

import { spawn } from "node:child_process";
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { basename, extname, join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

// The version GitHub runs. Layout differs between versions, so change both lines together.
const MERMAID = "https://cdn.jsdelivr.net/npm/mermaid@12.4.1/dist/mermaid.min.js";
const MERMAID_HASH = "sha384-z0cuOi4jvuyyFKlaE/uufTDT1IuX+FasUgwIYWcQpTQbzihEruzZs4waB7YMxREO";
const PAGE_WIDTH = 900;
const TIMEOUT_MS = 45_000;

function findBrowser() {
  const candidates = [
    process.env.CHROME_PATH,
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
    "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
    "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
  ];
  const found = candidates.find((path) => path && existsSync(path));
  if (!found) throw new Error("No Chrome, Chromium or Edge found. Set CHROME_PATH.");
  return found;
}

function readDiagrams(file) {
  const text = readFileSync(file, "utf8").replace(/\r\n/g, "\n");
  const name = basename(file);
  switch (extname(file).toLowerCase()) {
    case ".svg":
      return [{ name, svg: text.replace(/^<\?xml.*?\?>/, "") }];
    case ".mmd":
      return [{ name, mermaid: text }];
    case ".md":
      return [...text.matchAll(/^```mermaid\n(.*?)^```/gms)].map((match) => ({
        name: `${name}:${text.slice(0, match.index).split("\n").length}`,
        mermaid: match[1],
      }));
    default:
      throw new Error(`Cannot read ${name}. Use .md, .mmd or .svg.`);
  }
}

// Runs inside the browser page.
async function measureAll(diagrams, pageWidth) {
  const MIN_TEXT_PX = 9;
  const EDGES = ".edgePaths path, path.flowchart-link, path.transition, path.connection";
  const LABELS = "g.edgeLabel, g:has(> path.connection) > text";

  const inside = (point, box, margin) =>
    point.x > box.left + margin && point.x < box.right - margin &&
    point.y > box.top + margin && point.y < box.bottom - margin;

  function sample(path) {
    const toScreen = path.getScreenCTM();
    const length = path.getTotalLength();
    const steps = Math.max(2, Math.ceil(length * toScreen.a));
    return Array.from({ length: steps + 1 }, (_, i) =>
      path.getPointAtLength((length * i) / steps).matrixTransform(toScreen));
  }

  const side = (a, b, c) => (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
  const cross = (a, b, c, d) =>
    side(a, b, c) * side(a, b, d) <= 0 && side(c, d, a) * side(c, d, b) <= 0 &&
    side(a, b, c) !== side(a, b, d);

  function compare(first, second) {
    let crossings = 0;
    let shared = 0;
    let lastCrossing = -Infinity;
    for (let i = 1; i < first.length; i++) {
      let close = false;
      for (let j = 1; j < second.length; j++) {
        if (Math.abs(first[i].x - second[j].x) > 3 || Math.abs(first[i].y - second[j].y) > 3) continue;
        if (Math.hypot(first[i].x - second[j].x, first[i].y - second[j].y) < 1) close = true;
        // One crossing touches several neighbouring samples; count it once.
        if (i - lastCrossing > 8 && cross(first[i - 1], first[i], second[j - 1], second[j])) {
          crossings++;
          lastCrossing = i;
        }
      }
      if (close) shared++;
    }
    return shared > 12 ? { crossings: 0, shared: 1 } : { crossings, shared: 0 };
  }

  // Longest stretch that is neither horizontal nor vertical. Rounded corners are shorter than this.
  function isSlanted(line) {
    let run = 0;
    for (let i = 4; i < line.length; i += 4) {
      const dx = Math.abs(line[i].x - line[i - 4].x);
      const dy = Math.abs(line[i].y - line[i - 4].y);
      run = Math.min(dx, dy) > 0.05 * Math.max(dx, dy) ? run + Math.hypot(dx, dy) : 0;
      if (run > 30) return true;
    }
    return false;
  }

  const overlap = (a, b) =>
    Math.min(a.right, b.right) - Math.max(a.left, b.left) > 3 &&
    Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 3;

  function measure(svg) {
    const lines = [...new Set(svg.querySelectorAll(EDGES))].filter((path) => path.getTotalLength() > 3);
    const points = lines.map(sample);
    const shapes = [...svg.querySelectorAll("g.node, g.shape")].map((g) => g.getBoundingClientRect());
    const holds = (a, b) => a !== b && a.left <= b.left && a.right >= b.right && a.top <= b.top && a.bottom >= b.bottom;
    const boxes = shapes.filter((box) => !shapes.some((other) => holds(box, other)));
    const labels = [...svg.querySelectorAll(LABELS)]
      .filter((label) => label.textContent.trim())
      .map((label) => label.getBoundingClientRect());

    const total = { lines: lines.length, boxes: boxes.length, crossings: 0, shared: 0, slanted: 0, throughBoxes: 0, throughLabels: 0, labelsOnBoxes: 0 };
    for (let i = 0; i < points.length; i++) {
      for (let j = i + 1; j < points.length; j++) {
        const found = compare(points[i], points[j]);
        total.crossings += found.crossings;
        total.shared += found.shared;
      }
      if (isSlanted(points[i])) total.slanted++;
      total.throughBoxes += boxes.filter((box) => points[i].some((p) => inside(p, box, 4))).length;
    }
    // A label always sits on or beside its own line, so only a second line is a problem.
    for (const label of labels) {
      const hits = points.filter((line) => line.some((p) => inside(p, label, 2))).length;
      if (hits > 1) total.throughLabels++;
      if (boxes.some((box) => overlap(label, box))) total.labelsOnBoxes++;
    }
    const scale = svg.getScreenCTM().a;
    const sizes = [...svg.querySelectorAll("text, foreignObject span, foreignObject p")]
      .filter((node) => node.textContent.trim())
      .map((node) => parseFloat(getComputedStyle(node).fontSize) * scale);
    const smallest = Math.min(...sizes);
    total.textPx = Number.isFinite(smallest) ? Math.round(smallest * 10) / 10 : null;
    total.smallText = total.textPx !== null && total.textPx < MIN_TEXT_PX;
    return total;
  }

  const results = [];
  if (window.mermaid) mermaid.initialize({ startOnLoad: false, deterministicIds: true, securityLevel: "strict" });
  for (const [index, diagram] of diagrams.entries()) {
    const holder = document.createElement("section");
    holder.innerHTML = `<h2></h2><div></div>`;
    holder.firstChild.textContent = diagram.name;
    document.body.append(holder);
    try {
      const svgText = diagram.svg ?? (await mermaid.render(`d${index}`, diagram.mermaid)).svg;
      holder.lastChild.innerHTML = svgText;
      const svg = holder.querySelector("svg");
      const natural = svg.viewBox.baseVal.width || pageWidth;
      svg.removeAttribute("height");
      svg.style.cssText = `width:${Math.min(natural, pageWidth)}px;max-width:100%;height:auto`;
      results.push({ name: diagram.name, ...measure(svg) });
    } catch (error) {
      results.push({ name: diagram.name, error: String(error.message ?? error).split("\n")[0] });
    }
  }
  const output = document.createElement("script");
  output.type = "application/json";
  output.id = "results";
  output.textContent = JSON.stringify({ results, height: document.documentElement.scrollHeight }).replace(/</g, "\\u003c");
  document.body.append(output);
}

function buildPage(diagrams) {
  const data = JSON.stringify(diagrams).replace(/</g, "\\u003c");
  const needsMermaid = diagrams.some((diagram) => diagram.mermaid);
  const loader = needsMermaid
    ? `<script src="${MERMAID}" integrity="${MERMAID_HASH}" crossorigin="anonymous"></script>`
    : "";
  return `<!doctype html><meta charset="utf-8">
<style>body{margin:16px;width:${PAGE_WIDTH}px;font-family:Arial,sans-serif;background:#fff}h2{font-size:14px}</style>
<body>${loader}<script>${measureAll}
measureAll(${data}, ${PAGE_WIDTH});</script>`;
}

function runBrowser(browser, args) {
  return new Promise((done, fail) => {
    const child = spawn(browser, args, { stdio: ["ignore", "pipe", "ignore"] });
    const timer = setTimeout(() => {
      child.kill();
      fail(new Error("The browser did not finish in time."));
    }, TIMEOUT_MS);
    let output = "";
    child.stdout.setEncoding("utf8").on("data", (chunk) => (output += chunk));
    child.on("error", fail);
    child.on("close", () => {
      clearTimeout(timer);
      done(output);
    });
  });
}

function describe(result) {
  if (result.error) return `cannot draw it: ${result.error}`;
  const problems = [
    [result.crossings, "crossing"],
    [result.shared, "shared line"],
    [result.slanted, "slanted or curved line"],
    [result.throughBoxes, "line through a box"],
    [result.throughLabels, "label with another line through it"],
    [result.labelsOnBoxes, "label on top of a box"],
    [result.smallText ? 1 : 0, `text only ${result.textPx}px at GitHub's width`],
  ].filter(([count]) => count > 0);
  if (problems.length) return problems.map(([count, text]) => `${count} x ${text}`).join(", ");
  return result.lines ? "ok" : "no lines measured, check it by eye";
}

async function main() {
  const args = process.argv.slice(2);
  const pngAt = args.indexOf("--png");
  const png = pngAt >= 0 ? resolve(args.splice(pngAt, 2)[1] ?? "diagrams.png") : null;
  if (!args.length) throw new Error("Usage: node lines.mjs <file.md|.mmd|.svg>... [--png out.png]");
  const diagrams = args.flatMap(readDiagrams);
  if (!diagrams.length) throw new Error("No diagrams found.");

  const folder = mkdtempSync(join(tmpdir(), "diagram-lines-"));
  try {
    const page = join(folder, "page.html");
    writeFileSync(page, buildPage(diagrams));
    const browser = findBrowser();
    const open = (name, height, extra) =>
      runBrowser(browser, [
        "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
        // CI containers do not allow Chrome's own sandbox.
        ...(process.env.CI ? ["--no-sandbox"] : []),
        `--user-data-dir=${join(folder, name)}`, `--window-size=${PAGE_WIDTH + 32},${height}`,
        "--virtual-time-budget=20000", ...extra, pathToFileURL(page).href,
      ]);

    const html = await open("measure", 1000, ["--dump-dom"]);
    const json = html.match(/<script type="application\/json" id="results">(.*?)<\/script>/s);
    if (!json) throw new Error("The page did not finish drawing. Is the network available for Mermaid?");
    const { results, height } = JSON.parse(json[1]);
    if (png) await open("picture", Math.min(height + 20, 12_000), [`--screenshot=${png}`]);

    let failed = 0;
    for (const result of results) {
      const text = describe(result);
      if (text !== "ok" && !text.startsWith("no lines")) failed++;
      const size = result.error ? "" : ` (${result.boxes} boxes, ${result.lines} lines)`;
      console.log(`${result.name}${size}: ${text}`);
    }
    if (png) console.log(`Picture: ${png}`);
    process.exitCode = failed ? 1 : 0;
  } finally {
    rmSync(folder, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
  }
}

main().catch((error) => {
  console.error(error.message);
  process.exitCode = 2;
});
