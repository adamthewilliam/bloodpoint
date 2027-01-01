---
title: "Bloodpoint"
sub_title: "Slides in your terminal"
author: "made in Blood, presented in Bloodpoint"
theme:
  name: dark
  override:
    default:
      colors:
        background: "120608"
    slide_title:
      colors:
        foreground: "ff3344"
---

This talk is a text file
===

<!-- column_layout: [1, 1] -->

<!-- column: 0 -->

```markdown
This talk is a text file
===

* Write **Markdown**
* Press a key
<!-- pause -->
* That's it
```

<!-- column: 1 -->

<!-- new_lines: 1 -->

* Write **Markdown**
* Press a key

<!-- pause -->

* That's it

<!-- speaker_note: Pause here. Let them see that the left side made the right side. -->

<!-- end_slide -->

One file, every screen
===

The same slides, wherever you show them:

<!-- incremental_lists: true -->

* in your terminal, with `bloodpoint talk.md`
* in a browser, with `bloodpoint -E talk.md`
* as a PDF, with `bloodpoint -e talk.md`

<!-- end_slide -->

Code that moves with you
===

```rust {1|2-4|all} +line_numbers
fn main() {
    for name in ["you", "me"] {
        println!("hello, {name}");
    }
}
```

<!-- pause -->

And it can run, if you say so:

```bash +exec
echo "hello from a slide"
```

<!-- end_slide -->

Diagrams, with nothing to install
===

```mermaid +render
flowchart LR
    M[talk.md] --> B{Bloodpoint}
    B --> T([Terminal])
    B --> W([Browser])
    B --> P([PDF])
    F((Phone)) -->|next| B
```

<!-- speaker_note: The phone in your hand is on this slide. Show it. -->

<!-- end_slide -->

Written in Blood
===

> A new language with no garbage collector,
> and errors that can't be ignored.

<!-- pause -->

| Part | What it does |
| --- | --- |
| `core` | turns text into a grid of characters |
| `term` | shows the grid in a terminal |
| `web` | puts the same grid in one web page |

<!-- end_slide -->

<!-- jump_to_middle -->
<!-- alignment: center -->

**Press `q`. That was the demo.**
