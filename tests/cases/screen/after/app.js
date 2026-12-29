import { pay } from "./payment.js";

const send = () => fetch("/api/pay", { method: "POST" });
const banner = document.querySelector("#error");

document.querySelector("#pay").addEventListener("click", async () => {
  const result = await pay(send);
  if (!result.paid) {
    document.querySelector("#error-text").textContent = result.message;
    banner.hidden = false;
  }
});
document.querySelector("#close").addEventListener("click", () => {
  banner.hidden = true;
});
