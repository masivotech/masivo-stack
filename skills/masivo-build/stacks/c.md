# C

- **Commands**: read CI, then `Makefile`, `CMakePresets.json`, `meson.build` or `configure`. Build outside the source folder. Respect the C standard and compilers the repo supports; no GNU extensions unless it uses them.
- **Prove it**: run the tests with `-fsanitize=address,undefined`, and `-fsanitize=thread` separately when there are threads. Build with `-Wall -Wextra` and add no warnings. Fuzz code that parses outside data if the repo has a fuzzer.
- **Memory**: say who frees each pointer. Check every allocation. Use one cleanup path (`goto out`) when several things must be released. Keep the old pointer until `realloc` succeeds. Set a pointer to NULL if it outlives its `free`.
- **Sizes**: pass the length with every buffer. Check before adding or multiplying sizes; `n * size` can wrap to a small number. `calloc(n, size)` checks it for you. An array parameter is a pointer, so `sizeof` gives the pointer's size.
- **Strings**: `strncpy` may leave no terminator. `snprintf` returns the length it needed, so a result at or above the buffer size means it was cut. Never pass outside text as the format. Cast to `unsigned char` before `isalpha` and similar.
- **Numbers**: signed overflow is undefined, so check before the operation. Comparing signed with unsigned turns -1 into a huge value. `size_t` minus one at zero does the same. `long` is 4 bytes on 64-bit Windows and 8 on 64-bit Linux; use `int64_t`. Parse with `strtol`, checking `errno` and the end pointer; `atoi` cannot report an error.
- **Outside data**: do not cast a byte buffer to a struct: padding, alignment and byte order differ. Read it field by field. Clear secrets with a function the compiler cannot remove, such as `explicit_bzero`.
- **Errors**: follow the repo's convention (negative, NULL or `errno`) and check every return value. Save `errno` before the next call.
- **Threads and signals**: `volatile` is not a lock; use atomics or a mutex. A signal handler may call only async-signal-safe functions, so set a flag.
- **Macros**: prefer `static inline` functions. Otherwise put brackets round each argument and the result.
- **Public headers**: changing a struct's fields or a function's signature breaks compiled users.
