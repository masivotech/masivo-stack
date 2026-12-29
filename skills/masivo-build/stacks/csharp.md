# C# and .NET

- **Commands**: read `global.json`, `Directory.Build.props` and CI. Usually `dotnet build -warnaserror`, `dotnet test`, `dotnet format --verify-no-changes`. With `Directory.Packages.props`, versions go there. Build every target framework listed.
- **Nulls**: keep nullable checks on and avoid `!`. They exist only at compile time: JSON can still put null in a non-null property. Use `required` or validate at the edge.
- **Async**: await all the way up; `.Result` and `.Wait()` can deadlock. No `async void` except event handlers, because the caller cannot catch its errors. Pass the `CancellationToken` on. `await Task.WhenAll` throws only the first error; the rest are on the task. Follow the repo on `ConfigureAwait(false)`; it matters most in libraries.
- **Lifetimes**: `using` or `await using` for anything disposable. Reuse `HttpClient` through `IHttpClientFactory` or one instance with `PooledConnectionLifetime`. A singleton must not hold a scoped service. Unsubscribe from events on objects that live longer.
- **Errors**: rethrow with `throw;`, not `throw ex;`, which loses where it started. Catch specific types. An error in an unawaited task disappears.
- **LINQ**: a query runs again each time it is read; call `ToList()` once if it is read twice. `FirstOrDefault` on numbers gives 0, not "missing".
- **Traps**: a struct taken from a list is a copy, so changing it changes nothing. `default` skips a struct's constructor. Records compare lists by identity, and `with` shares them. An enum can hold an undefined number. `int` overflows silently outside `checked`. `Math.Round(2.5)` is 2.
- **Text, money, time**: `StringComparison.Ordinal` for keys and `InvariantCulture` for stored numbers: "1,5" is 1.5 in German and 15 in invariant. `decimal` for money. `DateTimeOffset` for moments; `DateTime` equality ignores the time zone kind.
- **EF Core**: a `DbContext` serves one operation at a time and is not thread-safe. Load related data in the query, not in a loop. `AsNoTracking` for read-only queries. Read the generated migration before keeping it.
- **Libraries**: changing a public signature, even adding an optional parameter, breaks compiled callers.
