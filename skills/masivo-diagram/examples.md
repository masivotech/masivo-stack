# Examples

## Parts of a system

```mermaid
---
title: Order service - main parts
---
flowchart LR
    customer(["Customer"])
    web["Web shop<br/>shows products, takes orders<br/><i>React</i>"]
    api["Order API<br/>checks and stores orders<br/><i>Python</i>"]
    db[("Orders<br/><i>PostgreSQL</i>")]
    worker["Mail worker<br/>sends confirmations<br/><i>Python</i>"]
    mail["Mail provider<br/>outside our control"]

    customer -->|places order| web
    web -->|sends order, HTTPS| api
    api -->|saves order, SQL| db
    worker -->|reads unsent orders, SQL| db
    worker -->|sends mail, HTTPS| mail

    classDef outside fill:#e5e7eb,stroke:#4b5563,color:#111827,stroke-dasharray:4 3
    class mail outside
```

Dashed grey: run by someone else.

## Order of events

```mermaid
sequenceDiagram
    title Retry after a lost reply - no double charge
    participant App
    participant API as Payment API
    participant DB as Database

    App->>API: pay order 42, key K1
    API->>DB: save charge with K1
    DB-->>API: saved
    API--xApp: reply lost
    App->>API: pay order 42, key K1
    API->>DB: look up K1
    DB-->>API: already charged
    API-->>App: 200, first result
```

## States

```mermaid
---
title: Life of an order
---
stateDiagram-v2
    [*] --> Draft
    Draft --> Paid: payment accepted
    Draft --> Cancelled: customer cancels
    Paid --> Shipped: parcel handed over
    Paid --> Refunded: refund approved
    Shipped --> [*]
    Cancelled --> [*]
    Refunded --> [*]
```

## What changed

```mermaid
---
title: Before - the page waits for the mail provider
---
flowchart LR
    a["Order API"] -->|saves order| b[("Orders")]
    a -->|sends mail and waits| c["Mail provider"]
```

```mermaid
---
title: After - mail is sent in the background
---
flowchart LR
    a["Order API"] -->|saves order| b[("Orders")]
    d["Mail worker"] -->|reads unsent orders| b
    d -->|sends mail| c["Mail provider"]
    classDef new fill:#bbf7d0,stroke:#15803d,color:#14532d
    class d new
```

Green: added by this change.
