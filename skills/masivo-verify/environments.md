# Getting it to run

## Look before asking

- The repo's own setup: README, contributing guide, CI files, dev container, compose file, `.env.example`.
- What this machine has: container engine, emulators, simulators, connected phones, browsers.
- A preview deployment for the PR. Confirm it was built from the head commit.

If the branch holds only part of an app, ask for the full project. A small test app proves the part, not the product; say which one you ran.

Set up what the repo documents. Ask before installing system tools, creating a VM or using a paid service.

## Options

| To run | Use | Needs |
|---|---|---|
| Web, API, command line | Local run or container | Usually nothing more |
| Another operating system | VM or container | For macOS, a Mac |
| Untrusted code | Throwaway VM or container, no credentials | |
| Android | Emulator, or a real phone | Android SDK; a phone needs developer options on |
| iPhone, iPad | Simulator, or a real device | A Mac with Xcode |
| Touch, camera, notifications, speed, battery | Real device | Emulators do not show these faithfully |
| Screen reader | Real device | The iPhone simulator has no VoiceOver. Its caption panel shows the speech as text, so a screenshot can prove it. |
| Crash, memory fault, race, wrong value deep inside | A debugger | See below |
| Payments, mail, other services | The provider's test mode | The user sets the test keys. Never ask for them in chat. |

## Phones: Twin

[Twin](https://github.com/ovitrif/twin) shows a real phone on the computer and lets an agent see and control it. The app needs an Apple silicon Mac; the command line also runs on Linux, for Android only. iPhones need Xcode 27, a USB cable, and iOS 27 or later with Developer Mode on.

With the mirror window open:

```bash
twin status --json              # which phones are connected
twin session start review-<n>   # keeps screenshots, logs and actions together
twin ui android --json          # what is on the screen, with positions
twin tap android <x> <y>
twin wait --for screen          # wait until it stops changing
twin shot android               # prints the path of the screenshot
twin logs android --tail 80
twin session stop
```

Use `iphone` in place of `android` for an iPhone. Its own skill has more: `npx skills add ovitrif/ostack --skill twin -g`.

On Windows, or without Twin: use an emulator, or [scrcpy](https://github.com/Genymobile/scrcpy) to see the phone and `adb` to control it (`adb exec-out screencap -p > shot.png`).

## Inside a running program: Petard

[Petard](https://github.com/guzino/petard) runs a program under a real debugger in a Linux sandbox, so you can stop it and read real values. Use it when the output is wrong and the reason is not visible from outside. It needs Docker on an x86_64 machine, not an Apple silicon Mac, and handles C, C++, Rust, Go, Python and Node.

Agents connect to it over MCP; the setup is in its docs. Only a person can approve a change there. Keep its ports on the local machine, because they have no login.

Without it: gdb or lldb for native code, the language's own debugger, sanitizers for memory faults and races, or browser developer tools.

## Asking the user

Ask once, for everything missing, with a recommendation:

```markdown
I can't review this yet, because I can't run <what> here. Nothing has been posted.

**Needed for**: <requirement numbers, in words>
**Recommended**: <one setup, and why>
1. <step>
2. <step>
**Or**: <one alternative>

Checked so far: <what was run, or "nothing">
Tell me when it's ready and I'll start with <first check>.
```

Give exact steps for the user's own system. When they say it is ready, confirm it yourself before continuing: the device answers, the app opens, and it is the right version.
