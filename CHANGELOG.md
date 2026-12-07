# Changelog — Solana Robotics Brand Kit

## [1.0.0] — 2026-12-06

Initial release of the complete Solana Robotics identity system.

### Added

- **Symbol — the Claw Ring** (robotic lobster claw mark): parametric open-arc
  ring on a 200-unit grid (radius 62, stroke 25, 68° gap at the lower right),
  claw tooth at the lower gap end, sensor terminal dot at the upper gap end,
  Signal Green core node. 11 master variants: full-color, light-bg, dark-bg,
  black, white, monochrome-accent, reversed, reversed-rounded, on-accent,
  plus two bold-stroke favicon masters.
- **Wordmark** — SOLANA ROBOTICS in Space Grotesk Bold outlines, +30 units
  tracking, in ink, black, white and accent. Signature modification: a gap
  cut into the O of SOLANA at the lower right, echoing the Claw Ring, cut
  into the real glyph contours.
- **Lockups** — 6 horizontal and 6 stacked compositions, including tagline
  variants with the tagline ("Open Robotics · Autonomous Intelligence ·
  Verifiable Infrastructure") set as font outlines.
- **Color palette** — Solana Violet `#9945FF`, Signal Green `#14F195`,
  Carbon Black `#090909`, Industrial Graphite `#12151B`, Titanium Silver
  `#DBDBDB`, Laboratory White `#F5F7FA`, with measured WCAG contrast table.
- **Typography** — Space Grotesk (Bold, Medium), Inter (Regular, SemiBold),
  IBM Plex Mono (Regular, Medium); TTF + WOFF2 + OFL licenses.
- **Icons** — favicon set with multi-size ICO, web icons, PWA standard and
  maskable icons, iOS AppIcon set, Android adaptive icons (5 densities +
  legacy), desktop ICO / Linux PNGs / macOS iconset.
- **Social & marketing** — square avatar, GitHub avatar, LinkedIn logo and
  cover, OG preview 1200×630, email-signature and document-header logos,
  presentation title-slide logo, business card (8bit, Founder).
- **Backgrounds & patterns** — flat dark/light grounds, presentation and
  hero backgrounds (Carbon Black, graphite grid, ghost ring), social-square
  background, and a ring-geometry pattern (tile + transparent/opaque sheets).
- **Showcase & docs** — self-contained `index.html` showcase, 18-section
  `BRAND-GUIDELINES.md` (including the CLAWD ASIMOV character identity and
  the state-distinction usage rules), README with platform integration
  snippets, LICENSES with font licensing and the trademark caveat.
- **Tooling** — 9 generator/validator scripts in `scripts/`; the entire kit
  regenerates from parametric geometry and font outlines, and
  `validate_assets.py` verifies every file.
