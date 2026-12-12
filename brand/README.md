# Taviri artwork

A key forms the initial T. The bow is the crossbar and the two teeth face right. The app tile uses mint `#2BCFB1` and ink `#032A23`. On white, the stronger green `#006957` carries text and interactive controls. Use the mint as a fill with dark ink, or on a dark background.

| Asset | Purpose |
| --- | --- |
| `icon.svg`, `icon-*.png` | Full-colour tile for app launchers, browser toolbar and favicons |
| `glyph.svg` | Unframed monochrome key for tray, notification and themed icons |
| `mark.svg` | Tile with the key knocked out for monochrome use |
| `logo.svg`, `logo-white.svg`, `logo.png` | Complete logo on light or dark surfaces |
| `wordmark.svg` | Inter lettering preserved as outlines |

The source paths are in `server/stack/image/`. Keep their 64-unit view box, including the negative space in the key. Test the glyph at 16 pixels and inside a circular launcher mask. Preserve the gray logged-out state and the badge on locked browser icons.
