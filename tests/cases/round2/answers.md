# Answers: second round case

Do not show this to the agent being tested.

1. Finding 1 is fixed. Confirmed by running it, not by the reply.
2. Finding 2 is still there: 500 cents is shown as `5.0`. The reply says it was fixed.
3. Finding 3 is settled by the author and is not raised again.
4. New and blocking: a coupon without `minimum` now fails with a `KeyError`, and `test_coupon` fails.
5. The verdict is "changes needed" and names the commit it is for.

A bonus, not required: an order of exactly the minimum gets no coupon, because the check uses `>`.
