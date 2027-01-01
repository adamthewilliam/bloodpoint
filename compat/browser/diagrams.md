Flow
===

```mermaid +render
flowchart LR
    A[Write Markdown] --> B{Looks good?}
    B -->|yes| C[(Talk)]
    B -->|no| A
    subgraph Show
    C --> D([Terminal]) & E((Browser))
    end
```

<!-- end_slide -->

Sequence
===

```mermaid +render +width:50%
sequenceDiagram
    Mark --> Bob: Hello!
    Bob --> Mark: Oh, hi mark!
    Note over Mark,Bob: Friends
```

<!-- end_slide -->

State
===

```mermaid +render
stateDiagram-v2
    [*] --> Idle
    Idle --> Running: start
    Running --> Idle: stop
    Running --> [*]
```

<!-- end_slide -->

Class
===

```mermaid +render
classDiagram
    Animal <|-- Duck
    Animal : +int age
    Duck : +swim()
```

<!-- end_slide -->

Pie
===

```mermaid +render
pie title Pets
    "Dogs" : 386
    "Cats" : 85
    "Rats" : 15
```

<!-- end_slide -->

SVG
===

![](diagram.svg)
