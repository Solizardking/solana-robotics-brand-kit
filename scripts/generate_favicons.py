#!/usr/bin/env python3
"""
Solana Robotics Brand Kit — Favicon & Platform Icon Generator.

From the favicon masters (heavier-stroke Claw Ring) produces:
  - favicon.svg, favicon-16/32/48.png, apple-touch-icon.png, favicon.ico
  - web icons (192/512) + site.webmanifest
  - iOS AppIcon.appiconset (1024 master + Contents.json)
  - Android adaptive icons (background/foreground/monochrome at 5 densities,
    anydpi XML, legacy launcher icons)
  - desktop icons (Windows .ico, Linux PNG set, macOS .iconset)

Run after generate_masters.py:
    python3 generate_favicons.py
"""
import io
import json
import os
import re
import shutil

import cairosvg
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVG_DIR = os.path.join(ROOT, "assets", "logos", "svg")
ICONS = os.path.join(ROOT, "assets", "icons")
FAVICON_DIR = os.path.join(ICONS, "favicon")
WEB_DIR = os.path.join(ICONS, "web")
IOS_DIR = os.path.join(ICONS, "ios", "Assets.xcassets", "AppIcon.appiconset")
ANDROID_DIR = os.path.join(ICONS, "android")
DESKTOP_DIR = os.path.join(ICONS, "desktop")
for d in (FAVICON_DIR, WEB_DIR, IOS_DIR, ANDROID_DIR, DESKTOP_DIR):
    os.makedirs(d, exist_ok=True)

CARBON = "#090909"
DARK_HEX = "#090909"

FAVICON_COLOR = os.path.join(SVG_DIR, "symbol-favicon-color.svg")
REVERSED = os.path.join(SVG_DIR, "symbol-reversed.svg")


def render(svg_path, size, out):
    cairosvg.svg2png(url=svg_path, write_to=out,
                     output_width=size, output_height=size)
    print("wrote", os.path.relpath(out, ROOT))


def svg_inner(path):
    text = open(path).read()
    return re.search(r"<svg[^>]*>(.*)</svg>", text, re.S).group(1)


def composed_symbol_svg(variant, frac, bg=None):
    """Symbol variant centered at frac of a 200-unit canvas, optional bg."""
    inner = svg_inner(os.path.join(SVG_DIR, f"symbol-{variant}.svg"))
    size = 200 * frac
    off = (200 - size) / 2
    s = frac
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">']
    if bg:
        parts.append(f'<rect x="0" y="0" width="200" height="200" fill="{bg}"/>')
    parts.append(f'<g transform="translate({off:.1f} {off:.1f}) scale({s:.4f})">'
                 f"{inner}</g></svg>")
    return "".join(parts)


def render_svg_string(svg, size, out):
    cairosvg.svg2png(bytestring=svg.encode(), write_to=out,
                     output_width=size, output_height=size)
    print("wrote", os.path.relpath(out, ROOT))


def make_ico(source_png_bytes, out):
    img = Image.open(io.BytesIO(source_png_bytes)).convert("RGBA")
    img.save(out, format="ICO",
             sizes=[(16, 16), (24, 24), (32, 32), (48, 48),
                    (64, 64), (128, 128), (256, 256)])
    print("wrote", os.path.relpath(out, ROOT))


# ── FAVICONS ─────────────────────────────────────────────────────────────────
shutil.copy(FAVICON_COLOR, os.path.join(FAVICON_DIR, "favicon.svg"))
print("wrote", os.path.relpath(os.path.join(FAVICON_DIR, "favicon.svg"), ROOT))
for size in (16, 32, 48):
    render(FAVICON_COLOR, size, os.path.join(FAVICON_DIR, f"favicon-{size}x{size}.png"))
render(REVERSED, 180, os.path.join(FAVICON_DIR, "apple-touch-icon.png"))

buf = io.BytesIO()
cairosvg.svg2png(url=FAVICON_COLOR, write_to=buf, output_width=256, output_height=256)
make_ico(buf.getvalue(), os.path.join(FAVICON_DIR, "favicon.ico"))

# ── WEB ICONS + MANIFEST ─────────────────────────────────────────────────────
for size in (192, 512):
    render(REVERSED, size, os.path.join(WEB_DIR, f"icon-{size}.png"))

manifest = {
    "name": "Solana Robotics",
    "short_name": "solana-robotics",
    "display": "standalone",
    "background_color": DARK_HEX,
    "theme_color": DARK_HEX,
    "icons": [
        {"src": "../pwa/standard-192.png", "sizes": "192x192",
         "type": "image/png", "purpose": "any"},
        {"src": "../pwa/standard-512.png", "sizes": "512x512",
         "type": "image/png", "purpose": "any"},
        {"src": "../pwa/maskable-192.png", "sizes": "192x192",
         "type": "image/png", "purpose": "maskable"},
        {"src": "../pwa/maskable-512.png", "sizes": "512x512",
         "type": "image/png", "purpose": "maskable"},
    ],
}
mpath = os.path.join(FAVICON_DIR, "site.webmanifest")
with open(mpath, "w") as f:
    json.dump(manifest, f, indent=2)
print("wrote", os.path.relpath(mpath, ROOT))

# ── iOS ──────────────────────────────────────────────────────────────────────
render(REVERSED, 1024, os.path.join(IOS_DIR, "AppIcon-1024.png"))
contents = {
    "images": [{"size": "1024x1024", "idiom": "ios-marketing",
                "filename": "AppIcon-1024.png", "scale": "1x"}],
    "info": {"version": 1, "author": "Solana Robotics Brand Kit"},
}
cpath = os.path.join(IOS_DIR, "Contents.json")
with open(cpath, "w") as f:
    json.dump(contents, f, indent=2)
print("wrote", os.path.relpath(cpath, ROOT))

# ── ANDROID ──────────────────────────────────────────────────────────────────
bg_svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 108 108">'
          f'<rect x="0" y="0" width="108" height="108" fill="{CARBON}"/></svg>')
bg_path = os.path.join(ANDROID_DIR, "ic_launcher_background.svg")
with open(bg_path, "w") as f:
    f.write(bg_svg)
print("wrote", os.path.relpath(bg_path, ROOT))

anydpi = os.path.join(ANDROID_DIR, "mipmap-anydpi-v26")
os.makedirs(anydpi, exist_ok=True)
adaptive = ('<?xml version="1.0" encoding="utf-8"?>\n'
            '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
            '    <background android:drawable="@drawable/ic_launcher_background"/>\n'
            '    <foreground android:drawable="@drawable/ic_launcher_foreground"/>\n'
            '    <monochrome android:drawable="@drawable/ic_launcher_monochrome"/>\n'
            '</adaptive-icon>\n')
for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
    p = os.path.join(anydpi, name)
    with open(p, "w") as f:
        f.write(adaptive)
    print("wrote", os.path.relpath(p, ROOT))

values = os.path.join(ANDROID_DIR, "values")
os.makedirs(values, exist_ok=True)
vpath = os.path.join(values, "ic_launcher_background.xml")
with open(vpath, "w") as f:
    f.write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
            f'    <color name="ic_launcher_background">{DARK_HEX}</color>\n</resources>\n')
print("wrote", os.path.relpath(vpath, ROOT))

DENSITIES = {"mdpi": (108, 48), "hdpi": (162, 72), "xhdpi": (216, 96),
             "xxhdpi": (324, 144), "xxxhdpi": (432, 192)}
fg_svg = composed_symbol_svg("dark-bg", 0.70)          # white ring, green core
mono_svg = composed_symbol_svg("white", 0.70)          # all white
bg_solid = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">'
            f'<rect x="0" y="0" width="200" height="200" fill="{CARBON}"/></svg>')
for density, (fg_size, legacy_size) in DENSITIES.items():
    ddir = os.path.join(ANDROID_DIR, f"drawable-{density}")
    os.makedirs(ddir, exist_ok=True)
    render_svg_string(bg_solid, fg_size, os.path.join(ddir, "ic_launcher_background.png"))
    render_svg_string(fg_svg, fg_size, os.path.join(ddir, "ic_launcher_foreground.png"))
    render_svg_string(mono_svg, fg_size, os.path.join(ddir, "ic_launcher_monochrome.png"))
    ldir = os.path.join(ANDROID_DIR, "legacy", f"mipmap-{density}")
    os.makedirs(ldir, exist_ok=True)
    render(REVERSED, legacy_size, os.path.join(ldir, "ic_launcher.png"))

# ── DESKTOP ──────────────────────────────────────────────────────────────────
make_ico(buf.getvalue(), os.path.join(DESKTOP_DIR, "solana-robotics.ico"))
for size in (16, 32, 48, 64, 128, 256, 512):
    ldir = os.path.join(DESKTOP_DIR, "linux", str(size))
    os.makedirs(ldir, exist_ok=True)
    render(FAVICON_COLOR, size, os.path.join(ldir, "solana-robotics.png"))

iconset = os.path.join(DESKTOP_DIR, "solana-robotics.iconset")
os.makedirs(iconset, exist_ok=True)
for name, px in [("icon_16x16.png", 16), ("icon_16x16@2x.png", 32),
                 ("icon_32x32.png", 32), ("icon_32x32@2x.png", 64),
                 ("icon_128x128.png", 128), ("icon_128x128@2x.png", 256),
                 ("icon_256x256.png", 256), ("icon_256x256@2x.png", 512),
                 ("icon_512x512.png", 512), ("icon_512x512@2x.png", 1024)]:
    render(REVERSED, px, os.path.join(iconset, name))

print("Favicons and platform icons generated.")
