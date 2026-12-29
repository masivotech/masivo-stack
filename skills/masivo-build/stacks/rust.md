# Rust

- **Commands**: read CI for the exact feature flags. Usually `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, `cargo test`. Respect `rust-version` and the workspace layout.
- **Errors**: return `Result` in libraries. Use `unwrap` only where failure is impossible, and say why in an `expect` message. Follow the repo's error crate. Add context where the error crosses a boundary.
- **Ownership**: borrow in arguments (`&str`, `&[T]`), return owned values. A `clone` added to satisfy the compiler is a sign to rethink ownership; a cheap or clear one is fine.
- **Types**: use enums for states and newtypes for ids and units. Match all variants of your own enums without `_`, so adding one shows every place to update.
- **Async**: never hold a blocking lock across `.await`. Move blocking work off the runtime. A dropped future stops at its last `.await`, so check what is left half done.
- **Traps**: `as` silently truncates; use `try_from`. Integer overflow panics in debug and wraps in release. Slicing a string by bytes can panic inside a character.
- **Unsafe**: avoid it. If needed, keep it small and write a `SAFETY:` comment with the conditions it relies on.
- **Public crates**: adding a public enum variant or struct field can break users. Check semver.
