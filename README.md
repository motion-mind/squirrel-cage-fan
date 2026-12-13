# Isometric Squirrel Cage Fan in Cutaway Ductwork (Animated SVG)

A standalone, square (`512×512`) isometric vector illustration of an unhoused, exposed inline centrifugal squirrel cage plenum fan inside an Air Handler Unit (AHU) cutaway duct section, showing the full spinning 3D blower wheel, inlet bulkhead cone, coaxial TEFC drive motor, and animated airflow.

<p align="center">
  <img src="./squirrel-cage-fan.svg" alt="Isometric Air Handler Unit Cutaway with Exposed Inline Squirrel Cage Plenum Fan" width="384" height="384" />
</p>

## Highlights

- **Pure CSS-animated SVG** — zero JavaScript required; works in browsers, `<img>` tags, Markdown/READMEs, and web apps.
- **True 30° isometric projection** — mathematically projected `512×512` square canvas with transparent background.
- **L-shaped AHU duct cutaway** — exposed sheet-metal thickness bevels, interior plenum walls, inlet partition bulkhead with venturi cone, and floor-mounted motor pedestal.
- **Exposed 3D squirrel cage plenum wheel** — aligned inline along the duct axis with 18 forward-curved blades layered across 22 depth slices spinning clockwise, center spider hub, and spinning shaft coupling.
- **Interactive demo** — open `index.html` locally (or enable GitHub Pages) to pause/resume, adjust speed, toggle airflow indicators, or copy the SVG markup.

## Usage

### Embed directly in HTML

```html
<img src="squirrel-cage-fan.svg" alt="Isometric squirrel cage fan in cutaway ductwork" width="256" height="256" />
```

### Customize animation speed (inline SVG)

When inlined in HTML, override the CSS custom properties on the `<svg>` element:

```css
svg {
  --fan-dur: 1.2s;   /* impeller rotation period (default: 1.6s) */
  --flow-dur: 0.9s;  /* airflow streamline speed (default: 1.1s) */
}
```

## Regenerating the SVG

The geometry is generated procedurally by [`scripts/generate-svg.ps1`](scripts/generate-svg.ps1) (Windows PowerShell / .NET):

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/generate-svg.ps1
```

## Files

- [`squirrel-cage-fan.svg`](squirrel-cage-fan.svg) — Standalone animated square SVG (`512×512`).
- [`index.html`](index.html) — Self-contained interactive demo page (GitHub Pages ready).
- [`scripts/generate-svg.ps1`](scripts/generate-svg.ps1) — Procedural isometric geometry generator.
