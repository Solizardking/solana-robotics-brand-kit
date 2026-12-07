#!/usr/bin/env python3
"""
Solana Robotics Brand Kit — PWA Icon Generator.

  - standard-192 / standard-512: Claw Ring on Carbon Black, ~88% scale
  - maskable-192 / maskable-512: full-bleed Carbon Black, symbol at 60%
    (inside the maskable safe zone)
  - maskable-source.svg: the maskable master

Run after generate_masters.py:
    python3 generate_pwa_icons.py
"""
import os
import re

import cairosvg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVG_DIR = os.path.join(ROOT, "assets", "logos", "svg")
PWA_DIR = os.path.join(ROOT, "assets", "icons", "pwa")
os.makedirs(PWA_DIR, exist_ok=True)

CARBON = "#090909"


def svg_inner(path):
    text = open(path).read()
    return re.search(r"<svg[^>]*>(.*)</svg>", text, re.S).group(1)


def compose(frac, bg=CARBON):
    inner = svg_inner(os.path.join(SVG_DIR, "symbol-dark-bg.svg"))
    off = (200 - 200 * frac) / 2
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">'
            f'<rect x="0" y="0" width="200" height="200" fill="{bg}"/>'
            f'<g transform="translate({off:.1f} {off:.1f}) scale({frac:.4f})">'
            f"{inner}</g></svg>")


def render(svg, size, out):
    cairosvg.svg2png(bytestring=svg.encode(), write_to=out,
                     output_width=size, output_height=size)
    print("wrote", os.path.relpath(out, ROOT))


standard = compose(0.88)
for size in (192, 512):
    render(standard, size, os.path.join(PWA_DIR, f"standard-{size}.png"))

maskable = compose(0.60)
src = os.path.join(PWA_DIR, "maskable-source.svg")
with open(src, "w") as f:
    f.write(maskable)
print("wrote", os.path.relpath(src, ROOT))
for size in (192, 512):
    render(maskable, size, os.path.join(PWA_DIR, f"maskable-{size}.png"))

print("PWA icons generated.")
