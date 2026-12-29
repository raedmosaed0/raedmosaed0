# Updating this profile
Install once: `pip install pillow cairosvg fonttools` (the marquee script needs none). The graphics script also needs the Poppins TTFs (Google Fonts); set `FONT_DIR`.

**Marquee:** add or remove SVGs in `assets/tech-icons/` (number prefix sets the order; use `fill="#EF3434"`), then
`python scripts/generate-marquee.py`. Use only Simple Icons or Devicon files. Update the strip’s alt text in `README.md`.
SQL and REST APIs are listed in the alt text only: they have no official logo.

**Projects:** put a screenshot in `assets/projects/shots/<name>.png`, edit the `card(...)` lines in
`scripts/generate-graphics.py`, run it, then edit the descriptions and links in `README.md`.

**Buttons:** edit the list at the end of `scripts/generate-graphics.py`.

After changing the stack heading, run the graphics script, then the marquee script.

**Check:** `python scripts/validate-assets.py`
