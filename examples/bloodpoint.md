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

Run code right on the slide
===

```bash +exec
echo "Running..."; sleep 1
echo "Hello, live from this slide!"
```

<!-- speaker_note: Start with -x, then press Ctrl+E. -->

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

Bloodpoint
===

<!-- jump_to_middle -->
<!-- alignment: center -->

Slides in your terminal, from a Markdown file.

Free and open source. Written in Blood.

<!-- speaker_note: Say thanks, then take questions. -->
