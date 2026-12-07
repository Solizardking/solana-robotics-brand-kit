#!/usr/bin/env python3
"""
Solana Robotics Brand Kit — Master Symbol Generator.

Generates all vector master SVGs of the "Claw Ring" — the robotic lobster
claw mark — from parametric geometry. These masters are the single source of
truth; every other asset in the kit is derived from them.

Run:
    python3 generate_masters.py
"""
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVG_DIR = os.path.join(ROOT, "assets", "logos", "svg")
os.makedirs(SVG_DIR, exist_ok=True)

# ── BRAND PALETTE (owner design system — use exactly) ───────────────────────
VIOLET = "#9945FF"    # Solana Violet      — primary
GREEN = "#14F195"     # Signal Green       — accent
CARBON = "#090909"    # Carbon Black       — dark anchor / ink
GRAPHITE = "#12151B"  # Industrial Graphite — mid-dark neutral
TITANIUM = "#DBDBDB"  # Titanium Silver    — muted / silver neutral
LAB = "#F5F7FA"       # Laboratory White   — light
WHITE = "#FFFFFF"
BLACK = "#000000"

# ── SYMBOL GEOMETRY — the approved "Claw Ring" (200x200 viewBox) ────────────
# An open arc ring (robot visor / orbit) with a 68-degree gap at the lower
# right. The lower gap end carries a claw tooth — the lobster claw bite —
# pointing inward; the upper gap end carries a round sensor terminal dot;
# a signal core node sits at the center.
CX, CY = 100.0, 100.0   # center of the ring
R = 62.0                # ring radius
SW = 25.0               # ring stroke weight
GAP_CENTER = 42.0       # degrees (SVG coords, y-down) — gap at lower right
GAP_SPAN = 68.0         # degrees of opening
CORE_R = 14.0           # center signal core radius
FAVICON_SW = SW * 1.4   # favicon variant stroke (+40% for small sizes)


def _pt(deg, r=R):
    a = math.radians(deg)
    return (CX + r * math.cos(a), CY + r * math.sin(a))


def _arc_path(start_deg, end_deg, r=R):
    """Arc from start to end going clockwise (increasing angle, y-down)."""
    x1, y1 = _pt(start_deg, r)
    x2, y2 = _pt(end_deg, r)
    large = 1 if (end_deg - start_deg) % 360 > 180 else 0
    return f"M {x1:.2f} {y1:.2f} A {r} {r} 0 {large} 1 {x2:.2f} {y2:.2f}"


def _claw_tooth(deg, sw):
    """The lobster claw bite: a tooth at the lower gap end, tip pointing inward."""
    bx, by = _pt(deg)
    a = math.radians(deg)
    tx, ty = -math.sin(a), math.cos(a)        # tangent direction
    nx, ny = -math.cos(a), -math.sin(a)       # inward normal
    half = sw * 0.52
    tip_in = sw * 1.2
    tip_tan = sw * 0.24
    b1 = (bx + tx * half, by + ty * half)
    b2 = (bx - tx * half, by - ty * half)
    tip = (bx + nx * tip_in + tx * tip_tan, by + ny * tip_in + ty * tip_tan)
    return f"M {b1[0]:.2f} {b1[1]:.2f} L {tip[0]:.2f} {tip[1]:.2f} L {b2[0]:.2f} {b2[1]:.2f} Z"


def symbol_body(ring_color, core_color, sw=SW, r=R, core_r=CORE_R):
    """Inner SVG elements of the Claw Ring (no <svg> wrapper, no background)."""
    start = GAP_CENTER + GAP_SPAN / 2          # upper gap end
    end = GAP_CENTER - GAP_SPAN / 2 + 360      # lower gap end, the long way round
    dx, dy = _pt(start, r)                     # sensor terminal dot position
    return (
        f'<path d="{_arc_path(start, end, r)}" fill="none" stroke="{ring_color}" stroke-width="{sw}"/>'
        f'<path d="{_claw_tooth(GAP_CENTER - GAP_SPAN / 2, sw)}" fill="{ring_color}"/>'
        f'<circle cx="{dx:.2f}" cy="{dy:.2f}" r="{sw * 0.5:.2f}" fill="{ring_color}"/>'
        f'<circle cx="{CX}" cy="{CY}" r="{core_r}" fill="{core_color}"/>'
    )


def symbol_svg(ring_color, core_color, background=None, bg_shape=None,
               sw=SW, r=R, core_r=CORE_R):
    """Full symbol SVG. bg_shape: None | 'square' | 'rounded' | 'circle'."""
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">']
    if background:
        if bg_shape == "circle":
            parts.append(f'<circle cx="100" cy="100" r="100" fill="{background}"/>')
        else:
            rx = 36 if bg_shape == "rounded" else 0
            parts.append(f'<rect x="0" y="0" width="200" height="200" rx="{rx}" fill="{background}"/>')
    parts.append(symbol_body(ring_color, core_color, sw=sw, r=r, core_r=core_r))
    parts.append('</svg>')
    return "".join(parts)


def write(name, content):
    path = os.path.join(SVG_DIR, name)
    with open(path, "w") as f:
        f.write(content)
    print("wrote", os.path.relpath(path, ROOT))


# ── SYMBOL VARIANTS ──────────────────────────────────────────────────────────
write("symbol-full-color.svg",        symbol_svg(VIOLET, GREEN))
write("symbol-light-bg.svg",          symbol_svg(CARBON, CARBON))
write("symbol-dark-bg.svg",           symbol_svg(WHITE, GREEN))
write("symbol-black.svg",             symbol_svg(BLACK, BLACK))
write("symbol-white.svg",             symbol_svg(WHITE, WHITE))
write("symbol-monochrome-accent.svg", symbol_svg(GREEN, GREEN))
write("symbol-reversed.svg",          symbol_svg(WHITE, GREEN, background=CARBON, bg_shape="square"))
write("symbol-reversed-rounded.svg",  symbol_svg(WHITE, GREEN, background=CARBON, bg_shape="rounded"))
write("symbol-on-accent.svg",         symbol_svg(CARBON, CARBON, background=GREEN, bg_shape="rounded"))

# ── FAVICON VARIANTS (heavier stroke for legibility at 16px) ─────────────────
write("symbol-favicon-color.svg", symbol_svg(WHITE, GREEN, background=CARBON, bg_shape="rounded", sw=FAVICON_SW))
write("symbol-favicon-mono.svg",  symbol_svg(CARBON, CARBON, sw=FAVICON_SW))

print("Symbol masters generated.")
