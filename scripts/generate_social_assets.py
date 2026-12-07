#!/usr/bin/env python3
"""
Solana Robotics Brand Kit — Social & Marketing Asset Generator.

Produces the social avatars, covers, OG preview, email/document logos,
presentation logo and the business card. All text is rendered as font-outline
paths (never live text) via generate_wordmark.glyph_paths.

Business card identity (owner-approved placeholders):
    8bit — Founder, Solana Robotics — hello@solanarobotics.org — solanarobotics.org

Run after generate_masters.py and generate_wordmark.py:
    python3 generate_social_assets.py
"""
import os
import re

import cairosvg

import generate_wordmark as gw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVG_DIR = os.path.join(ROOT, "assets", "logos", "svg")
SOCIAL = os.path.join(ROOT, "assets", "social")
os.makedirs(SOCIAL, exist_ok=True)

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
CARD_NAME = "8bit"
CARD_TITLE = "Founder, Solana Robotics"
CARD_EMAIL = "hello@solanarobotics.org"
CARD_SITE = "solanarobotics.org"


def svg_inner(path):
    text = open(path).read()
    return re.search(r"<svg[^>]*>(.*)</svg>", text, re.S).group(1)


def symbol_group(variant, x, y, size):
    inner = svg_inner(os.path.join(SVG_DIR, f"symbol-{variant}.svg"))
    s = size / 200
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.4f})">'
            f"{inner}</g>")


def wordmark_d(variant):
    text = open(os.path.join(SVG_DIR, f"wordmark-{variant}.svg")).read()
    vb = tuple(float(v) for v in re.search(r'viewBox="([^"]+)"', text).group(1).split())
    d = re.search(r'<path d="([^"]+)"', text).group(1)
    return d, vb


def placed(d, color, tx, ty, s):
    return (f'<g transform="translate({tx:.1f} {ty:.1f}) scale({s:.4f})">'
            f'<path d="{d}" fill="{color}"/></g>')


def wordmark_at(variant, color, x, y_top, width):
    """Wordmark scaled to `width`, bounds top at y_top, left edge at x."""
    d, (vx, vy, vw, vh) = wordmark_d(variant)
    s = width / vw
    return placed(d, color, x - vx * s, y_top - vy * s, s), vh * s


def text_at(text, font, color, x, y_top, height, tracking=0, align="left"):
    """Arbitrary text as paths, scaled so its bounds height = height."""
    d, w, t, b = gw.glyph_paths(text, font, tracking=tracking)
    s = height / (b - t)
    tx = x - w * s if align == "right" else x
    return placed(d, color, tx, y_top - t * s, s), w * s


def tagline_at(color, x, y_top, width):
    font = gw.load_font(gw.MEDIUM_FONT)
    d, w, t, b = gw.glyph_paths(TAGLINE, font, tracking=90)
    s = width / w
    return placed(d, color, x, y_top - t * s, s), (b - t) * s


def render(svg, w, h, out):
    cairosvg.svg2png(bytestring=svg.encode(), write_to=out,
                     output_width=w, output_height=h)
    print("wrote", os.path.relpath(out, ROOT))


def save_svg(svg, out):
    with open(out, "w") as f:
        f.write(svg)
    print("wrote", os.path.relpath(out, ROOT))


def svg_doc(w, h, body, bg=None):
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">']
    if bg:
        parts.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="{bg}"/>')
    parts.append(body)
    parts.append('</svg>')
    return "".join(parts)


# ── AVATARS ──────────────────────────────────────────────────────────────────
avatar_svg = svg_doc(800, 800, symbol_group("dark-bg", 176, 176, 448), bg=CARBON)
render(avatar_svg, 800, 800, os.path.join(SOCIAL, "avatar-square-800.png"))
save_svg(avatar_svg, os.path.join(SOCIAL, "github-org-avatar.svg"))
render(avatar_svg, 460, 460, os.path.join(SOCIAL, "github-org-avatar-460.png"))

logo_svg = svg_doc(300, 300, symbol_group("light-bg", 42, 42, 216), bg=LAB)
render(logo_svg, 300, 300, os.path.join(SOCIAL, "linkedin-company-logo-300.png"))

# ── LINKEDIN COVER 1128x191 ──────────────────────────────────────────────────
sym_h = 118
wm_w = 902
wm_svg_h = wordmark_d("white")[1][3]
group_w = sym_h + 28 + wm_w
gx = (1128 - group_w) / 2
gy = (191 - sym_h) / 2
wm_part, wm_h = wordmark_at("white", WHITE, gx + sym_h + 28, gy, wm_w)
tag_part, tag_h = tagline_at(TITANIUM, gx + sym_h + 28, gy + wm_h + 8, wm_w)
cover = svg_doc(1128, 191,
                symbol_group("dark-bg", gx, gy, sym_h) + wm_part + tag_part,
                bg=CARBON)
render(cover, 1128, 191, os.path.join(SOCIAL, "linkedin-cover-1128x191.png"))

# ── OG PREVIEW 1200x630 ──────────────────────────────────────────────────────
sym = 230
wm_w_og = 660
_, og_wm_h = wordmark_at("white", WHITE, 0, 0, wm_w_og)
_, og_tag_h = tagline_at(TITANIUM, 0, 0, wm_w_og)
content_h = sym + 36 + og_wm_h + 20 + og_tag_h
y0 = (630 - content_h) / 2
wm_part, _ = wordmark_at("white", WHITE, (1200 - wm_w_og) / 2, y0 + sym + 36, wm_w_og)
tag_part, _ = tagline_at(TITANIUM, (1200 - wm_w_og) / 2,
                         y0 + sym + 36 + og_wm_h + 20, wm_w_og)
og = svg_doc(1200, 630,
             symbol_group("dark-bg", (1200 - sym) / 2, y0, sym) + wm_part + tag_part,
             bg=CARBON)
render(og, 1200, 630, os.path.join(SOCIAL, "og-preview-1200x630.png"))

# ── EMAIL SIGNATURE + DOCUMENT HEADER LOGOS ──────────────────────────────────
def mini_lockup(height, wm_bounds_h):
    d, (vx, vy, vw, vh) = wordmark_d("ink")
    s = wm_bounds_h / vh
    wm_w = vw * s
    total_w = height + 14 + wm_w
    wm_ty = (height - wm_bounds_h) / 2 - vy * s
    body = (symbol_group("full-color", 0, 0, height)
            + placed(d, CARBON, height + 14 - vx * s, wm_ty, s))
    return svg_doc(round(total_w), height, body), round(total_w)


sig_svg, sig_w = mini_lockup(60, 38)
save_svg(sig_svg, os.path.join(SOCIAL, "email-signature-logo.svg"))
render(sig_svg, sig_w * 3, 180, os.path.join(SOCIAL, "email-signature-logo.png"))

doc_svg, doc_w = mini_lockup(90, 57)
save_svg(doc_svg, os.path.join(SOCIAL, "document-header-logo.svg"))
render(doc_svg, doc_w * 3, 270, os.path.join(SOCIAL, "document-header-logo.png"))

# ── PRESENTATION TITLE SLIDE LOGO ────────────────────────────────────────────
cairosvg.svg2png(url=os.path.join(SVG_DIR, "lockup-stacked-dark-bg.svg"),
                 write_to=os.path.join(SOCIAL, "presentation-title-slide-logo.png"),
                 output_width=900)
print("wrote", os.path.relpath(
    os.path.join(SOCIAL, "presentation-title-slide-logo.png"), ROOT))

# ── BUSINESS CARD 1050x600 (3.5x2 in @300dpi) ────────────────────────────────
medium = gw.load_font(gw.MEDIUM_FONT)
inter = gw.load_font(gw.BODY_FONT)
inter_sb = gw.load_font(gw.BODY_FONT_SEMIBOLD)

parts = [symbol_group("dark-bg", 64, 54, 118)]
wm_part, card_wm_h = wordmark_at("white", WHITE, 64, 202, 470)
parts.append(wm_part)
tag_part, _ = tagline_at(TITANIUM, 64, 202 + card_wm_h + 16, 470)
parts.append(tag_part)
parts.append(f'<rect x="64" y="440" width="922" height="2" fill="{GRAPHITE}"/>')
parts.append(f'<rect x="64" y="439" width="120" height="4" fill="{VIOLET}"/>')
name_part, _ = text_at(CARD_NAME, medium, WHITE, 64, 462, 40, tracking=10)
parts.append(name_part)
title_part, _ = text_at(CARD_TITLE, inter, TITANIUM, 64, 512, 25)
parts.append(title_part)
email_part, _ = text_at(CARD_EMAIL, inter_sb, WHITE, 986, 466, 27, align="right")
parts.append(email_part)
site_part, _ = text_at(CARD_SITE, inter, TITANIUM, 986, 512, 25, align="right")
parts.append(site_part)

card_svg = svg_doc(1050, 600, "".join(parts), bg=CARBON)
save_svg(card_svg, os.path.join(SOCIAL, "business-card-front.svg"))
render(card_svg, 1050, 600, os.path.join(SOCIAL, "business-card-front-1050x600.png"))

print("Social assets generated.")
