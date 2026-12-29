# Design choices

These principles pull against each other. When they do:

1. The repo's existing way wins over a better one, unless changing it is the task.
2. Simple wins over flexible.
3. A little repetition wins over the wrong shared code.

## Principles as questions

| Principle | Ask | Do not |
|---|---|---|
| **KISS** | Could a new team member follow this in one read? | Compress it until it is clever |
| **YAGNI** | Who needs this today? | Add options, hooks or layers for later |
| **DRY** | If this rule changes, how many places must change with it? | Merge code that only looks alike |
| **Single responsibility** | Can I name one reason this would change? | Split until logic is scattered over many files |
| **Open/closed** | Is a second or third variant already here? | Build a plugin system for one case |
| **Liskov substitution** | Can every subtype be used without the caller checking which it is? | Inherit only to reuse code |
| **Interface segregation** | Does the caller use everything it is handed? | Pass a large object for one field |
| **Dependency inversion** | Is this rule tied to a database, clock or network it should not know about? | Add an interface for each class |

GRASP answers "where does this code go?":

| Principle | Put it |
|---|---|
| **Information expert** | with the data it needs |
| **Creator** | where the new object is owned or its data already lives |
| **Controller** | in a thin entry point that passes work on |
| **Low coupling, high cohesion** | where the fewest other things must know about it |
| **Polymorphism** | in the variants, when the same type check repeats |
| **Pure fabrication** | in a service of its own, when no domain type fits |
| **Indirection, protected variations** | behind a boundary, where change is known to happen |

Also: prefer composition to inheritance, keep decisions apart from side effects, talk to direct neighbours only, fail early, avoid surprises.

## Patterns: only with the problem in front of you

| Problem that exists now | Consider | Often enough instead |
|---|---|---|
| The same type check in several places | Strategy, State | A map from type to function |
| An outside API's shape spreading through the code | Adapter | One function that converts it |
| Hard-to-build object with many optional parts | Builder | Named or default arguments |
| Choosing which type to create, in several places | Factory | One function |
| Storage details mixed into business rules | Repository | A small module of query functions |
| Several parts must react to one event | Observer, events | Calling them directly |
| Adding logging, caching or retries around a call | Decorator, middleware | A wrapper function |
| A messy group of calls every caller repeats | Facade | One function |
| Work to queue, retry or undo | Command | A plain record and a handler |
| A failing service dragging others down | Circuit breaker | A timeout and limited retries |
| A database write and a message that must both happen | Outbox | One transaction, if one system |
| Repeated requests causing repeated effects | Idempotency key | A unique constraint |

Be slow to use Singleton: it hides dependencies and makes tests affect each other. Create the object once at startup and pass it in.

## Check before keeping an abstraction

- It has two real uses now, or it guards a boundary that really changes.
- Deleting it would make the callers worse.
- Its name says what it does without "Manager", "Helper" or "Util".

If not, inline it.
