#!/usr/bin/env python3
"""
Solana Robotics Brand Kit — Asset Validator.

Checks every file in the kit:
  - SVGs parse as XML, root is <svg>, carry a viewBox, and contain no
    external references (<image>, external href, url()).
  - PNGs decode and have sane dimensions.
  - ICOs carry a genuine multi-size header.
  - JSON / webmanifest parse; XML files parse.
  - All other files are non-empty.
  - Every required file from the kit manifest is present.

Exit code 0 = all checks passed, 1 = failures found.

Run:
    python3 validate_assets.py
"""
import io
import json
import os
import struct
import sys
import xml.etree.ElementTree as ET

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REQUIRED = [
    # docs + showcase
    "index.html", "README.md", "BRAND-GUIDELINES.md", "LICENSES.md",
    "CHANGELOG.md",
    # previews
    "previews/contact-sheet.png", "previews/contact-sheet-dark.png",
    # scripts
    "scripts/generate_masters.py", "scripts/generate_wordmark.py",
    "scripts/generate_lockups.py", "scripts/export_raster.py",
    "scripts/generate_favicons.py", "scripts/generate_pwa_icons.py",
    "scripts/generate_social_assets.py", "scripts/generate_patterns.py",
    "scripts/validate_assets.py",
    # fonts
    "assets/fonts/SpaceGrotesk-Bold.ttf", "assets/fonts/SpaceGrotesk-Bold.woff2",
    "assets/fonts/SpaceGrotesk-Medium.ttf", "assets/fonts/SpaceGrotesk-Medium.woff2",
    "assets/fonts/Inter-Regular.ttf", "assets/fonts/Inter-Regular.woff2",
    "assets/fonts/Inter-SemiBold.ttf", "assets/fonts/Inter-SemiBold.woff2",
    "assets/fonts/IBMPlexMono-Regular.ttf", "assets/fonts/IBMPlexMono-Regular.woff2",
    "assets/fonts/IBMPlexMono-Medium.ttf", "assets/fonts/IBMPlexMono-Medium.woff2",
    "assets/fonts/OFL-SpaceGrotesk.txt", "assets/fonts/OFL-Inter.txt",
    "assets/fonts/OFL-IBMPlexMono.txt",
    # favicons + web
    "assets/icons/favicon/favicon.svg", "assets/icons/favicon/favicon.ico",
    "assets/icons/favicon/favicon-16x16.png", "assets/icons/favicon/favicon-32x32.png",
    "assets/icons/favicon/favicon-48x48.png",
    "assets/icons/favicon/apple-touch-icon.png",
    "assets/icons/favicon/site.webmanifest",
    "assets/icons/web/icon-192.png", "assets/icons/web/icon-512.png",
    # pwa
    "assets/icons/pwa/standard-192.png", "assets/icons/pwa/standard-512.png",
    "assets/icons/pwa/maskable-192.png", "assets/icons/pwa/maskable-512.png",
    "assets/icons/pwa/maskable-source.svg",
    # ios
    "assets/icons/ios/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png",
    "assets/icons/ios/Assets.xcassets/AppIcon.appiconset/Contents.json",
    # android
    "assets/icons/android/ic_launcher_background.svg",
    "assets/icons/android/mipmap-anydpi-v26/ic_launcher.xml",
    "assets/icons/android/mipmap-anydpi-v26/ic_launcher_round.xml",
    "assets/icons/android/values/ic_launcher_background.xml",
    # desktop
    "assets/icons/desktop/solana-robotics.ico",
    # social
    "assets/social/avatar-square-800.png", "assets/social/github-org-avatar.svg",
    "assets/social/github-org-avatar-460.png",
    "assets/social/linkedin-company-logo-300.png",
    "assets/social/linkedin-cover-1128x191.png",
    "assets/social/og-preview-1200x630.png",
    "assets/social/email-signature-logo.svg", "assets/social/email-signature-logo.png",
    "assets/social/document-header-logo.svg", "assets/social/document-header-logo.png",
    "assets/social/presentation-title-slide-logo.png",
    "assets/social/business-card-front.svg",
    "assets/social/business-card-front-1050x600.png",
    # backgrounds
    "assets/backgrounds/background-dark.svg", "assets/backgrounds/background-dark.png",
    "assets/backgrounds/background-light.svg", "assets/backgrounds/background-light.png",
    "assets/backgrounds/presentation-background.svg",
    "assets/backgrounds/presentation-background.png",
    "assets/backgrounds/social-square-background.svg",
    "assets/backgrounds/social-square-background.png",
    "assets/backgrounds/hero-background.svg", "assets/backgrounds/hero-background.png",
    # patterns
    "assets/brand-patterns/pattern-tile.svg",
    "assets/brand-patterns/pattern-sheet-transparent.svg",
    "assets/brand-patterns/pattern-sheet-opaque.svg",
    "assets/brand-patterns/pattern-sheet-opaque.png",
]

SYMBOLS = ["full-color", "light-bg", "dark-bg", "black", "white",
           "monochrome-accent", "reversed", "reversed-rounded", "on-accent",
           "favicon-color", "favicon-mono"]
WORDMARKS = ["ink", "black", "white", "accent"]
LOCKUPS = ["horizontal-color", "horizontal-dark-bg", "horizontal-light-bg",
           "horizontal-black", "horizontal-white", "horizontal-tagline",
           "stacked-color", "stacked-dark-bg", "stacked-light-bg",
           "stacked-tagline", "stacked-white", "stacked-black"]
for stem in [f"symbol-{s}" for s in SYMBOLS]:
    REQUIRED.append(f"assets/logos/svg/{stem}.svg")
    REQUIRED.append(f"assets/logos/pdf/{stem}.pdf")
    for size in (256, 512, 1024, 2048):
        REQUIRED.append(f"assets/logos/png/{stem}-{size}.png")
for stem in [f"wordmark-{s}" for s in WORDMARKS] + [f"lockup-{s}" for s in LOCKUPS]:
    REQUIRED.append(f"assets/logos/svg/{stem}.svg")
    REQUIRED.append(f"assets/logos/pdf/{stem}.pdf")
    for width in (512, 1024, 2048):
        REQUIRED.append(f"assets/logos/png/{stem}-{width}.png")
for density, fg, legacy in [("mdpi", 108, 48), ("hdpi", 162, 72),
                            ("xhdpi", 216, 96), ("xxhdpi", 324, 144),
                            ("xxxhdpi", 432, 192)]:
    for kind in ("background", "foreground", "monochrome"):
        REQUIRED.append(f"assets/icons/android/drawable-{density}/ic_launcher_{kind}.png")
    REQUIRED.append(f"assets/icons/android/legacy/mipmap-{density}/ic_launcher.png")
for size in (16, 32, 48, 64, 128, 256, 512):
    REQUIRED.append(f"assets/icons/desktop/linux/{size}/solana-robotics.png")
for name in ("icon_16x16.png", "icon_16x16@2x.png", "icon_32x32.png",
             "icon_32x32@2x.png", "icon_128x128.png", "icon_128x128@2x.png",
             "icon_256x256.png", "icon_256x256@2x.png", "icon_512x512.png",
             "icon_512x512@2x.png"):
    REQUIRED.append(f"assets/icons/desktop/solana-robotics.iconset/{name}")

failures = []
checked = 0


def fail(path, msg):
    failures.append(f"{path}: {msg}")


def check_svg(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        fail(path, f"XML parse error: {e}")
        return
    if not root.tag.endswith("svg"):
        fail(path, f"root element is not <svg> ({root.tag})")
    if not root.get("viewBox"):
        fail(path, "missing viewBox")
    if "<image" in text:
        fail(path, "contains <image> (external reference risk)")
    for token in ('href="http', "href='http", 'xlink:href="http'):
        if token in text:
            fail(path, "contains external href")
    if "url(" in text:
        fail(path, "contains url() reference")


def check_png(path):
    try:
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            w, h = im.size
        if w < 8 or h < 8:
            fail(path, f"suspicious dimensions {w}x{h}")
    except Exception as e:
        fail(path, f"PNG decode error: {e}")


def check_ico(path):
    data = open(path, "rb").read()
    if len(data) < 6:
        fail(path, "ICO too small")
        return
    reserved, typ, count = struct.unpack("<HHH", data[:6])
    if reserved != 0 or typ != 1:
        fail(path, "ICO header invalid (not an icon file)")
    if count < 2:
        fail(path, f"ICO holds only {count} size(s), expected multi-size")
    try:
        with Image.open(io.BytesIO(data)) as im:
            sizes = im.info.get("sizes", set())
        if len(sizes) < 2:
            fail(path, "ICO does not decode to multiple sizes")
    except Exception as e:
        fail(path, f"ICO decode error: {e}")


def check_json(path):
    try:
        json.load(open(path))
    except Exception as e:
        fail(path, f"JSON parse error: {e}")


def check_xml(path):
    try:
        ET.parse(path)
    except ET.ParseError as e:
        fail(path, f"XML parse error: {e}")


for dirpath, _dirs, files in os.walk(ROOT):
    for name in files:
        path = os.path.join(dirpath, name)
        rel = os.path.relpath(path, ROOT)
        if os.path.getsize(path) == 0:
            fail(rel, "zero-byte file")
            continue
        checked += 1
        ext = os.path.splitext(name)[1].lower()
        if ext == ".svg":
            check_svg(path)
        elif ext == ".png":
            check_png(path)
        elif ext == ".ico":
            check_ico(path)
        elif ext in (".json", ".webmanifest"):
            check_json(path)
        elif ext == ".xml":
            check_xml(path)

missing = [r for r in REQUIRED if not os.path.exists(os.path.join(ROOT, r))]
for r in missing:
    fail(r, "required file missing")

print(f"Checked {checked} files under {ROOT}")
print(f"Required files: {len(REQUIRED)}, missing: {len(missing)}")
if failures:
    print(f"\n{len(failures)} FAILURE(S):")
    for f in failures:
        print("  -", f)
    sys.exit(1)
print("All checks passed.")
sys.exit(0)
