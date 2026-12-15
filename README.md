# HVAC AHU Cutaway Elements (Animated SVG — 3D Isometric & 2D Elevation)

A modular collection of **44 standalone, square (`512×512`) vector illustrations** of Air Handler Unit (AHU) and VAV cutaway ductwork components — available in both **30° 3D Isometric (21 elements)** and **2D Orthographic Side-Elevation (23 elements)** sets, with pure CSS animations, standardized edge-to-edge companion flanges, and transparent backgrounds.

<p align="center">
  <img src="./supply-fan.svg" alt="3D Isometric Supply Fan" width="180" height="180" />
  <img src="./cold-coil.svg" alt="3D Isometric Cold Coil" width="180" height="180" />
  <img src="./2d/supply-fan.svg" alt="2D Elevation Supply Fan" width="180" height="180" />
  <img src="./2d/cold-coil.svg" alt="2D Elevation Cold Coil" width="180" height="180" />
</p>

## 3D Isometric Catalog (Root)

| Element | File | Animation | Description |
| :--- | :--- | :---: | :--- |
| **Supply Fan** | [`supply-fan.svg`](supply-fan.svg) | Animated | Exposed inline centrifugal supply fan wheel, inlet bulkhead cone, coaxial TEFC drive motor, and airflow |
| **Cold Coil** | [`cold-coil.svg`](cold-coil.svg) | Animated | Multi-row chilled-water finned cooling coil, blue chilled-water piping, condensate drain pan with falling drips, and warm→cool airflow |
| **Reheat / Preheat Coil** | [`reheat-coil.svg`](reheat-coil.svg) | Animated | Multi-row hot-water/steam finned heating coil, copper U-bends, top headers with red valve, rising heat shimmer, and cool→warm airflow |
| **Steam Humidifier** | [`steam-humidifier.svg`](steam-humidifier.svg) | Animated | Multi-tube stainless steam dispersion manifold with brass nozzles, billowing steam plumes, top modulating steam valve & PSI gauge, and steam-trap drain |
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

## 2D Elevation Catalog (`2d/`)

All 23 2D side-elevation cutaway tiles share a canonical `512×512` rectangular grid (horizontal ducts span `x = 0..512`, `y = 144..368`; vertical ducts span `y = 0..512`, `x = 144..368`) with flush `14 px` bolted companion end flanges so tiles butt together seamlessly edge-to-edge in any AHU/VAV schematic.

| Element | File | Animation | Description |
| :--- | :--- | :---: | :--- |
| **Supply Fan** | [`2d/supply-fan.svg`](2d/supply-fan.svg) | Animated | Belt-driven centrifugal supply scroll fan with backward-inclined wheel, spoked sheaves, animated V-belt, slide-base TEFC motor, and airflow |
| **Cold Coil** | [`2d/cold-coil.svg`](2d/cold-coil.svg) | Animated | Chilled-water finned cooling coil bank, blue chilled-water headers & valve, condensate drain pan with falling drips, and warm→cool airflow |
| **Reheat / Preheat Coil** | [`2d/reheat-coil.svg`](2d/reheat-coil.svg) | Animated | Hot-water/steam finned heating coil, copper U-bends, top headers with red valve, rising heat shimmer, and cool→warm airflow |
| **Steam Humidifier** | [`2d/steam-humidifier.svg`](2d/steam-humidifier.svg) | Animated | Stainless steam dispersion manifold with brass nozzles, billowing steam plumes, top modulating steam control valve & PSI gauge, and steam-trap drain |
| **Louvered Damper** | [`2d/louvered-damper.svg`](2d/louvered-damper.svg) | Animated | Horizontal duct modulating 90° parallel-blade airfoil louvers, linked crank bar, top rotary actuator, and synchronized airflow |
| **Vertical Louvered Damper** | [`2d/vertical-louvered-damper.svg`](2d/vertical-louvered-damper.svg) | Animated | Vertical duct modulating 90° parallel-blade louvers with external linkage, side rotary actuator, and downward airflow |
| **Filters** | [`2d/filter-bank.svg`](2d/filter-bank.svg) | Static | Deep-pleated MERV filter bank rack with pull handles and top differential pressure gauge |
| **Duct Splitter (Right + Down)** | [`2d/y-duct-splitter-vertical.svg`](2d/y-duct-splitter-vertical.svg) | Static | Horizontal `+X` duct with bolted bottom tee branch (`Z` arrow) |
| **Return Duct Splitter (Left + Up)** | [`2d/return-duct-splitter.svg`](2d/return-duct-splitter.svg) | Static | Horizontal `-X` return duct with bolted top rise branch (`Z` arrow) |
| **Wye Duct Splitter (+X to +Y / -Y)** | [`2d/wye-splitter-xy.svg`](2d/wye-splitter-xy.svg) | Static | Symmetric `+X` bullhead wye splitter branching upward (`+Y`) to the top flange and downward (`-Y`) to the bottom flange |
| **4-Way Duct Splitter** | [`2d/duct-tee-4way.svg`](2d/duct-tee-4way.svg) | Static | 4-way horizontal and vertical cross-tee junction with bolted companion flanges on all four edges |
| **90° Duct Elbow (Left to Down)** | [`2d/duct-elbow-down.svg`](2d/duct-elbow-down.svg) | Static | Radiused 90° galvanized vertical turn connecting left horizontal duct to downward vertical duct |
| **90° Duct Elbow (Bottom to Right)** | [`2d/duct-elbow-up.svg`](2d/duct-elbow-up.svg) | Static | Radiused 90° galvanized vertical turn connecting bottom vertical duct to right horizontal duct |
| **90° Duct Elbow (-Y to +X)** | [`2d/duct-elbow-top-right.svg`](2d/duct-elbow-top-right.svg) | Static | Radiused 90° galvanized vertical turn taking downward (`-Y`) airflow from the top flange to rightward (`+X`) airflow out the right flange |
| **Blank Duct (Horizontal)** | [`2d/duct-section.svg`](2d/duct-section.svg) | Static | Straight galvanized horizontal duct run with cross-break shading and flush bolted end flanges |
| **Blank Duct (Vertical)** | [`2d/vertical-duct-section.svg`](2d/vertical-duct-section.svg) | Static | Straight galvanized vertical duct riser with cross-break shading and flush bolted top/bottom flanges |
| **Fan Wall** | [`2d/fan-wall.svg`](2d/fan-wall.svg) | Animated | Modular 2-row direct-drive EC plenum fan array with synchronized spinning impellers, top VFD enclosure, and parallel airflow |
| **Air Velocity Sensor** | [`2d/air-velocity-sensor.svg`](2d/air-velocity-sensor.svg) | Static | Dual-strut aerodynamic airflow measuring station with sensing nodes and digital FPM transmitter |
| **High Static Pressure Probe** | [`2d/high-static-pressure-probe.svg`](2d/high-static-pressure-probe.svg) | Static | Straight vertical stainless static probe connected via red pneumatic tubing to a high-limit static pressure gauge (`HI`) |
| **Low Static Pressure Probe** | [`2d/low-static-pressure-probe.svg`](2d/low-static-pressure-probe.svg) | Static | Straight vertical stainless static probe connected via blue pneumatic tubing to a low-limit static pressure gauge (`LO`) |
| **Freezestat Probe** | [`2d/freezestat-probe.svg`](2d/freezestat-probe.svg) | Static | Serpentine copper capillary low-limit grid across a braced duct frame wired to a manual-reset freezestat control box |
| **Temp / Humidity Probe** | [`2d/temp-humidity-probe.svg`](2d/temp-humidity-probe.svg) | Static | Straight stainless duct probe with slotted sintered tip descending from a NEMA 4X digital T/RH transmitter |
| **Return Fan** | [`2d/return-fan.svg`](2d/return-fan.svg) | Animated | Belt-driven reverse-flow centrifugal return scroll fan with spoked sheaves, animated V-belt, slide-base TEFC motor, and amber right→left airflow |

## Highlights

- **Pure CSS-animated SVGs** — zero JavaScript required; works in browsers, `<img>` tags, Markdown/READMEs, and web apps.
- **Two complete matching perspectives** — 21 mathematically projected 30° isometric tiles at repo root plus 23 edge-to-edge 2D orthographic side-elevation tiles in [`2d/`](2d/), sharing identical styling, galvanized shading, bolted flanges, and CSS variables.
- **Interactive gallery** — open [`index.html`](index.html) locally (or via GitHub Pages: `#3d` / `#2d`) to switch between **3D Isometric (21)** and **2D Elevation (23)**, pause/resume animations, adjust playback speed, toggle airflow indicators, copy SVG markup, or download individual files.

## Usage

### Embed directly in HTML

```html
<!-- 3D Isometric -->
<img src="supply-fan.svg" alt="Isometric supply fan in cutaway ductwork" width="256" height="256" />

<!-- 2D Orthographic Elevation (tiles cleanly side-by-side with 0px gap) -->
<img src="2d/filter-bank.svg" alt="2D Filters" width="256" height="256" /><img src="2d/cold-coil.svg" alt="2D Cold Coil" width="256" height="256" /><img src="2d/supply-fan.svg" alt="2D Supply Fan" width="256" height="256" />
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

- 3D [`supply-fan.svg`](supply-fan.svg) is generated by [`scripts/generate-svg.ps1`](scripts/generate-svg.ps1):

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/generate-svg.ps1
```

- All 20 additional 3D AHU elements are generated by [`scripts/generate-elements.py`](scripts/generate-elements.py) (standard Python 3, no external dependencies):

```bash
python3 scripts/generate-elements.py
```

- All 23 2D elevation AHU elements in [`2d/`](2d/) are generated by [`scripts/generate-2d-elements.py`](scripts/generate-2d-elements.py) (standard Python 3, no external dependencies):

```bash
python3 scripts/generate-2d-elements.py
```
