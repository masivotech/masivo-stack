# Kotlin

- **Commands**: use the wrapper, `./gradlew`, never a global Gradle. Take the tasks from CI, often `check`, `ktlintCheck`, `detekt`. On Android, also `lint` and `connectedAndroidTest` on a device. Add versions where the repo keeps them, such as `libs.versions.toml`.
- **Nulls**: avoid `!!`; use `?:` with a clear result or error. Values from Java have no null check, so give them an explicit type at the edge. `x?.let { } ?: other` also runs `other` when the block returns null.
- **Types**: sealed types for states, with `when` and no `else`, so adding one shows every place to update. Value classes for ids and units. `val` and read-only types by default.
- **Coroutines**: start work in a scope that ends with its owner, not `GlobalScope`. Pass dispatchers in so tests can replace them. Move blocking calls to `Dispatchers.IO`. One failed child cancels its siblings unless a supervisor scope is used.
- **Cancellation**: `runCatching` and `catch (e: Exception)` around a suspend call also catch cancellation, and the code carries on. Rethrow `CancellationException`. A long loop needs `ensureActive()`. Suspending in `finally` needs `withContext(NonCancellable)`.
- **Flow**: a cold flow runs again for each collector. `StateFlow` skips equal values and may skip fast ones, so do not use it for events that must all arrive.
- **Traps**: `copy()` shares nested mutable objects. Arrays in a data class compare by identity. A `List` can still change if someone holds the mutable one. A sequence recomputes on every pass. `return` inside `forEach { }` leaves the whole function. An open function called from a constructor sees unset fields.
- **Android**: collect UI state with the lifecycle in mind (`collectAsStateWithLifecycle`, `repeatOnLifecycle`). Check rotation, process death and going to the background. Keep work out of composables; use `remember` and effects, with stable keys in lists.
- **Libraries**: a new property on a public data class breaks compiled callers. Run the repo's API check if it has one.
- **Tests**: `runTest` with a test dispatcher, not real delays.
