# Solana Robotics — Brand Kit

**Version 1.0.0 · 2026-12-06**

The complete brand identity kit for Solana Robotics: the Claw Ring symbol,
SOLANA ROBOTICS wordmark and lockups, color palette, typography, platform
icons, social assets, backgrounds and patterns — all generated from
parametric geometry and font outlines by the scripts in `scripts/`.

**Tagline:** Open Robotics · Autonomous Intelligence · Verifiable Infrastructure

**Design direction:** build interfaces that feel like an advanced robotics
research laboratory, not a conventional cryptocurrency dashboard.

Open `index.html` in a browser for the interactive showcase, or read
`BRAND-GUIDELINES.md` for the full written specification.

## Quick start

| Need | File |
| --- | --- |
| Logo, light UI | `assets/logos/svg/lockup-horizontal-color.svg` |
| Logo, dark UI | `assets/logos/svg/lockup-horizontal-dark-bg.svg` |
| Symbol only | `assets/logos/svg/symbol-full-color.svg` (dark surfaces: `symbol-dark-bg.svg`; light: `symbol-light-bg.svg`) |
| Favicon | `assets/icons/favicon/favicon.svg` + `favicon.ico` |
| Social avatar | `assets/social/avatar-square-800.png` |
| Print | `assets/logos/pdf/` (vector PDF of every master) |

## Kit structure

```
Solana-Robotics-Brand-Kit/
├── index.html              Interactive showcase (self-contained)
├── README.md               This file
├── BRAND-GUIDELINES.md     Full brand specification (18 sections)
├── LICENSES.md             Font + artwork licensing
├── CHANGELOG.md            Version history
├── assets/
│   ├── logos/
│   │   ├── svg/            27 masters: 11 symbols, 4 wordmarks, 12 lockups
│   │   ├── png/            Symbols @256/512/1024/2048; wordmarks+lockups @512/1024/2048 wide
│   │   └── pdf/            One vector PDF per master
│   ├── icons/
│   │   ├── favicon/        favicon.svg, 16/32/48 PNG, apple-touch-icon, favicon.ico, site.webmanifest
│   │   ├── web/            icon-192.png, icon-512.png
│   │   ├── pwa/            standard + maskable 192/512, maskable-source.svg
│   │   ├── ios/            Assets.xcassets/AppIcon.appiconset (1024 master)
│   │   ├── android/        Adaptive icons: background/foreground/monochrome × 5 densities, anydpi XML, legacy set
│   │   └── desktop/        Windows .ico, Linux PNGs, macOS .iconset
│   ├── social/             Avatars, LinkedIn cover + logo, OG preview, email/document logos, presentation logo, business card
│   ├── backgrounds/        background-dark/light, presentation, hero, social-square (SVG + PNG)
│   ├── brand-patterns/     pattern-tile.svg, pattern sheets (transparent SVG, opaque SVG + PNG)
│   └── fonts/              Space Grotesk, Inter, IBM Plex Mono — TTF + WOFF2 + OFL licenses
├── previews/               contact-sheet.png, contact-sheet-dark.png
└── scripts/                The 9 generator/validator scripts (see Regeneration)
```

## Favicon integration

```html
<link rel="icon" type="image/svg+xml" href="/assets/icons/favicon/favicon.svg">
<link rel="icon" type="image/x-icon" href="/assets/icons/favicon/favicon.ico">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/icons/favicon/apple-touch-icon.png">
<link rel="manifest" href="/assets/icons/favicon/site.webmanifest">
<meta name="theme-color" content="#090909">
```

## Platform integration

- **PWA:** `assets/icons/favicon/site.webmanifest` references the standard
  and maskable icons in `assets/icons/pwa/`. Maskable icons keep the symbol
  inside the 60% safe zone on full-bleed Carbon Black.
- **iOS:** drop `assets/icons/ios/Assets.xcassets` into the Xcode project.
  The set carries the single 1024 × 1024 marketing icon current Xcode
  versions derive the rest from.
- **Android:** copy `assets/icons/android/` into `res/`: `mipmap-anydpi-v26/`
  holds the adaptive-icon XML, `drawable-*` the background / foreground /
  monochrome layers, `legacy/mipmap-*` the pre-adaptive launcher icons, and
  `values/ic_launcher_background.xml` the background color `#090909`.
- **macOS:** convert the iconset on a Mac:
  `iconutil -c icns assets/icons/desktop/solana-robotics.iconset`
  (iconutil is macOS-only, which is why the kit ships the `.iconset` folder
  rather than a prebuilt `.icns`.)
- **Windows / Linux:** `assets/icons/desktop/solana-robotics.ico` is a genuine
  multi-size icon (16–256). Linux PNGs are organized by pixel size under
  `assets/icons/desktop/linux/`.

## Regeneration

Python 3 with `cairosvg`, `Pillow` and `fonttools`. Fonts must be present in
`assets/fonts/` (they ship with the kit; `generate_wordmark.py` can re-fetch
Space Grotesk Bold from Google Fonts if it is missing). Run in order:

```bash
cd scripts
python3 generate_masters.py        # 11 symbol master SVGs
python3 generate_wordmark.py       # 4 wordmark SVGs (font outlines, gap-cut O)
python3 generate_lockups.py        # 12 lockup SVGs
python3 export_raster.py           # PNG + PDF exports, contact sheets
python3 generate_favicons.py       # favicon, web, iOS, Android, desktop icons
python3 generate_pwa_icons.py      # PWA standard + maskable icons
python3 generate_social_assets.py  # social, OG, email/document, business card
python3 generate_patterns.py       # backgrounds + brand patterns
python3 validate_assets.py         # full-kit validation (exit 0 = pass)
```

## The mark, in one paragraph

The Claw Ring is the robotic lobster claw mark: an open arc (radius 62,
stroke 25, on a 200-unit grid) with a 68° gap at the lower right. The lower
gap end carries the claw tooth — the lobster claw bite; the upper end a
sensor terminal dot; a Signal Green core node sits at the center. The
wordmark's O in SOLANA repeats the gesture with a gap cut into the glyph.
The ecosystem mascot, CLAWD ASIMOV, is specified in BRAND-GUIDELINES.md §18.

## Notes

- The combined logo is an internal concept, not an authorized production
  trademark — see BRAND-GUIDELINES.md §17 (Known Limitations) and
  LICENSES.md.
- Brand artwork and font licensing: `LICENSES.md`.
