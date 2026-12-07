#!/usr/bin/env python3
"""
Solana Robotics Brand Kit — Background & Pattern Generator.

Direction: industrial robotics lab / telemetry graphite. The pattern motif is
derived from the Claw Ring geometry itself.

  - backgrounds/background-dark.svg/png   1600x900 flat Carbon Black
  - backgrounds/background-light.svg/png  1600x900 flat Laboratory White
  - backgrounds/presentation-background   1920x1080 Carbon, graphite grid,
                                          ghost symbol bleeding bottom-right
  - backgrounds/social-square-background  1080x1080 Carbon, ghost symbol
  - backgrounds/hero-background           1920x1080 Carbon, grid hints,
                                          faint pattern strip along the bottom
  - brand-patterns/pattern-tile.svg       single 160px motif tile
  - brand-patterns/pattern-sheet-transparent.svg  10x6 tile sheet
  - brand-patterns/pattern-sheet-opaque.png       sheet on Carbon Black

Run after generate_masters.py:
    python3 generate_patterns.py
"""
import os
import re

import cairosvg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVG_DIR = os.path.join(ROOT, "assets", "logos", "svg")
BG_DIR = os.path.join(ROOT, "assets", "backgrounds")
PAT_DIR = os.path.join(ROOT, "assets", "brand-patterns")
os.makedirs(BG_DIR, exist_ok=True)
os.makedirs(PAT_DIR, exist_ok=True)

VIOLET = "#9945FF"
GREEN = "#14F195"
CARBON = "#090909"
GRAPHITE = "#12151B"
TITANIUM = "#DBDBDB"
LAB = "#F5F7FA"
WHITE = "#FFFFFF"


def svg_inner(path):
    text = open(path).read()
    return re.search(r"<svg[^>]*>(.*)</svg>", text, re.S).group(1)


def symbol_group(variant, x, y, size, opacity=None, color_variant=None):
    inner = svg_inner(os.path.join(SVG_DIR, f"symbol-{variant}.svg"))
    s = size / 200
    op = f' opacity="{opacity}"' if opacity is not None else ""
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.4f})"{op}>'
            f"{inner}</g>")


def grid(w, h, step=80, color=GRAPHITE):
    lines = []
    for x in range(step, w, step):
        lines.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="{color}" stroke-width="1"/>')
    for y in range(step, h, step):
        lines.append(f'<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="{color}" stroke-width="1"/>')
    return "".join(lines)


def doc(w, h, body, bg=None):
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">']
    if bg:
        parts.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="{bg}"/>')
    parts.append(body)
    parts.append('</svg>')
    return "".join(parts)


def emit(svg, name, w, h, directory):
    spath = os.path.join(directory, name + ".svg")
    with open(spath, "w") as f:
        f.write(svg)
    print("wrote", os.path.relpath(spath, ROOT))
    ppath = os.path.join(directory, name + ".png")
    cairosvg.svg2png(bytestring=svg.encode(), write_to=ppath,
                     output_width=w, output_height=h)
    print("wrote", os.path.relpath(ppath, ROOT))


# ── FLAT BACKGROUNDS ─────────────────────────────────────────────────────────
emit(doc(1600, 900, "", bg=CARBON), "background-dark", 1600, 900, BG_DIR)
emit(doc(1600, 900, "", bg=LAB), "background-light", 1600, 900, BG_DIR)

# ── PRESENTATION BACKGROUND 1920x1080 ────────────────────────────────────────
body = grid(1920, 1080) + symbol_group("dark-bg", 1230, 390, 900, opacity=0.35)
emit(doc(1920, 1080, body, bg=CARBON), "presentation-background", 1920, 1080, BG_DIR)

# ── SOCIAL SQUARE BACKGROUND 1080x1080 ───────────────────────────────────────
body = symbol_group("dark-bg", 480, 480, 760, opacity=0.30)
emit(doc(1080, 1080, body, bg=CARBON), "social-square-background", 1080, 1080, BG_DIR)

# ── HERO BACKGROUND 1920x1080 ────────────────────────────────────────────────
tile_inner = svg_inner(os.path.join(SVG_DIR, "symbol-monochrome-accent.svg"))
strip = []
for i in range(12):
    strip.append(
        f'<g transform="translate({i * 160} 920) scale(0.8)" opacity="0.14">'
        f"{tile_inner}</g>")
body = grid(1920, 1080) + "".join(strip)
emit(doc(1920, 1080, body, bg=CARBON), "hero-background", 1920, 1080, BG_DIR)

# ── PATTERN TILE + SHEETS ────────────────────────────────────────────────────
tile_body = (f'<g transform="scale(0.8)" opacity="0.5">'
             f'{svg_inner(os.path.join(SVG_DIR, "symbol-full-color.svg"))}</g>')
tile_svg = doc(160, 160, tile_body)
tpath = os.path.join(PAT_DIR, "pattern-tile.svg")
with open(tpath, "w") as f:
    f.write(tile_svg)
print("wrote", os.path.relpath(tpath, ROOT))

tiles = []
for row in range(6):
    for col in range(10):
        tiles.append(
            f'<g transform="translate({col * 160} {row * 160})">{tile_body}</g>')
sheet = doc(1600, 960, "".join(tiles))
spath = os.path.join(PAT_DIR, "pattern-sheet-transparent.svg")
with open(spath, "w") as f:
    f.write(sheet)
print("wrote", os.path.relpath(spath, ROOT))

sheet_opaque = doc(1600, 960, "".join(tiles), bg=CARBON)
spath2 = os.path.join(PAT_DIR, "pattern-sheet-opaque.svg")
with open(spath2, "w") as f:
    f.write(sheet_opaque)
print("wrote", os.path.relpath(spath2, ROOT))
ppath = os.path.join(PAT_DIR, "pattern-sheet-opaque.png")
cairosvg.svg2png(bytestring=sheet_opaque.encode(), write_to=ppath,
                 output_width=1600, output_height=960)
print("wrote", os.path.relpath(ppath, ROOT))

print("Backgrounds and patterns generated.")
