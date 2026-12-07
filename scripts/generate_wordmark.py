#!/usr/bin/env python3
"""
Solana Robotics Brand Kit — Wordmark Generator.

Builds the "SOLANA ROBOTICS" wordmark as pure vector paths from Space Grotesk
Bold outlines (fonttools), with +30 units of tracking. Signature modification:
the "O" in SOLANA carries a 36-degree gap cut at its lower right — a direct
echo of the Claw Ring's 68-degree opening — produced by real contour surgery
on the flattened glyph outline (see gap_cut_o).

Also exposes glyph_paths() / load_font() helpers reused by generate_lockups.py
and generate_social_assets.py for tagline and card text (always as paths,
never live text).

Run:
    python3 generate_wordmark.py
"""
import math
import os
import re
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVG_DIR = os.path.join(ROOT, "assets", "logos", "svg")
FONTS_DIR = os.path.join(ROOT, "assets", "fonts")
os.makedirs(SVG_DIR, exist_ok=True)

# ── BRAND PALETTE ────────────────────────────────────────────────────────────
VIOLET = "#9945FF"
GREEN = "#14F195"
CARBON = "#090909"
GRAPHITE = "#12151B"
TITANIUM = "#DBDBDB"
LAB = "#F5F7FA"
WHITE = "#FFFFFF"
BLACK = "#000000"

WORDMARK_TEXT = "SOLANA ROBOTICS"
WORDMARK_TRACKING = 30          # font units between glyphs
GAP_FONT_CENTER = -52.0         # gap window in font coords (y-up): center
GAP_FONT_SPAN = 36.0            # gap window span (renders as a lower-right bite)

DISPLAY_FONT = os.path.join(FONTS_DIR, "SpaceGrotesk-Bold.ttf")
MEDIUM_FONT = os.path.join(FONTS_DIR, "SpaceGrotesk-Medium.ttf")
BODY_FONT = os.path.join(FONTS_DIR, "Inter-Regular.ttf")
BODY_FONT_SEMIBOLD = os.path.join(FONTS_DIR, "Inter-SemiBold.ttf")


def _download_ttf(family_query, weight, dest):
    """Download a static TTF instance from the Google Fonts CSS API."""
    url = "https://fonts.googleapis.com/css2?family=" + family_query + "&display=swap"
    req = urllib.request.Request(url, headers={})  # no UA -> truetype response
    css = urllib.request.urlopen(req, timeout=60).read().decode()
    for body in re.findall(r"@font-face\s*{([^}]+)}", css):
        w = re.search(r"font-weight:\s*(\d+)", body)
        u = re.search(r"url\((https://[^)]+)\)", body)
        if w and u and int(w.group(1)) == weight:
            req = urllib.request.Request(u.group(1), headers={"User-Agent": "Mozilla/5.0"})
            data = urllib.request.urlopen(req, timeout=60).read()
            with open(dest, "wb") as f:
                f.write(data)
            return
    raise RuntimeError("font download failed for " + family_query)


def load_font(path=DISPLAY_FONT):
    """Load a TTF with fontTools, downloading Space Grotesk Bold if missing."""
    from fontTools.ttLib import TTFont
    if not os.path.exists(path):
        if os.path.abspath(path) == os.path.abspath(DISPLAY_FONT):
            _download_ttf("Space+Grotesk:wght@500;700", 700, path)
        else:
            raise FileNotFoundError("font missing: " + path)
    return TTFont(path)


# ── GLYPH FLATTENING (for the signature gap-cut O) ───────────────────────────

class _FlattenPen:
    """Point pen that records contours as (point, segmentType) lists."""
    def __init__(self):
        self.contours = []
        self.current = None

    def beginPath(self, identifier=None):
        self.current = []

    def addPoint(self, pt, segmentType=None, smooth=False, name=None,
                 identifier=None, **kw):
        self.current.append((pt, segmentType))

    def endPath(self):
        self.contours.append(self.current)
        self.current = None

    def addComponent(self, baseGlyphName, transformation, identifier=None):
        pass


def _flatten_contour(points, steps=24):
    """Dense polyline for one closed contour (quadratic/cubic/implied points)."""
    pts = points[:]
    start = next(i for i, (_, t) in enumerate(pts) if t is not None)
    pts = pts[start:] + pts[:start]
    segments, cur = [], []
    for (p, t) in pts:
        if t is None:
            cur.append(p)
        else:
            segments.append((cur, p))
            cur = []
    if cur:
        segments.append((cur, pts[0][0]))
    out = [pts[0][0]]
    prev = pts[0][0]
    for ctrls, end in segments:
        if len(ctrls) == 0:
            out.append(end)
        elif len(ctrls) == 1:
            q0, q1, q2 = prev, ctrls[0], end
            for s in range(1, steps + 1):
                t = s / steps
                out.append(((1 - t) ** 2 * q0[0] + 2 * (1 - t) * t * q1[0] + t * t * q2[0],
                            (1 - t) ** 2 * q0[1] + 2 * (1 - t) * t * q1[1] + t * t * q2[1]))
        elif len(ctrls) == 2:
            p0, p1, p2, p3 = prev, ctrls[0], ctrls[1], end
            for s in range(1, steps + 1):
                t = s / steps
                mt = 1 - t
                out.append((mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t ** 3 * p3[0],
                            mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t ** 3 * p3[1]))
        else:
            startp, quads = prev, []
            for k in range(len(ctrls)):
                c = ctrls[k]
                if k < len(ctrls) - 1:
                    nxt = ctrls[k + 1]
                    mid = ((c[0] + nxt[0]) / 2, (c[1] + nxt[1]) / 2)
                    quads.append((startp, c, mid))
                    startp = mid
                else:
                    quads.append((startp, c, end))
            for q0, q1, q2 in quads:
                for s in range(1, steps + 1):
                    t = s / steps
                    out.append(((1 - t) ** 2 * q0[0] + 2 * (1 - t) * t * q1[0] + t * t * q2[0],
                                (1 - t) ** 2 * q0[1] + 2 * (1 - t) * t * q1[1] + t * t * q2[1]))
        prev = end
    return out


def gap_cut_o_path(glyph_set, glyph_name="O"):
    """Return SVG path data (font coords, y-up) for the O glyph with a gap cut
    at the lower right, echoing the Claw Ring opening. The outer and inner
    contours are re-joined into a single contour with radial cut faces."""
    pen = _FlattenPen()
    glyph_set[glyph_name].drawPoints(pen)
    contours = [_flatten_contour(c) for c in pen.contours]

    def bbox_area(c):
        xs = [p[0] for p in c]
        ys = [p[1] for p in c]
        return (max(xs) - min(xs)) * (max(ys) - min(ys))

    outer, inner = sorted(contours, key=bbox_area, reverse=True)[:2]
    xs = [p[0] for p in outer]
    ys = [p[1] for p in outer]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    lo, hi = GAP_FONT_CENTER - GAP_FONT_SPAN / 2, GAP_FONT_CENTER + GAP_FONT_SPAN / 2

    def ang(p):
        return math.degrees(math.atan2(p[1] - cy, p[0] - cx))

    def chain_outside(contour):
        n = len(contour)
        flags = [lo <= ang(p) <= hi for p in contour]
        start = next(i for i in range(n) if not flags[i] and flags[i - 1])
        chain, i = [], start
        while not flags[i]:
            chain.append(contour[i])
            i = (i + 1) % n
        return chain

    outer_chain = chain_outside(outer)
    inner_chain = chain_outside(inner)
    a_last = ang(outer_chain[-1])
    if abs(ang(inner_chain[0]) - a_last) > abs(ang(inner_chain[-1]) - a_last):
        inner_chain = inner_chain[::-1]
    combined = outer_chain + inner_chain
    d = f"M {combined[0][0]:.1f} {combined[0][1]:.1f} "
    d += " ".join(f"L {x:.1f} {y:.1f}" for x, y in combined[1:])
    return d + " Z"


# ── GENERIC TEXT-TO-PATHS ────────────────────────────────────────────────────

def glyph_paths(text, font, tracking=0, modify_o_index=None):
    """Lay out text as SVG path data in SVG coords (y-down, baseline at y=0).

    Returns (path_data, total_width, y_top, y_bottom) in font units.
    modify_o_index: character index of an 'O' to render with the gap cut.
    """
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.pens.transformPen import TransformPen

    glyph_set = font.getGlyphSet()
    cmap = font.getBestCmap()
    hmtx = font["hmtx"]
    parts = []
    x = 0.0
    y_top, y_bottom = 0.0, 0.0
    o_path_cache = {}
    for idx, ch in enumerate(text):
        if ch == " ":
            x += hmtx[cmap[ord(" ")]][0] + tracking
            continue
        gname = cmap[ord(ch)]
        adv = hmtx[gname][0]
        if modify_o_index is not None and idx == modify_o_index and ch == "O":
            if "gap_o" not in o_path_cache:
                o_path_cache["gap_o"] = gap_cut_o_path(glyph_set, gname)
            # gap path is in font coords (y-up): flip y, translate x
            raw = o_path_cache["gap_o"]
            nums = re.findall(r"([MLZ])|(-?\d+\.?\d*)", raw)
            # rebuild with transform applied token by token
            out, cmd, vals = [], None, []
            tokens = re.findall(r"[MLZ]|-?\d+\.?\d*", raw)
            i = 0
            while i < len(tokens):
                t = tokens[i]
                if t in "MLZ":
                    if t == "Z":
                        out.append("Z")
                    else:
                        cmd = t
                    i += 1
                else:
                    px, py = float(t), float(tokens[i + 1])
                    out.append(f"{cmd} {px + x:.1f} {-py:.1f}")
                    cmd = "L"
                    i += 2
            parts.append(" ".join(out))
            bp = BoundsPen(glyph_set)
            glyph_set[gname].draw(bp)
            if bp.bounds:
                y_top = min(y_top, -bp.bounds[3])
                y_bottom = max(y_bottom, -bp.bounds[1])
        else:
            matrix = (1, 0, 0, -1, x, 0)
            spen = SVGPathPen(glyph_set)
            glyph_set[gname].draw(TransformPen(spen, matrix))
            parts.append(spen.getCommands())
            bpen = BoundsPen(glyph_set)
            glyph_set[gname].draw(TransformPen(bpen, matrix))
            if bpen.bounds:
                y_top = min(y_top, bpen.bounds[1])
                y_bottom = max(y_bottom, bpen.bounds[3])
        x += adv + tracking
    total_width = x - (tracking if text else 0)
    return " ".join(parts), total_width, y_top, y_bottom


def wordmark_svg(color):
    font = load_font()
    d, w, y_top, y_bottom = glyph_paths(WORDMARK_TEXT, font,
                                        tracking=WORDMARK_TRACKING,
                                        modify_o_index=1)
    h = y_bottom - y_top
    return (f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'viewBox="0 {y_top:.1f} {w:.1f} {h:.1f}">'
            f'<path d="{d}" fill="{color}"/></svg>')


def write(name, content):
    path = os.path.join(SVG_DIR, name)
    with open(path, "w") as f:
        f.write(content)
    print("wrote", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    write("wordmark-ink.svg", wordmark_svg(CARBON))
    write("wordmark-black.svg", wordmark_svg(BLACK))
    write("wordmark-white.svg", wordmark_svg(WHITE))
    write("wordmark-accent.svg", wordmark_svg(GREEN))
    print("Wordmarks generated.")
