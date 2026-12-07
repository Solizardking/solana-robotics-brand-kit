#!/usr/bin/env python3
"""
Solana Robotics Brand Kit — Lockup Generator.

Composites the Claw Ring symbol + SOLANA ROBOTICS wordmark into horizontal
and stacked combination marks, following the reference proportions:
  horizontal — symbol 220 tall, wordmark cap-height ~82% of symbol, gap 48
  stacked    — symbol 260 tall, wordmark scaled to 676 wide, gap 44
Tagline variants set the tagline as font-outline paths (Space Grotesk Medium),
never live text.

Run after generate_masters.py and generate_wordmark.py:
    python3 generate_lockups.py
"""
import os
import re

import generate_wordmark as gw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVG_DIR = os.path.join(ROOT, "assets", "logos", "svg")

# ── BRAND PALETTE ────────────────────────────────────────────────────────────
VIOLET = "#9945FF"
GREEN = "#14F195"
CARBON = "#090909"
GRAPHITE = "#12151B"
TITANIUM = "#DBDBDB"
LAB = "#F5F7FA"
WHITE = "#FFFFFF"
BLACK = "#000000"

TAGLINE = "OPEN ROBOTICS · AUTONOMOUS INTELLIGENCE · VERIFIABLE INFRASTRUCTURE"
PAD = 38              # outer padding, horizontal lockups
PAD_STACKED = 40      # outer padding, stacked lockups
H_SYM = 220           # symbol height, horizontal
H_SYM_STACKED = 260   # symbol height, stacked
GAP_H = 48            # symbol–wordmark gap, horizontal
GAP_V = 44            # symbol–wordmark gap, stacked
WM_WIDTH_STACKED = 676  # wordmark target width, stacked


def svg_inner(path):
    """Return (inner_content, viewBox tuple) of an SVG file."""
    text = open(path).read()
    m = re.search(r'viewBox="([^"]+)"', text)
    vb = tuple(float(v) for v in m.group(1).split())
    inner = re.search(r"<svg[^>]*>(.*)</svg>", text, re.S).group(1)
    return inner, vb


def symbol_group(variant, x, y, height):
    inner, vb = svg_inner(os.path.join(SVG_DIR, f"symbol-{variant}.svg"))
    s = height / vb[3]
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.4f})">'
            f"{inner}</g>")


def wordmark_d(variant):
    text = open(os.path.join(SVG_DIR, f"wordmark-{variant}.svg")).read()
    m = re.search(r'viewBox="([^"]+)"', text)
    vb = tuple(float(v) for v in m.group(1).split())
    d = re.search(r'<path d="([^"]+)"', text).group(1)
    return d, vb


def placed_path(d, color, tx, ty, s):
    return (f'<g transform="translate({tx:.1f} {ty:.1f}) scale({s:.4f})">'
            f'<path d="{d}" fill="{color}"/></g>')


def tagline_paths():
    font = gw.load_font(gw.MEDIUM_FONT)
    return gw.glyph_paths(TAGLINE, font, tracking=90)


def horizontal(symbol_variant, wm_variant, wm_color, bg=None,
               with_tagline=False, tagline_color=GRAPHITE):
    wm_d, (vx, vy, vw, vh) = wordmark_d(wm_variant)
    s_wm = (H_SYM * 0.82) / vh
    wm_w = vw * s_wm
    wm_h = vh * s_wm
    col_x = PAD + H_SYM + GAP_H

    tag = None
    col_h = wm_h
    if with_tagline:
        td, tw, ttop, tbot = tagline_paths()
        s_tag = wm_w / tw
        tag_h = (tbot - ttop) * s_tag
        col_h = wm_h + 26 + tag_h
        tag = (td, ttop, s_tag, tag_h)

    content_h = max(H_SYM, col_h)
    canvas_w = col_x + wm_w + PAD
    canvas_h = content_h + 2 * PAD
    sym_y = PAD + (content_h - H_SYM) / 2
    col_y = PAD + (content_h - col_h) / 2

    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" '
             f'viewBox="0 0 {canvas_w:.0f} {canvas_h:.0f}">']
    if bg:
        parts.append(f'<rect x="0" y="0" width="{canvas_w:.0f}" '
                     f'height="{canvas_h:.0f}" fill="{bg}"/>')
    parts.append(symbol_group(symbol_variant, PAD, sym_y, H_SYM))
    parts.append(placed_path(wm_d, wm_color, col_x - vx * s_wm,
                             col_y - vy * s_wm, s_wm))
    if tag:
        td, ttop, s_tag, tag_h = tag
        parts.append(placed_path(td, tagline_color, col_x,
                                 col_y + wm_h + 26 - ttop * s_tag, s_tag))
    parts.append('</svg>')
    return "".join(parts)


def stacked(symbol_variant, wm_variant, wm_color, bg=None,
            with_tagline=False, tagline_color=GRAPHITE):
    wm_d, (vx, vy, vw, vh) = wordmark_d(wm_variant)
    s_wm = WM_WIDTH_STACKED / vw
    wm_h = vh * s_wm
    canvas_w = max(WM_WIDTH_STACKED, H_SYM_STACKED) + 2 * PAD_STACKED
    wm_x = (canvas_w - WM_WIDTH_STACKED) / 2
    sym_x = (canvas_w - H_SYM_STACKED) / 2

    tag = None
    total_h = PAD_STACKED + H_SYM_STACKED + GAP_V + wm_h
    if with_tagline:
        td, tw, ttop, tbot = tagline_paths()
        s_tag = WM_WIDTH_STACKED / tw
        tag_h = (tbot - ttop) * s_tag
        total_h += 24 + tag_h
        tag = (td, ttop, s_tag, tag_h)
    canvas_h = total_h + PAD_STACKED

    wm_y = PAD_STACKED + H_SYM_STACKED + GAP_V
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" '
             f'viewBox="0 0 {canvas_w:.0f} {canvas_h:.0f}">']
    if bg:
        parts.append(f'<rect x="0" y="0" width="{canvas_w:.0f}" '
                     f'height="{canvas_h:.0f}" fill="{bg}"/>')
    parts.append(symbol_group(symbol_variant, sym_x, PAD_STACKED, H_SYM_STACKED))
    parts.append(placed_path(wm_d, wm_color, wm_x - vx * s_wm,
                             wm_y - vy * s_wm, s_wm))
    if tag:
        td, ttop, s_tag, tag_h = tag
        parts.append(placed_path(td, tagline_color, wm_x,
                                 wm_y + wm_h + 24 - ttop * s_tag, s_tag))
    parts.append('</svg>')
    return "".join(parts)


def write(name, content):
    path = os.path.join(SVG_DIR, name)
    with open(path, "w") as f:
        f.write(content)
    print("wrote", os.path.relpath(path, ROOT))


write("lockup-horizontal-color.svg",
      horizontal("full-color", "ink", CARBON))
write("lockup-horizontal-dark-bg.svg",
      horizontal("dark-bg", "white", WHITE, bg=CARBON))
write("lockup-horizontal-light-bg.svg",
      horizontal("light-bg", "ink", CARBON, bg=LAB))
write("lockup-horizontal-black.svg",
      horizontal("black", "black", BLACK))
write("lockup-horizontal-white.svg",
      horizontal("white", "white", WHITE, bg=CARBON))
write("lockup-horizontal-tagline.svg",
      horizontal("full-color", "ink", CARBON, with_tagline=True))

write("lockup-stacked-color.svg",
      stacked("full-color", "ink", CARBON))
write("lockup-stacked-dark-bg.svg",
      stacked("dark-bg", "white", WHITE, bg=CARBON))
write("lockup-stacked-light-bg.svg",
      stacked("light-bg", "ink", CARBON, bg=LAB))
write("lockup-stacked-tagline.svg",
      stacked("full-color", "ink", CARBON, with_tagline=True))
write("lockup-stacked-white.svg",
      stacked("white", "white", WHITE, bg=CARBON))
write("lockup-stacked-black.svg",
      stacked("black", "black", BLACK))

print("Lockups generated.")
