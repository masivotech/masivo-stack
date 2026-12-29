# Java

- **Commands**: use the wrapper, `./mvnw` or `./gradlew`. Take the goals from CI, often `verify` or `check`, plus the formatter (`spotless`, `checkstyle`). Use only features of the version set in the build (`release`, `toolchain`), not of the installed JDK.
- **Types**: records for plain data, sealed types for states, where the version allows. Records do not copy: a list inside stays shared unless you use `List.copyOf`. `equals` needs a matching `hashCode`.
- **Nulls**: follow the repo's annotations. Return an empty collection, not null. `Optional` is for return values. `orElse(f())` always runs `f`; `orElseGet` does not.
- **Errors**: try-with-resources for anything that closes. Keep the cause when wrapping. No `return` in `finally`; it hides the exception. After catching `InterruptedException`, rethrow it or call `Thread.currentThread().interrupt()`.
- **Threads**: an error in a task given to `submit` stays silent until `get()`. Shut down every executor. Do not pool virtual threads. Before Java 24 they block their carrier thread when they wait inside `synchronized`.
- **Traps**: `==` on boxed numbers works only for small values. A null boxed value throws when unboxed, also inside `a ? b : c`. `int` overflows silently; use `Math.addExact`. `list.remove(1)` removes by index. Removing inside a for-each throws or silently skips an element; use `removeIf`. `Collectors.toMap` throws on duplicate keys and null values.
- **Money and text**: build `BigDecimal` from text, not `double`, and compare with `compareTo`; `equals` treats 1.0 and 1.00 as different. Pass a charset (before Java 18 the default depends on the machine) and `Locale.ROOT` for case changes in keys.
- **Time**: `Instant` for moments, `ZonedDateTime` for local clock times. An hour can be missing or repeated when clocks change.
- **Spring**: `@Transactional` does nothing when a method calls another in the same object, and by default does not roll back on checked exceptions. Keep network calls out of transactions.
- **Tests**: the repo's JUnit version and assertion library. Parametrize cases that differ only in data.
