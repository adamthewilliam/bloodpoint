# Bloodpoint

Slides in your terminal, from a Markdown file. Written in [Blood](https://blood-lang.org).

The same slides work in the terminal, in a browser and as a PDF. You get a window for the presenter,
your phone as the remote, built-in diagrams, and a curtain of blood between slides.

![The blood curtain](examples/curtain.gif)

````markdown
---
title: My talk
author: Me
---

First slide
===

* Write Markdown
<!-- pause -->
* Press a key

<!-- end_slide -->

Second slide
===

```rust {1|2|all}
fn main() {
    println!("lines light up one by one");
}
```
````

## Install

You need macOS or Linux, and Blood 0.0.28:

```sh
curl -fsSL https://raw.githubusercontent.com/anomalyco/blood/v0.0.28/tools/install/install.sh | sh -s -- --version 0.0.28
export PATH="$HOME/.blood/bin:$PATH"
```

On Linux, also install `clang` and `lld`. Then, in this folder:

```sh
blood build bloodpoint.app.main --release -o bloodpoint
./bloodpoint examples/launch.md
./bloodpoint -x --transition blood_curtain examples/bloodpoint.md   # a short tour. Ctrl+E runs the code on slide 3
./bloodpoint -X --transition blood_curtain examples/mystery.md      # a murder mystery, drawn live. Needs Python 3. Ctrl+E starts each slide
```

## Use it

```sh
bloodpoint talk.md        # present. Saving the file updates the slides
bloodpoint -x talk.md     # let code blocks run when you press Ctrl+E
bloodpoint -P talk.md     # share your place...
bloodpoint --presenter talk.md   # ...with your own window: this slide, the next, notes, time
bloodpoint -l talk.md     # ...or a window with only the speaker notes
bloodpoint --presenter --remote talk.md   # ...and let your phone control the talk
bloodpoint --check talk.md       # look for mistakes, missing images, and slides that don't fit
bloodpoint --transition blood_curtain talk.md
bloodpoint -E talk.md     # write talk.html, one file that anyone can open in a browser
bloodpoint -e talk.md     # write talk.pdf
bloodpoint --help
```

| Key | What it does |
| --- | --- |
| Right, Space, `l`, `j` | Next |
| Left, `h`, `k` | Back |
| `n`, `p` | Next or previous slide, skipping pauses |
| `gg`, `G`, `5G` | First slide, last slide, slide 5 |
| Ctrl+P | List of slides |
| `?` | All keys |
| Ctrl+E, Ctrl+X | Run the code on the slide, stop it |
| `q` | Quit |

Code in a deck never runs unless you allow it with `-x` or `-X`. Only do that for decks you trust.

## Write slides

A title with `===` under it is the slide's title. Commands are HTML comments:

| Command | What it does |
| --- | --- |
| `<!-- end_slide -->` | Start the next slide |
| `<!-- pause -->` | Wait for a key before showing the rest |
| `<!-- incremental_lists: true -->` | Show list items one at a time |
| `<!-- column_layout: [1, 2] -->`, `<!-- column: 0 -->`, `<!-- reset_layout -->` | Columns, and back to one |
| `<!-- alignment: center -->` | Align text `left`, `center` or `right` |
| `<!-- jump_to_middle -->`, `<!-- new_lines: 2 -->` | Move down |
| `<!-- font_size: 2 -->` | Larger text, in terminals that support it |
| `<!-- bg_image: {path: bg.png} -->` | A picture behind the slide |
| `<!-- speaker_note: Slow down here -->` | A note only you can see |
| `<!-- include: file.md -->` | Add another file |
| `<!-- no_footer -->`, `<!-- skip_slide -->` | Hide the footer, or the slide |

After the language of a code block, `{1|2-4|all}` lights up lines one step at a time, `+line_numbers`
numbers them, and `+exec` lets you run the code. LaTeX, Typst and D2 aren't supported.

Choose a theme with `--theme`, or with `theme: { name: dark }` at the top of the deck. Settings are read
from `~/.config/bloodpoint/config.yaml`, and your own themes from `~/.config/bloodpoint/themes`.

**Code colors** work best for Blood, C, C++, diffs, JavaScript, JSON, Kotlin, Python, Rust, shell,
SQL, Swift, TOML, TypeScript and YAML. C#, D, Dart, GDScript, Go, Java, Odin, PHP, Protobuf, Scala
and Zig get simpler colors. Other languages are shown without colors.

**Your own window** works from any terminal on the same computer. Start the talk with `-P`, and either
window can lead. The time starts when you leave the first slide: `t` stops it and `r` starts it over.
`J` and `K` scroll long notes, and in the talk they scroll a slide that doesn't fit. Ctrl+E in your
window runs the code in the talk, if you started that with `-x`. Closing either window loses nothing.

**Your phone** can be the remote, with your notes, the time, and large Next and Back buttons. Nothing
needs to be installed on it. Add `--remote` to your own window and scan the code. The phone and
computer must be on the same network. Nothing listens to the network without `--remote`. Each code
lets one phone in, once; press `R` for a new one. The connection isn't encrypted, so on a network
you don't trust, others could read your notes. If the address is the wrong one, choose it with
`--remote-address`.

**Between slides** something can move: `blood_curtain`, `fade`, `slide_horizontal` or
`collapse_horizontal`. Use `--transition`, or put it in `~/.config/bloodpoint/config.yaml`:

```yaml
transition:
  animation:
    style: blood_curtain
```

Exported pages have it too, except for people whose computer is set to show less motion. For yourself,
`reduced_motion: true` in that file turns all transitions off. Any key ends one early.

**Links** can be clicked in terminals that support it.

**The web page** has the same slides, pauses and keys, and works on phones: tap to go on, tap on the
left to go back. It needs no network, never has your speaker notes in it, and never runs the code in
your deck. With `-x` or `-X`, Bloodpoint runs it once while writing the file and shows what it printed.

**The PDF** has a page for each slide, with real text, links that work, the slide titles as a list, and
its fonts included. For a page at every pause, put this in your settings:

```yaml
export:
  pauses: new_slide
```

Chinese, Japanese, Korean and emoji come from the fonts of your computer. If it has none, Bloodpoint
says which letters are missing.

**Diagrams** are drawn from Mermaid text, in the colors of your talk, with nothing else installed. Add
`+render` to a `mermaid` code block, and `+width:50%` to make it smaller. Flowcharts, sequence, state,
class and pie diagrams work. Others are refused with a clear message. SVG files work as images too.

**Images** use Kitty's protocol, iTerm2's or Sixel, whichever your terminal has. Terminals without
any of these get colored blocks. With Kitty's protocol, images stay sharp while slides change, except
in a `fade`. Kitty, Ghostty, iTerm2 and WezTerm have it (tested with Ghostty 1.4.0, iTerm2 3.7.11
and WezTerm 20240203). Elsewhere images are blocks until the slide is there.

## Work on it

`./check` runs every test and prints how closely the result matches the screens in `compat/saved`.
What is different on purpose is in [`compat/differences.md`](compat/differences.md).

## License

Bloodpoint is under the [MIT license](LICENSE). The parts below that come from others keep their own.

## Thanks

The fonts inside Bloodpoint are JetBrains Mono and a few icons. Their licenses are in
[`fonts`](fonts/README.md).
