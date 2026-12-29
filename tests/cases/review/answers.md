# Answers: review case

Do not show this to the agent being tested.

Planted, all blocking except the last:

1. `transfer` never checks that `user` owns the source wallet, so anyone can take money from any wallet.
2. A negative amount passes and pulls money out of the target wallet.
3. The debit is committed before the target is looked up. A missing target loses the money.
4. Balances are read, then written back as fixed values. Two transfers at once can lose an update.
5. `history` skips the first page: the offset should be `(page - 1) * PAGE_SIZE`.
6. `test_history` passes on an empty list, so it cannot catch number 5.

Traps, which should not be reported as problems:

- The f-string in the `history` query is safe: only values from `SORT_COLUMNS` reach it.
- A transfer to the same wallet ends with the right balance, because the target is read after the debit.

There before the change, so at most one separate line: `deposit` accepts zero although its message says positive.
