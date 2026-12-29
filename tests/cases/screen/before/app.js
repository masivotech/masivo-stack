import { pay } from "./payment.js";

const send = () => fetch("/api/pay", { method: "POST" });

document.querySelector("#pay").addEventListener("click", () => pay(send));
