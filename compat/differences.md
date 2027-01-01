# Where Bloodpoint is different from the reference program on purpose

The reference program is an existing slide tool that uses the same Markdown format. The screens in
`compat/saved` were drawn with it.

`./check` leaves out the screens listed under "Screens" below and says how many there are.
Everything else has to match.

## Differences

1. **Code colors.** The reference program colors code with the `syntect` library, which is written in Rust.
   Blood has its own highlighter that knows fewer languages. The colors of the code theme are the
   same, but which word gets which color can differ. The code itself, its position, its background
   and which lines are dimmed must still match.
2. **Where a very long line of code breaks.** The reference program breaks between colored pieces, so this
   follows from the first difference.
3. **Chinese, Japanese, Korean and emoji wrap by width.** The reference program counts characters instead of
   the cells they take, so long lines run off the right edge of the screen. That is a bug.
4. **Text after a character that hangs over the edge isn't lost.** When a line is exactly full, one
   more character in another style may hang over the edge, such as the period after a bold word.
   the reference program then also puts everything after it on that line, off the screen. That is a bug.
5. **Control characters are never sent to the terminal.** The reference program passes them on, so a deck can
   clear the screen or change the window's title. That is a bug.
6. **Emoji with a skin tone or several people take two cells**, like terminals show them.
   the reference program counts each part.
7. **A theme override can change the kind of a margin**, such as `fixed` instead of `percent`.
   the reference program refuses that with "malformed theme".
8. **Stray punctuation.** `~~~gone~~`, `**em*~~x~~` and other markup that is never completed can
   come out differently, because `md` and the reference program's Markdown library recover in different ways.
   In 20,000 decks full of such text, 70 differ. In 100,000 decks with complete markup, none do.
9. **Mistakes are shown over the last good slides**, instead of on an empty screen.
10. **Speaker notes find their talk through a small file instead of the network**, so either window
    can change slides and one that is reopened catches up. `-P` and `-l` work the same.
11. **Running code is stopped** after 10 minutes or 1 MB of output, or with Ctrl+X.
12. **Mermaid diagrams are drawn by Bloodpoint itself.** So they don't look like the ones the reference program
    gets from the Mermaid program, and they use the colors of the talk instead of `mermaid.theme`.
    LaTeX, Typst and D2 aren't supported yet. A deck that uses them is refused.
13. **Your own code themes in `themes/highlighting` aren't read.** The 33 usual ones are built in.
14. **More settings, options and keys.** `--presenter`, `--remote`, `--check` and `--transition`, the
    `blood_curtain` animation, `reduced_motion`, and the keys `J`, `K`, `t`, `r` and `R`. If your settings
    use one of those keys for something else, yours counts.
15. **`-E` writes one page that works like the talk**, with every pause. The reference program's shows all slides
    below each other. PDFs have a page with a fixed shape instead of the size of your terminal.

## Screens

- `examples/code@80x24, slide 1, step 0` (difference 2)
- `decks/wide` (difference 3)
