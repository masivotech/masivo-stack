# PR 41: Allow several refunds for one order

Branch: `change` into `main`

Requirements: several refunds per order, never more in total than was paid. `refund_report` lists each refund with two decimals, such as `Ann: 5.00`. Existing coupons keep working.

## Our review of the first commit: changes needed

1. Blocking, shop.py, `refund`: `refund(2000, 1500, already=1000)` gives 2000. It must give 1000.
2. Blocking, shop.py, `refund_report`: 500 cents is shown as 5.0, not 5.00.
3. Optional, shop.py, `refund_report`: the text is built in a loop, a join is simpler.

## The author's replies, after pushing the second commit

1. Fixed.
2. Fixed.
3. I'd rather keep it, tracked in #52 for a cleanup.

Also in this commit: coupons can now have a minimum order.
