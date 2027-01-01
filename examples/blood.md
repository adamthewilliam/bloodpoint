---
title: "Bloodpoint"
sub_title: "Slides in your terminal, from a Markdown file"
author: "written in Blood"
theme:
  name: dark
  override:
    default:
      margin:
        fixed: 2
      colors:
        background: "120608"
    slide_title:
      colors:
        foreground: "ff3344"
---

Write this, get slides
===

<!-- column_layout: [1, 1] -->

<!-- column: 0 -->

```markdown
My talk
===

* Use **Markdown**
* Press a key
```

<!-- column: 1 -->

<!-- new_line -->

**My talk**

* Use **Markdown**
* Press a key

<!-- speaker_note: Let them see that the left side made the right side. -->

<!-- end_slide -->

One file, every screen
===

```mermaid +render +width:100%
flowchart LR
    M[talk.md] --> B[Bloodpoint]
    B --> T([Terminal])
    B --> W([Browser])
    B --> P([PDF])
```

<!-- end_slide -->

Phone remote
===

<!-- no_footer -->
<!-- column_layout: [2, 1] -->

<!-- column: 0 -->

<!-- new_lines: 2 -->

Tap **Next**. The slides move.

Scan a code. No app needed.

<!-- column: 1 -->

![](phone.png)

<!-- speaker_note: Hold up the phone and tap Next. -->

<!-- end_slide -->

Built in Blood, a new language
===

* Memory safety with no garbage collector
* No lifetime parameters
* Native code and WebAssembly
* Tests that generate their own input
* UI, SQL and HTTP libraries in the same repo

Early pre-alpha: **blood-lang.org**

<!-- end_slide -->

Blood finds this bug for you
===

```blood
fn page_count(rows: u64) -> u64 { rows / 25 }

test "fits" (seed: u64, mut random: std.Tape) {
    let rows = random.pick(1000)
    assert page_count(rows) * 25 >= rows
}
```

* **Rule:** every row must fit on a page
* **Bug:** 30 rows need 2 pages, but get 1

<!-- speaker_note: Whole-number division rounds down, so the last page is lost. -->

<!-- end_slide -->

Run code right on the slide
===

```bash +exec
/// set -o pipefail
/// cd "$(mktemp -d)" && blood new hello > /dev/null && cd hello
/// cat >> "$(find . -name main.blood)" <<'CODE'
/// fn page_count(rows: u64) -> u64 { rows / 25 }
/// test "fits" (seed: u64, mut random: std.Tape) {
///     let rows = random.pick(1000)
///     assert page_count(rows) * 25 >= rows
/// }
/// CODE
blood test 2>&1 | grep 'fail '
```

<!-- pause -->

**Blood found it:** 1 row gets 0 pages.

<!-- speaker_note: Start with -x, then press Ctrl+E. It first fails with 535 rows, then Blood shrinks that to 1. -->
