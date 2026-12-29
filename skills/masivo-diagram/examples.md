# Examples

All of these pass `scripts/lines.mjs`, except the sequence diagram, which it draws but does not measure.

## Parts of a system

```mermaid
---
title: Placing an order - main parts
config:
  layout: elk
---
flowchart LR
    customer(["Customer"])
    web["<b>Web shop</b><br/>shows products"]
    api["<b>Order API</b><br/>stores orders"]
    pay["<b>Payments</b><br/>charges once"]
    db[("Orders")]
    bank["Bank"]

    customer -->|orders| web
    web -->|sends order| api
    api -->|asks to charge| pay
    api -->|saves order| db
    pay -->|charges card| bank

    classDef ours fill:#eff6ff,stroke:#2563eb,color:#0f172a
    classDef store fill:#f8fafc,stroke:#475569,color:#0f172a
    classDef outside fill:#ffffff,stroke:#64748b,color:#0f172a,stroke-dasharray:5 4
    class web,api,pay ours
    class db store
    class customer,bank outside
```

Dashed: outside our control. What happens after the order is saved has its own diagram:

```mermaid
---
title: After the order is saved
config:
  layout: elk
---
flowchart LR
    api["<b>Order API</b><br/>stores orders"]
    queue[["Queue"]]
    mail["<b>Mail worker</b><br/>sends receipts"]
    stock["<b>Stock service</b><br/>keeps counts"]
    customer(["Customer"])
    db[("Stock")]

    api -->|announces order| queue
    queue -->|new order| mail
    queue -->|new order| stock
    mail -->|sends receipt| customer
    stock -->|lowers count| db

    classDef ours fill:#eff6ff,stroke:#2563eb,color:#0f172a
    classDef store fill:#f8fafc,stroke:#475569,color:#0f172a
    classDef outside fill:#ffffff,stroke:#64748b,color:#0f172a,stroke-dasharray:5 4
    class api,mail,stock ours
    class queue,db store
    class customer outside
```

In one picture, the receipt arrow would run all the way back to the customer and cross others.

## The whole system, in D2

Fourteen boxes in four groups. Mermaid crossed lines in all six versions we tried. Here the boxes are placed by hand on a grid and D2 routes the lines.

![Overview of the shop: customers and staff use two apps, which call five services, which store data in two databases and a queue](examples/shop.svg)

Source: [examples/shop.d2](examples/shop.d2).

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
config:
  layout: elk
---
stateDiagram-v2
    direction LR
    [*] --> Draft
    Draft --> Paid: payment accepted
    Draft --> Cancelled: customer cancels
    Paid --> Shipped: parcel handed over
    Paid --> Refunded: refund approved
```

Shipped, Cancelled and Refunded are final.

## What changed

```mermaid
---
title: Before - the page waits for the mail provider
config:
  layout: elk
---
flowchart LR
    a["Order API"] -->|saves order| b[("Orders")]
    a -->|sends mail and waits| c["Mail provider"]
```

```mermaid
---
title: After - mail is sent in the background
config:
  layout: elk
---
flowchart LR
    a["Order API"] -->|saves order| b[("Orders")]
    d["Mail worker"] -->|reads unsent orders| b
    d -->|sends mail| c["Mail provider"]
    classDef new fill:#bbf7d0,stroke:#15803d,color:#14532d
    class d new
```

Green: added by this change.
