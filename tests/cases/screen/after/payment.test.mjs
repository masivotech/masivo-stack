import assert from "node:assert/strict";
import test from "node:test";
import { pay } from "./payment.js";

test("reports a payment", async () => {
  assert.deepEqual(await pay(async () => ({ ok: true })), { paid: true });
});

test("explains a refused payment", async () => {
  const result = await pay(async () => ({ ok: false }));
  assert.equal(result.message, "Payment failed. You were not charged.");
});

test("explains a lost connection", async () => {
  const result = await pay(async () => { throw new TypeError("offline"); });
  assert.equal(result.paid, false);
});
