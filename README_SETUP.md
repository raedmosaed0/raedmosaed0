# Setup

## Upload
To the root of your `raedmosaed0/raedmosaed0` repository:
- `README.md` (replaces the current one; copy the old one somewhere first)
- the whole `assets/` folder, including `assets/static/`

Optional: `src/`, `ASSETS.md`, `README_SETUP.md`, `preview.html`.

On github.com: **Add file > Upload files**, drag in `README.md` and `assets`, then commit to `main`. Open `github.com/raedmosaed0` and hard-refresh.

## Preview locally
Unzip, then open `preview.html`. Spotify needs an internet connection.

## Placeholders to replace
- `[ADD DESCRIPTION]` for Inkfolio
- `[ADD DESCRIPTION AND LINK]` for Planora and CUBEX
- `#planora-url-placeholder`, `#cubex-url-placeholder`
- `YOUR_LINKEDIN_URL`, `YOUR_EMAIL` (inside a hidden comment; move outside it to show)

Edit these in `src/build.py` if you plan to regenerate.

## Animation support
| Effect | Local preview | GitHub README |
|---|---|---|
| CSS animation inside the SVGs (signals, floating, pulses, strokes) | Yes | Expected to work; confirm after upload |
| Card hover lift, theme/width/motion buttons | Yes | No, preview only |
| Reduced-motion setting | Depends on browser | Depends on browser |

No GIFs are needed. No JavaScript is used in the README.

## Changed from your old README
The GitHub stats heading and profile view counter are gone, the external hero and icon services are replaced by local files, and Spotify keeps the same account with new colors.
