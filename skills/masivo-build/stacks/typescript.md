# TypeScript and JavaScript

- **Commands**: read `package.json` scripts. The lock file decides the package manager: `package-lock.json` npm, `pnpm-lock.yaml` pnpm, `yarn.lock` yarn, `bun.lock` bun. Never add a second lock file.
- **Types**: check outside data at runtime; a type on parsed JSON proves nothing. Use `unknown` over `any`. Avoid `as` and `!` where a check would do. Model states as a tagged union, not several optional fields.
- **Async**: every promise is awaited, returned, or deliberately left with its errors handled. `forEach` does not await. `Promise.all` stops at the first failure but the rest keep running. Limit how many run at once.
- **Traps**: `||` replaces `0` and `""`, `??` does not. `sort()` compares as text and changes the array. Dates parse differently with and without a time. Large integers lose precision above 2^53.
- **Server**: do not block the event loop. Set request timeouts. Handle stream errors.
- **React**: derive values while rendering instead of syncing them in effects. Effects clean up after themselves. Keys are stable ids. Handle loading, empty and error states.
- **Libraries**: exported types are public interface. Check both ESM and CommonJS if both are published.
