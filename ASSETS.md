# Assets

| File in `assets/` | What it is |
|---|---|
| `hero.svg` | Name plus a floating three-layer stack with travelling signals |
| `title-work.svg`, `title-stack.svg`, `title-now.svg` | Section headers and separators |
| `card-amrix.svg` | Connected nodes |
| `card-impasto.svg` | Thick paint strokes |
| `card-inkfolio.svg` | Pen curve with control handles |
| `card-planora.svg` | Orbiting rings |
| `card-cubex.svg` | Isometric cube |
| `stack.svg` | Technologies grouped by layer |
| `btn-web.svg`, `btn-github.svg` | Link buttons with matching icons |
| `footer.svg` | Paths converging on one node |
| `static/` | The same files without animation |

Card art is illustrative, not a screenshot.

**Replace a card with a screenshot:** add `assets/planora.png` (2:1 works well) and change that `src` in `README.md`.

**Edit text, colors or motion:** change `src/build.py`, then run `python3 src/build.py`. This overwrites `README.md` and `preview.html`, so make README text changes in the script too. It needs `fonttools` and the Poppins Regular, Medium and Bold TTF files (Google Fonts); set `FONT_DIR` to their folder.

**Use a still version:** change `./assets/x.svg` to `./assets/static/x.svg`.
