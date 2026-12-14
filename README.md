# Isometric HVAC AHU Cutaway Elements (Animated SVG)

A collection of standalone, square (`512×512`) isometric vector illustrations of Air Handler Unit (AHU) cutaway ductwork components in a consistent 30° isometric galvanized sheet-metal style, with pure CSS animations and transparent backgrounds.

<p align="center">
  <img src="./supply-fan.svg" alt="Isometric Supply Fan" width="220" height="220" />
  <img src="./cold-coil.svg" alt="Isometric Cold Coil" width="220" height="220" />
  <img src="./reheat-coil.svg" alt="Isometric Reheat/Preheat Coil" width="220" height="220" />
</p>

## Elements Catalog

| Element | File | Animation | Description |
| :--- | :--- | :---: | :--- |
| **Supply Fan** | [`supply-fan.svg`](supply-fan.svg) | Animated | Exposed inline centrifugal supply fan wheel, inlet bulkhead cone, coaxial TEFC drive motor, and airflow |
| **Cold Coil** | [`cold-coil.svg`](cold-coil.svg) | Animated | Multi-row chilled-water finned cooling coil, blue chilled-water piping, condensate drain pan with falling drips, and warm→cool airflow |
| **Reheat / Preheat Coil** | [`reheat-coil.svg`](reheat-coil.svg) | Animated | Multi-row hot-water/steam finned heating coil, copper U-bends, top headers with red valve, rising heat shimmer, and cool→warm airflow |
| **Louvered Damper** | [`louvered-damper.svg`](louvered-damper.svg) | Animated | Parallel-blade modulating airfoil louver damper with external crank linkage, top rotary actuator, and synchronized airflow |
| **Vertical Louvered Damper** | [`vertical-louvered-damper.svg`](vertical-louvered-damper.svg) | Animated | Vertical-duct modulating parallel-blade louver damper with external crank linkage, side rotary actuator, and vertical airflow |
| **Filters** | [`filter-bank.svg`](filter-bank.svg) | Static | Modular deep-pleated MERV air filter rack with side-access pull handles and top differential pressure gauge |
| **Y Duct Splitter (Right + Down)** | [`y-duct-splitter-vertical.svg`](y-duct-splitter-vertical.svg) | Static | Straight-through `+X` galvanized duct with 45° wye vertical drop (`Z`) terminating in a bolted bottom flange |
| **Return Duct Splitter** | [`return-duct-splitter.svg`](return-duct-splitter.svg) | Static | Straight `-X` duct with 45° wye vertical rise (`Z`) & open bolted top flange |
| **Dual Duct Splitter** | [`dual-duct-splitter.svg`](dual-duct-splitter.svg) | Static | Straight-through `+X` duct with a 90° horizontal wye branch along `+Y` on the same isometric plane |
| **90° Duct Bend (+Y to +X)** | [`duct-bend-yx.svg`](duct-bend-yx.svg) | Static | 90° horizontal radiused galvanized duct elbow turning from `+Y` to `+X` with bolted flanges and gore seams |
| **Blank Ductwork Section** | [`duct-section.svg`](duct-section.svg) | Static | Straight enclosed galvanized rectangular duct run with bolted flanges, cross-break sheet-metal creases, and open front end |
| **Blank Duct (±Y)** | [`y-duct-section.svg`](y-duct-section.svg) | Static | Straight enclosed galvanized rectangular duct run along the `±Y` axis with bolted flanges, cross-break creases, and open front-left end |
| **Vertical Blank Duct** | [`vertical-duct-section.svg`](vertical-duct-section.svg) | Static | Vertical enclosed galvanized rectangular duct riser with bolted horizontal flanges and open top end |
| **Fan Wall** | [`fan-wall.svg`](fan-wall.svg) | Animated | Modular 2×2 direct-drive EC plenum fan array with four synchronized 3D spinning impellers, top VFD box, and parallel airflow |
| **Air Velocity Sensor** | [`air-velocity-sensor.svg`](air-velocity-sensor.svg) | Static | Dual-strut aerodynamic airflow measuring station with thermal-dispersion sensing nodes and digital FPM transmitter |
| **High Static Pressure Probe** | [`high-static-pressure-probe.svg`](high-static-pressure-probe.svg) | Static | Red-coded straight vertical stainless static probe connected via red pneumatic tubing to a high-limit static pressure gauge (`HI`) |
| **Low Static Pressure Probe** | [`low-static-pressure-probe.svg`](low-static-pressure-probe.svg) | Static | Blue-coded straight vertical stainless static probe connected via blue pneumatic tubing to a low-limit static pressure gauge (`LO`) |
| **Freezestat Probe** | [`freezestat-probe.svg`](freezestat-probe.svg) | Static | Serpentine copper capillary low-limit grid across a braced duct frame wired to a manual-reset freezestat control box |
| **Temp / Humidity Probe** | [`temp-humidity-probe.svg`](temp-humidity-probe.svg) | Static | Stainless-steel duct probe with slotted sintered tip descending directly from a NEMA 4X digital T/RH transmitter |
| **Return Fan** | [`return-fan.svg`](return-fan.svg) | Animated | Reverse-flow backward-inclined centrifugal return plenum fan with open inlet venturi ring, pedestal motor, and warm-amber return airflow |

## Highlights

- **Pure CSS-animated SVGs** — zero JavaScript required; works in browsers, `<img>` tags, Markdown/READMEs, and web apps.
- **Consistent 30° isometric projection** — mathematically projected `512×512` square canvases with identical standardized duct cross-sections and flanges, transparent backgrounds, matching galvanized sheet-metal gradients, bolts, cross-break creases, and cutaway bevels.
- **Interactive gallery** — open [`index.html`](index.html) locally (or via GitHub Pages) to preview all 20 elements side-by-side, pause/resume animations, adjust playback speed, toggle airflow indicators, copy SVG markup, or download individual files.

## Usage

### Embed directly in HTML

```html
<img src="supply-fan.svg" alt="Isometric supply fan in cutaway ductwork" width="256" height="256" />
```

### Customize animation speed (inline SVG)

When inlined in HTML, override the CSS custom properties on the `<svg>` element:

```css
svg {
  --fan-dur: 1.2s;   /* primary mechanical/thermal cycle period */
  --flow-dur: 0.9s;  /* airflow streamline speed (default: 1.1s) */
}
```

## Regenerating the SVGs

- [`supply-fan.svg`](supply-fan.svg) is generated by [`scripts/generate-svg.ps1`](scripts/generate-svg.ps1):

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/generate-svg.ps1
```

- All 19 additional AHU elements are generated by [`scripts/generate-elements.py`](scripts/generate-elements.py) (standard Python 3, no external dependencies):

```bash
python3 scripts/generate-elements.py
```
