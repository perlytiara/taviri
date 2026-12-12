#!/usr/bin/env python3
"""Check the Taviri kit, applied patches and palette without starting any app."""
import argparse
import json
import struct
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "brand"
WEB = ROOT / "server/stack/image"
ANDROID = "{http://schemas.android.com/apk/res/android}"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--clients", type=Path, default=ROOT / "clients/upstream")
parser.add_argument("--android", type=Path, default=ROOT / "android/upstream")
args = parser.parse_args()


def require(ok, label):
    if not ok:
        raise SystemExit(f"Artwork check failed for {label}")


def luminance(color):
    def linear(channel):
        c = int(channel, 16) / 255
        return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    rgb = [linear(color[i:i + 2]) for i in (1, 3, 5)]
    return sum(c * w for c, w in zip(rgb, (.2126, .7152, .0722)))


def contrast(fg, bg):
    a, b = sorted(map(luminance, (fg, bg)))
    ratio = (b + .05) / (a + .05)
    require(ratio >= 4.5, f"{fg} on {bg}")
    print(f"{fg} on {bg}  {ratio:.2f} to 1")


def square_png(path, size):
    with path.open("rb") as f:
        header = f.read(24)
    require(header.startswith(b"\x89PNG\r\n\x1a\n") and
            struct.unpack(">II", header[16:24]) == (size, size), path.name)


brand = json.loads((KIT / "brand.json").read_text())
ink, mint, link = (brand[key] for key in ("ink", "signal", "colour"))
contrast(ink, mint)
contrast(link, "#FFFFFF")
contrast("#64E1C4", "#122523")
for file in ("icon.svg", "glyph.svg", "mark.svg"):
    require((KIT / file).read_bytes() == (WEB / file).read_bytes(), file)
    require(ET.parse(KIT / file).getroot().get("viewBox") == "0 0 64 64", file)
for size in (48, 96, 192, 256, 512, 1024):
    square_png(KIT / f"icon-{size}.png", size)
key = ET.parse(KIT / "glyph.svg").find(".//{*}path").get("d")
paths = ET.parse(KIT / "icon.svg").findall(".//{*}path")
require([p.get("fill") for p in paths] == [mint, ink] and paths[1].get("d") == key, "app tile")
require(f'BRAND_COLOR="{link}"' in (WEB / "brand.env").read_text(), "web palette")
clients = args.clients
for file in ("libs/taviri/artwork.ts", "apps/browser/src/autofill/smartfill/brand/brand-field-icons.ts",
             "apps/browser/src/autofill/smartfill/brand/brand-content-shield.ts"):
    require(key in (clients / file).read_text(), file)
for file in (WEB / "brand.scss", clients / "libs/taviri/ui.css"):
    css = file.read_text().lower()
    require(all(c in css for c in (mint.lower(), link.lower(), "#64e1c4")), file.name)
toolbar = clients / "apps/browser/webpack/smartfill-brand"
require(json.loads((toolbar / "brand.json").read_text())["colour"] == link, "toolbar palette")
for size in (16, 19, 32, 38, 48, 96, 128):
    states = ["", "_gray"] + (["_locked"] if size in (19, 38) else [])
    files = [toolbar / "images" / f"icon{size}{s}.png" for s in states]
    for file in files:
        square_png(file, size)
    require(len({p.read_bytes() for p in files}) == len(states), f"toolbar states at {size}px")
android = args.android
kit = android / "vault/brand/kit"
for file in ("icon.svg", "mark.svg", "glyph.svg", "logo.svg"):
    require((KIT / file).read_bytes() == (kit / file).read_bytes(), f"Android {file}")
require(json.loads((kit / "brand.json").read_text()) == brand, "Android palette")
for variant in ("main", "release", "beta"):
    for layer in ("foreground", "monochrome"):
        file = android / f"app/src/{variant}/res/drawable/ic_launcher_{layer}.xml"
        path = ET.parse(file).find(".//path")
        require(path.get(ANDROID + "pathData") == key, f"{variant} {layer}")
        if layer == "foreground":
            require(path.get(ANDROID + "fillColor") == ink, f"{variant} ink")
bg = ET.parse(android / "app/src/main/res/values/ic_launcher_background.xml")
require(bg.find("color[@name='ic_launcher_background']").text == mint, "launcher background")
for file in ("ui/src/main/res/drawable/ic_vault.xml", "app/src/vault/res/drawable/ic_notification.xml",
             "app/src/vault/res/drawable/logo_shield_icon.xml"):
    require(key in (android / file).read_text(), file)
print("Taviri artwork checks passed")
