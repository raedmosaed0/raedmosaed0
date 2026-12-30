# Updating this profile
Install once: `pip install fonttools` (the marquee script needs none). The graphics and projects scripts also need the Poppins TTFs (Google Fonts); set `FONT_DIR`.

**Marquee:** add or remove SVGs in `assets/tech-icons/` (number prefix sets the order; use `fill="#EF3434"`), then
`python scripts/generate-marquee.py`. Use only Simple Icons or Devicon files. Update the strip’s alt text in `README.md`.
SQL and REST APIs are listed in the alt text only: they have no official logo.

**Projects and About:** edit the art, text or buttons in `scripts/generate-projects.py`, run it, then update links in `README.md`.
Keep the grid images on one line with no spaces between them, or gaps appear.

**Buttons:** edit the list at the end of `scripts/generate-graphics.py`.

After changing the stack heading, run the graphics script, then the marquee script.

**Check:** `python scripts/validate-assets.py`

**Stats:** `.github/workflows/stats.yml` rebuilds `assets/stats.svg` daily. Run it by hand from the Actions tab.

**Activity/name animation:** `scripts/generate-activity.py` builds `assets/activity.svg` (change `NAME` or colours there). The stats workflow rebuilds it daily.
