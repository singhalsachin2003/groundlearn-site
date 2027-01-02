# Design: GroundLearn

The locked system. Every Hallmark run reads this first and pages share it. Change it on purpose; the file is the rule.

## System
- Genre: editorial
- Shape of the first page: Index (masthead, a ruled directory of free study pages, then the four apps). Reference pages are Long Documents: one column, a margin column for section headings at 62rem and up.
- Theme: custom (vibe: "warm paper, forest ink, clay accent")
- Axes: warm light paper / bookish serif display / clay accent · posture: Restrained

## Tokens
`tokens.css` is the source of truth; `base.css` is the reset, `site.css` the shared masthead, controls and prose, `learn.css` the guide and reference components, `home.css` the home page only. Dark mode is derived in `tokens.css`. The roles:
```css
:root {
  --color-paper: oklch(95.3% 0.013 87);  --color-paper-2: oklch(97.6% 0.009 87);  --color-paper-3: oklch(92.4% 0.018 88);
  --color-ink: oklch(23.2% 0.017 163);  --color-ink-2: oklch(35.9% 0.018 162);  --color-muted: oklch(47% 0.016 159);  --color-rule: oklch(86% 0.021 89);
  --color-accent: oklch(53.8% 0.142 38);  --color-accent-ink: oklch(45.5% 0.125 39);  --color-focus: oklch(53.8% 0.19 38);
  --font-display: "Source Serif 4", Georgia, serif;  --font-body: "Archivo", system-ui, sans-serif;
  --radius-card: 6px;  --radius-pill: 999px;  --rule-hair: 1px;  --shadow-card: none;
}
```
Per-app grounds (`--app-cornerstone`, `--app-otc`, `--app-curio`, `--app-logicubed`) and the fixed app-card tokens (`--app-heading`, `--app-curio-ink`, `--app-qr`) live in `tokens.css` and do not flip in dark mode. The spacing scale, the type scale, the easings and the durations are the scaffold's.

## Controls
- Primary: ink fill, paper text, pill, 48px; hover turns it clay.
- Secondary: hairline outline, ink text, same pill and height.

## Motion
- Character: calm, with purpose. The home page moves in three ways only: the 3D stage at the top follows the scroll (below), each app stage eases in once and counts its number up, and each app's looping film plays while it is on screen. Films are silent, 6 to 8 seconds, built from the app's own screens in its own colours, and end on the frame they start on.
- 3D stage: four steps, one per app, each with the app's phone and one object (study cards, an island with a flask, linked rings, the cube). Scrolling walks the camera up them; nothing moves on its own after the first rise. It uses the browser's own scroll, draws only while something changes, and loads after the page. Source in `scripts/hero3d/`, built to `/hero3d.js`. Home page only.
- Without WebGL, with data saver, or if the stage fails, the plain hero stays: the four phones in a row, rising in and drifting.
- Films: made in HyperFrames, 4:5, shipped as one H.264 MP4 under 300 KB plus a WebP poster in `/loops/`. `preload="none"`, played only while visible, never more than the stage in view.
- Under `prefers-reduced-motion` (or without JavaScript) nothing moves: posters instead of films, final numbers, no reveals. Reference pages stay still.

## Exports
`tokens.css` in this project. Tailwind, DTCG or shadcn blocks are added here on request, per `export-formats.md`.
