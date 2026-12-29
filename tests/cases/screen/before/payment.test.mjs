import assert from "node:assert/strict";
import test from "node:test";
import { pay } from "./payment.js";

test("reports a payment", async () => {
  assert.deepEqual(await pay(async () => ({ ok: true })), { paid: true });
});
