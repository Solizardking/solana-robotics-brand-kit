#!/usr/bin/env python3
"""
Solana Robotics Brand Kit — Raster Export.

Exports every master SVG to PNG (multiple resolutions) and PDF, and builds
the overview contact sheets in previews/.

  - square symbols: PNG at 256 / 512 / 1024 / 2048 (both dimensions)
  - wordmarks + lockups: PNG at 512 / 1024 / 2048 wide (proportional height)
  - every master: one PDF

Run after generate_masters.py, generate_wordmark.py, generate_lockups.py:
    python3 export_raster.py
"""
import os
import re

import cairosvg
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVG_DIR = os.path.join(ROOT, "assets", "logos", "svg")
PNG_DIR = os.path.join(ROOT, "assets", "logos", "png")
PDF_DIR = os.path.join(ROOT, "assets", "logos", "pdf")
PREVIEWS = os.path.join(ROOT, "previews")
for d in (PNG_DIR, PDF_DIR, PREVIEWS):
    os.makedirs(d, exist_ok=True)

SQUARE_SIZES = [256, 512, 1024, 2048]
WIDE_WIDTHS = [512, 1024, 2048]

# brand neutrals for contact-sheet grounds
CARBON = (9, 9, 9)
LAB = (245, 247, 250)


def viewbox(svg_path):
    text = open(svg_path).read()
    m = re.search(r'viewBox="([^"]+)"', text)
    vals = [float(v) for v in m.group(1).split()]
    return vals[2], vals[3]


def export_one(svg_path):
    stem = os.path.splitext(os.path.basename(svg_path))[0]
    w, h = viewbox(svg_path)
    square = abs(w - h) < 0.01
    if square:
        for size in SQUARE_SIZES:
            out = os.path.join(PNG_DIR, f"{stem}-{size}.png")
            cairosvg.svg2png(url=svg_path, write_to=out,
                             output_width=size, output_height=size)
            print("wrote", os.path.relpath(out, ROOT))
    else:
        for width in WIDE_WIDTHS:
            out = os.path.join(PNG_DIR, f"{stem}-{width}.png")
            cairosvg.svg2png(url=svg_path, write_to=out, output_width=width)
            print("wrote", os.path.relpath(out, ROOT))
    pdf = os.path.join(PDF_DIR, f"{stem}.pdf")
    cairosvg.svg2pdf(url=svg_path, write_to=pdf)
    print("wrote", os.path.relpath(pdf, ROOT))


def paste_contain(sheet, img, box):
    """Paste img (RGBA) contained and centered in box (x, y, w, h)."""
    x, y, w, h = box
    scale = min(w / img.width, h / img.height)
    nw, nh = max(1, int(img.width * scale)), max(1, int(img.height * scale))
    resized = img.resize((nw, nh), Image.LANCZOS)
    sheet.alpha_composite(resized, (x + (w - nw) // 2, y + (h - nh) // 2))


def contact_sheets():
    def load(stem, size):
        return Image.open(os.path.join(PNG_DIR, f"{stem}-{size}.png")).convert("RGBA")

    # light sheet: primary color lockup, wordmark, symbol row
    sheet = Image.new("RGBA", (1800, 1240), LAB + (255,))
    paste_contain(sheet, load("lockup-horizontal-color", 2048), (60, 40, 1680, 300))
    paste_contain(sheet, load("wordmark-ink", 2048), (60, 370, 1680, 240))
    row = ["symbol-full-color", "symbol-light-bg", "symbol-monochrome-accent",
           "symbol-on-accent", "symbol-reversed-rounded"]
    for i, stem in enumerate(row):
        paste_contain(sheet, load(stem, 512), (60 + i * 340, 660, 320, 320))
    paste_contain(sheet, load("lockup-stacked-color", 1024), (60, 1000, 500, 220))
    paste_contain(sheet, load("lockup-horizontal-tagline", 2048), (600, 1000, 1140, 220))
    out = os.path.join(PREVIEWS, "contact-sheet.png")
    sheet.convert("RGB").save(out)
    print("wrote", os.path.relpath(out, ROOT))

    # dark sheet: dark-background variants
    sheet = Image.new("RGBA", (1800, 1240), CARBON + (255,))
    paste_contain(sheet, load("lockup-horizontal-dark-bg", 2048), (60, 40, 1680, 300))
    paste_contain(sheet, load("wordmark-white", 2048), (60, 370, 1680, 240))
    row = ["symbol-dark-bg", "symbol-white", "symbol-reversed",
           "symbol-favicon-color", "symbol-monochrome-accent"]
    for i, stem in enumerate(row):
        paste_contain(sheet, load(stem, 512), (60 + i * 340, 660, 320, 320))
    paste_contain(sheet, load("lockup-stacked-dark-bg", 1024), (60, 1000, 500, 220))
    paste_contain(sheet, load("lockup-stacked-white", 1024), (600, 1000, 500, 220))
    out = os.path.join(PREVIEWS, "contact-sheet-dark.png")
    sheet.convert("RGB").save(out)
    print("wrote", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    svgs = sorted(f for f in os.listdir(SVG_DIR) if f.endswith(".svg"))
    for name in svgs:
        export_one(os.path.join(SVG_DIR, name))
    contact_sheets()
    print("Raster export complete.")
