#!/usr/bin/env bash
# Write the brand kit (icon, mark, wordmark, colours as plain files) to brand/ in the Taviri repository,
# for the phone app and the browser extension. The files come out of the vault image, so they are
# exactly what the web vault shows. Run after changing stack/image/brand.env or the SVGs and deploying.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
. "$here/mac/common.sh"
out=${1:-$(cd "$(dirname "$0")/../.." && pwd)/brand}
mkdir -p "$out"
pi '. /etc/pi-vault/site.env && docker run --rm --entrypoint tar "pi-vault/vault:$VW_VERSION" -C /brand/kit -cf - .' | tar -C "$out" -xf -
cat > "$out/README.md" <<'KIT'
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
KIT
ls "$out"
