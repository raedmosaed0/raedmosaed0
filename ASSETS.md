# Assets

| File in `assets/` | What it is |
|---|---|
| `hero.svg` | Name plus a floating three-layer stack with travelling signals |
| `title-work.svg`, `title-stack.svg`, `title-now.svg` | Section headers and separators |
| `card-*.svg` | Project screenshot in a red frame |
| `shots/` | Source screenshots for the cards |
| `stack.svg` | Technologies grouped by layer |
| `btn-web.svg`, `btn-github.svg` | Link buttons with matching icons |
| `footer.svg` | Your name in animated squares |
| `static/` | The same files without animation |

**Change a screenshot:** save it as `assets/shots/<project>.png` and run the script.

**Edit text, colors or motion:** change `src/build.py`, then run `python3 src/build.py`. This overwrites `README.md` and `preview.html`, so make README text changes in the script too. It needs `fonttools`, `pillow` and the Poppins Regular, Medium and Bold TTF files (Google Fonts); set `FONT_DIR` to their folder.

**Use a still version:** change `./assets/x.svg` to `./assets/static/x.svg`.
