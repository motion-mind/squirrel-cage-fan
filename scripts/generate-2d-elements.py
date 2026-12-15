#!/usr/bin/env python3
"""Procedural 2D orthographic side-elevation SVG generator for HVAC AHU/VAV cutaway elements.

Generates 20 standalone 512x512 square 2D orthographic SVGs in `2d/` on one canonical
edge-to-edge modular rectangular grid (horizontal ducts y in [144, 368], vertical ducts
x in [144, 368], bolted companion flanges flush at 0 and 512) with pure CSS animations
and transparent backgrounds:
  1.  2d/supply-fan.svg                  (animated)
  2.  2d/cold-coil.svg                   (animated)
  3.  2d/reheat-coil.svg                 (animated)
  4.  2d/louvered-damper.svg             (animated)
  5.  2d/vertical-louvered-damper.svg    (animated)
  6.  2d/filter-bank.svg
  7.  2d/y-duct-splitter-vertical.svg
  8.  2d/return-duct-splitter.svg
  9.  2d/duct-tee-4way.svg
  10. 2d/duct-elbow-down.svg
  11. 2d/duct-elbow-up.svg
  12. 2d/duct-section.svg
  13. 2d/vertical-duct-section.svg
  14. 2d/fan-wall.svg                    (animated)
  15. 2d/air-velocity-sensor.svg
  16. 2d/high-static-pressure-probe.svg
  17. 2d/low-static-pressure-probe.svg
  18. 2d/freezestat-probe.svg
  19. 2d/temp-humidity-probe.svg
  20. 2d/return-fan.svg                  (animated)
"""

from __future__ import annotations

import math
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT_DIR / "2d"

# Canonical 2D modular grid constants (0.00 px edge-to-edge flange parity)
CANVAS = 512.0
D0 = 144.0      # Outer duct wall start (top for horizontal, left for vertical)
D1 = 368.0      # Outer duct wall end   (bottom for horizontal, right for vertical)
WALL = 12.0     # Sheet-metal cutaway wall thickness
I0 = D0 + WALL  # 156.0 inner chamber bound start
I1 = D1 - WALL  # 356.0 inner chamber bound end
MID = 256.0     # Centerline of both horizontal and vertical ducts
FL_W = 14.0     # End flange width flush to tile edge (0..14 and 498..512)
FL_PAD = 16.0   # Flange protrusion past duct wall (128..384)
F0 = D0 - FL_PAD  # 128.0
F1 = D1 + FL_PAD  # 384.0


def fmt(v: float) -> str:
    d = Decimal(f"{v:.15g}").quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if d == 0:
        return "0.00"
    return f"{d:.2f}"


COMMON_DEFS = """    <linearGradient id="ductBodyV" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#e2e8f0"/>
      <stop offset="18%" stop-color="#cbd5e1"/>
      <stop offset="52%" stop-color="#94a3b8"/>
      <stop offset="86%" stop-color="#7c8ea3"/>
      <stop offset="100%" stop-color="#64748b"/>
    </linearGradient>
    <linearGradient id="ductBodyH" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#e2e8f0"/>
      <stop offset="20%" stop-color="#cbd5e1"/>
      <stop offset="55%" stop-color="#94a3b8"/>
      <stop offset="88%" stop-color="#7c8ea3"/>
      <stop offset="100%" stop-color="#64748b"/>
    </linearGradient>
    <linearGradient id="wallEdgeV" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#f1f5f9"/>
      <stop offset="50%" stop-color="#cbd5e1"/>
      <stop offset="100%" stop-color="#64748b"/>
    </linearGradient>
    <linearGradient id="wallEdgeH" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#f1f5f9"/>
      <stop offset="50%" stop-color="#cbd5e1"/>
      <stop offset="100%" stop-color="#64748b"/>
    </linearGradient>
    <linearGradient id="flangeMetalV" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#cbd5e1"/>
      <stop offset="50%" stop-color="#94a3b8"/>
      <stop offset="100%" stop-color="#64748b"/>
    </linearGradient>
    <linearGradient id="flangeMetalH" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#cbd5e1"/>
      <stop offset="50%" stop-color="#94a3b8"/>
      <stop offset="100%" stop-color="#64748b"/>
    </linearGradient>
    <linearGradient id="chamberBgV" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#0b1120"/>
      <stop offset="22%" stop-color="#152033"/>
      <stop offset="78%" stop-color="#1a273d"/>
      <stop offset="100%" stop-color="#0b1120"/>
    </linearGradient>
    <linearGradient id="chamberBgH" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0b1120"/>
      <stop offset="22%" stop-color="#152033"/>
      <stop offset="78%" stop-color="#1a273d"/>
      <stop offset="100%" stop-color="#0b1120"/>
    </linearGradient>
    <linearGradient id="bulkheadBlue" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#5b89b8"/>
      <stop offset="50%" stop-color="#35618a"/>
      <stop offset="100%" stop-color="#1e3c59"/>
    </linearGradient>
    <linearGradient id="motorBlueV" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#6b9cc9"/>
      <stop offset="32%" stop-color="#45739e"/>
      <stop offset="72%" stop-color="#2c5175"/>
      <stop offset="100%" stop-color="#1a344d"/>
    </linearGradient>
    <linearGradient id="steelV" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#f8fafc"/>
      <stop offset="45%" stop-color="#cbd5e1"/>
      <stop offset="100%" stop-color="#475569"/>
    </linearGradient>
    <linearGradient id="steelH" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#f8fafc"/>
      <stop offset="45%" stop-color="#cbd5e1"/>
      <stop offset="100%" stop-color="#475569"/>
    </linearGradient>
    <linearGradient id="chilledPipeH" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#7dd3fc"/>
      <stop offset="45%" stop-color="#0284c7"/>
      <stop offset="100%" stop-color="#0c4a6e"/>
    </linearGradient>
    <linearGradient id="chilledPipeV" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#7dd3fc"/>
      <stop offset="45%" stop-color="#0284c7"/>
      <stop offset="100%" stop-color="#0c4a6e"/>
    </linearGradient>
    <linearGradient id="copperPipeH" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#f6b282"/>
      <stop offset="45%" stop-color="#d97736"/>
      <stop offset="100%" stop-color="#8a3d14"/>
    </linearGradient>
    <linearGradient id="copperPipeV" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#f6b282"/>
      <stop offset="45%" stop-color="#d97736"/>
      <stop offset="100%" stop-color="#8a3d14"/>
    </linearGradient>
    <linearGradient id="actuatorOrange" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#fb923c"/>
      <stop offset="55%" stop-color="#ea580c"/>
      <stop offset="100%" stop-color="#9a3412"/>
    </linearGradient>"""


def wrap_svg(title: str, desc: str, style_css: str, extra_defs: str, body: str) -> str:
    style_block = f"  <style>\n{style_css}\n  </style>\n" if style_css.strip() else ""
    defs_body = COMMON_DEFS + (f"\n{extra_defs}" if extra_defs.strip() else "")
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" '
        'role="img" aria-labelledby="title desc">\n'
        f'  <title id="title">{title}</title>\n'
        f'  <desc id="desc">{desc}</desc>\n'
        f"{style_block}"
        f"  <defs>\n{defs_body}\n  </defs>\n\n"
        f"{body}\n"
        "</svg>\n"
    )


# ==============================================================================
# Shared 2D Ductwork, Flange, Cross-Break & Airflow Helpers
# ==============================================================================
def flange_v(x: float, w: float = FL_W, y0: float = F0, y1: float = F1) -> str:
    """Vertical bolted flange strip (for horizontal ducts), spanning [x, x+w] x [y0, y1]."""
    h = y1 - y0
    xm = x + w * 0.5
    lines = [
        f'    <rect x="{fmt(x)}" y="{fmt(y0)}" width="{fmt(w)}" height="{fmt(h)}" rx="1.5" fill="url(#flangeMetalV)" stroke="#1e293b" stroke-width="1.8"/>',
        f'    <line x1="{fmt(x + 2.2)}" y1="{fmt(y0 + 2)}" x2="{fmt(x + 2.2)}" y2="{fmt(y1 - 2)}" stroke="#f8fafc" stroke-width="1.0" opacity="0.55"/>',
    ]
    for by in (y0 + 9.0, D0 + 28.0, MID, D1 - 28.0, y1 - 9.0):
        lines.append(f'    <circle cx="{fmt(xm)}" cy="{fmt(by)}" r="2.6" fill="#e2e8f0" stroke="#1e293b" stroke-width="1.0"/>')
    return "\n".join(lines)


def flange_h(y: float, h: float = FL_W, x0: float = F0, x1: float = F1) -> str:
    """Horizontal bolted flange strip (for vertical ducts), spanning [x0, x1] x [y, y+h]."""
    w = x1 - x0
    ym = y + h * 0.5
    lines = [
        f'    <rect x="{fmt(x0)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" rx="1.5" fill="url(#flangeMetalH)" stroke="#1e293b" stroke-width="1.8"/>',
        f'    <line x1="{fmt(x0 + 2)}" y1="{fmt(y + 2.2)}" x2="{fmt(x1 - 2)}" y2="{fmt(y + 2.2)}" stroke="#f8fafc" stroke-width="1.0" opacity="0.55"/>',
    ]
    for bx in (x0 + 9.0, D0 + 28.0, MID, D1 - 28.0, x1 - 9.0):
        lines.append(f'    <circle cx="{fmt(bx)}" cy="{fmt(ym)}" r="2.6" fill="#e2e8f0" stroke="#1e293b" stroke-width="1.0"/>')
    return "\n".join(lines)


def solid_panel_h(x0: float, x1: float, y0: float = D0, y1: float = D1) -> str:
    """Enclosed galvanized horizontal duct panel with X cross-break shading & creases."""
    w, h = x1 - x0, y1 - y0
    xm, ym = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    return "\n".join(
        [
            f'    <rect x="{fmt(x0)}" y="{fmt(y0)}" width="{fmt(w)}" height="{fmt(h)}" fill="url(#ductBodyV)" stroke="#1e293b" stroke-width="1.8"/>',
            f'    <polygon points="{fmt(x0+2)},{fmt(y0+2)} {fmt(x1-2)},{fmt(y0+2)} {fmt(xm)},{fmt(ym)}" fill="#ffffff" opacity="0.16"/>',
            f'    <polygon points="{fmt(x0+2)},{fmt(y1-2)} {fmt(x1-2)},{fmt(y1-2)} {fmt(xm)},{fmt(ym)}" fill="#0f172a" opacity="0.11"/>',
            f'    <line x1="{fmt(x0+2)}" y1="{fmt(y0+2)}" x2="{fmt(x1-2)}" y2="{fmt(y1-2)}" stroke="#475569" stroke-width="1.0" opacity="0.48"/>',
            f'    <line x1="{fmt(x1-2)}" y1="{fmt(y0+2)}" x2="{fmt(x0+2)}" y2="{fmt(y1-2)}" stroke="#f8fafc" stroke-width="1.0" opacity="0.55"/>',
        ]
    )


def solid_panel_v(y0: float, y1: float, x0: float = D0, x1: float = D1) -> str:
    """Enclosed galvanized vertical duct panel with X cross-break shading & creases."""
    w, h = x1 - x0, y1 - y0
    xm, ym = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    return "\n".join(
        [
            f'    <rect x="{fmt(x0)}" y="{fmt(y0)}" width="{fmt(w)}" height="{fmt(h)}" fill="url(#ductBodyH)" stroke="#1e293b" stroke-width="1.8"/>',
            f'    <polygon points="{fmt(x0+2)},{fmt(y0+2)} {fmt(x0+2)},{fmt(y1-2)} {fmt(xm)},{fmt(ym)}" fill="#ffffff" opacity="0.15"/>',
            f'    <polygon points="{fmt(x1-2)},{fmt(y0+2)} {fmt(x1-2)},{fmt(y1-2)} {fmt(xm)},{fmt(ym)}" fill="#0f172a" opacity="0.11"/>',
            f'    <line x1="{fmt(x0+2)}" y1="{fmt(y0+2)}" x2="{fmt(x1-2)}" y2="{fmt(y1-2)}" stroke="#475569" stroke-width="1.0" opacity="0.48"/>',
            f'    <line x1="{fmt(x1-2)}" y1="{fmt(y0+2)}" x2="{fmt(x0+2)}" y2="{fmt(y1-2)}" stroke="#f8fafc" stroke-width="1.0" opacity="0.55"/>',
        ]
    )


def horiz_cutaway_back(seams: tuple[float, ...] = (140.0, 256.0, 372.0)) -> str:
    """Dark interior chamber backing for horizontal 2D cutaway blocks (x in [14, 498], y in [156, 356])."""
    lines = [
        '  <g id="chamber-interior">',
        f'    <rect x="{fmt(FL_W)}" y="{fmt(I0)}" width="{fmt(CANVAS - 2 * FL_W)}" height="{fmt(I1 - I0)}" fill="url(#chamberBgV)"/>',
    ]
    for sx in seams:
        lines.append(
            f'    <line x1="{fmt(sx)}" y1="{fmt(I0)}" x2="{fmt(sx)}" y2="{fmt(I1)}" stroke="#334155" stroke-width="1.1" opacity="0.55"/>'
        )
    # Subtle top/bottom inner shadow strips for cutaway depth
    lines.append(f'    <rect x="{fmt(FL_W)}" y="{fmt(I0)}" width="{fmt(CANVAS - 2 * FL_W)}" height="9" fill="#020617" opacity="0.42"/>')
    lines.append(f'    <rect x="{fmt(FL_W)}" y="{fmt(I1 - 9)}" width="{fmt(CANVAS - 2 * FL_W)}" height="9" fill="#020617" opacity="0.42"/>')
    lines.append("  </g>")
    return "\n".join(lines)


def horiz_cutaway_shell(cut_x0: float = 58.0, cut_x1: float = 454.0) -> str:
    """Foreground galvanized horizontal duct shell with beveled cutaway window + flush companion flanges."""
    lines = ['  <g id="duct-shell">']
    # Left & right intact collars between end flanges and cutaway window
    lines.append(solid_panel_h(FL_W, cut_x0))
    lines.append(solid_panel_h(cut_x1, CANVAS - FL_W))
    # Top and bottom sheet-metal walls above/below cutaway window
    lines.append(
        f'    <rect x="{fmt(cut_x0)}" y="{fmt(D0)}" width="{fmt(cut_x1 - cut_x0)}" height="{fmt(WALL)}" fill="url(#wallEdgeV)" stroke="#1e293b" stroke-width="1.8"/>'
    )
    lines.append(
        f'    <rect x="{fmt(cut_x0)}" y="{fmt(I1)}" width="{fmt(cut_x1 - cut_x0)}" height="{fmt(WALL)}" fill="url(#wallEdgeV)" stroke="#1e293b" stroke-width="1.8"/>'
    )
    # Crisp inner cutaway bevel frame highlight
    lines.append(
        f'    <rect x="{fmt(cut_x0)}" y="{fmt(I0)}" width="{fmt(cut_x1 - cut_x0)}" height="{fmt(I1 - I0)}" fill="none" stroke="#f8fafc" stroke-width="1.3" opacity="0.55"/>'
    )
    # Subtle rivets along top and bottom walls
    for rx in (cut_x0 + 26.0, 170.0, 256.0, 342.0, cut_x1 - 26.0):
        lines.append(f'    <circle cx="{fmt(rx)}" cy="{fmt(D0 + WALL * 0.5)}" r="1.7" fill="#e2e8f0" stroke="#1e293b" stroke-width="0.7"/>')
        lines.append(f'    <circle cx="{fmt(rx)}" cy="{fmt(I1 + WALL * 0.5)}" r="1.7" fill="#e2e8f0" stroke="#1e293b" stroke-width="0.7"/>')
    # Flush left & right companion end flanges (x in [0, 14] and [498, 512])
    lines.append(flange_v(0.0))
    lines.append(flange_v(CANVAS - FL_W))
    lines.append("  </g>")
    return "\n".join(lines)


def vert_cutaway_back(seams: tuple[float, ...] = (140.0, 256.0, 372.0)) -> str:
    """Dark interior chamber backing for vertical 2D cutaway blocks (x in [156, 356], y in [14, 498])."""
    lines = [
        '  <g id="chamber-interior">',
        f'    <rect x="{fmt(I0)}" y="{fmt(FL_W)}" width="{fmt(I1 - I0)}" height="{fmt(CANVAS - 2 * FL_W)}" fill="url(#chamberBgH)"/>',
    ]
    for sy in seams:
        lines.append(
            f'    <line x1="{fmt(I0)}" y1="{fmt(sy)}" x2="{fmt(I1)}" y2="{fmt(sy)}" stroke="#334155" stroke-width="1.1" opacity="0.55"/>'
        )
    lines.append(f'    <rect x="{fmt(I0)}" y="{fmt(FL_W)}" width="9" height="{fmt(CANVAS - 2 * FL_W)}" fill="#020617" opacity="0.42"/>')
    lines.append(f'    <rect x="{fmt(I1 - 9)}" y="{fmt(FL_W)}" width="9" height="{fmt(CANVAS - 2 * FL_W)}" fill="#020617" opacity="0.42"/>')
    lines.append("  </g>")
    return "\n".join(lines)


def vert_cutaway_shell(cut_y0: float = 58.0, cut_y1: float = 454.0) -> str:
    """Foreground galvanized vertical duct shell with beveled cutaway window + flush companion flanges."""
    lines = ['  <g id="duct-shell">']
    lines.append(solid_panel_v(FL_W, cut_y0))
    lines.append(solid_panel_v(cut_y1, CANVAS - FL_W))
    lines.append(
        f'    <rect x="{fmt(D0)}" y="{fmt(cut_y0)}" width="{fmt(WALL)}" height="{fmt(cut_y1 - cut_y0)}" fill="url(#wallEdgeH)" stroke="#1e293b" stroke-width="1.8"/>'
    )
    lines.append(
        f'    <rect x="{fmt(I1)}" y="{fmt(cut_y0)}" width="{fmt(WALL)}" height="{fmt(cut_y1 - cut_y0)}" fill="url(#wallEdgeH)" stroke="#1e293b" stroke-width="1.8"/>'
    )
    lines.append(
        f'    <rect x="{fmt(I0)}" y="{fmt(cut_y0)}" width="{fmt(I1 - I0)}" height="{fmt(cut_y1 - cut_y0)}" fill="none" stroke="#f8fafc" stroke-width="1.3" opacity="0.55"/>'
    )
    for ry in (cut_y0 + 26.0, 170.0, 256.0, 342.0, cut_y1 - 26.0):
        lines.append(f'    <circle cx="{fmt(D0 + WALL * 0.5)}" cy="{fmt(ry)}" r="1.7" fill="#e2e8f0" stroke="#1e293b" stroke-width="0.7"/>')
        lines.append(f'    <circle cx="{fmt(I1 + WALL * 0.5)}" cy="{fmt(ry)}" r="1.7" fill="#e2e8f0" stroke="#1e293b" stroke-width="0.7"/>')
    lines.append(flange_h(0.0))
    lines.append(flange_h(CANVAS - FL_W))
    lines.append("  </g>")
    return "\n".join(lines)


def arrow_2d(
    p0: tuple[float, float],
    p1: tuple[float, float],
    color: str = "#38bdf8",
    delay: str = "0s",
    animated: bool = True,
    sw: float = 3.0,
    head: float = 8.0,
    indent: str = "    ",
) -> list[str]:
    """Crisp 2D directional airflow arrow (animated dashed stream or static indicator)."""
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    dist = math.hypot(dx, dy) or 1.0
    ux, uy = dx / dist, dy / dist
    px, py = -uy, ux
    h1 = (x1 - ux * head + px * head * 0.52, y1 - uy * head + py * head * 0.52)
    h2 = (x1 - ux * head - px * head * 0.52, y1 - uy * head - py * head * 0.52)
    d_line = f"M {fmt(x0)},{fmt(y0)} L {fmt(x1)},{fmt(y1)}"
    d_head = f"M {fmt(h1[0])},{fmt(h1[1])} L {fmt(x1)},{fmt(y1)} L {fmt(h2[0])},{fmt(h2[1])}"
    if animated:
        return [
            f'{indent}<path d="{d_line}" stroke="{color}" stroke-width="{sw - 0.5:.1f}" opacity="0.24"/>',
            f'{indent}<path d="{d_line}" class="airflow-line" style="animation-delay:{delay}" stroke="{color}" stroke-width="{sw:.1f}"/>',
            f'{indent}<path d="{d_head}" stroke="{color}" stroke-width="{max(2.0, sw - 0.5):.1f}" stroke-linejoin="round" opacity="0.90"/>',
        ]
    return [
        f'{indent}<path d="{d_line}" stroke="#0f172a" stroke-width="{sw + 2.4:.1f}" opacity="0.45"/>',
        f'{indent}<path d="{d_head}" stroke="#0f172a" stroke-width="{sw + 2.0:.1f}" stroke-linejoin="round" opacity="0.45"/>',
        f'{indent}<path d="{d_line}" stroke="{color}" stroke-width="{sw:.1f}" opacity="0.95"/>',
        f'{indent}<path d="{d_head}" stroke="{color}" stroke-width="{max(2.0, sw - 0.3):.1f}" stroke-linejoin="round" opacity="0.98"/>',
    ]


def spinning_impeller_2d(
    cx: float,
    cy: float,
    r_out: float,
    r_in: float,
    n_blades: int,
    spin_cls: str,
    reverse: bool = False,
) -> list[str]:
    """2D side-view / radial impeller rotor with backward-inclined centrifugal blades and riveted hub."""
    sign = 1.0 if reverse else -1.0
    blades = []
    for i in range(n_blades):
        a0 = i * 2.0 * math.pi / n_blades
        a_m = a0 + sign * math.radians(14.0)
        a_1 = a0 + sign * math.radians(28.0)
        th = math.radians(11.0)
        rm = (r_in + r_out) * 0.54
        p0 = (r_in * math.cos(a0), r_in * math.sin(a0))
        pm1 = (rm * math.cos(a_m), rm * math.sin(a_m))
        p1 = (r_out * math.cos(a_1), r_out * math.sin(a_1))
        p1b = (r_out * math.cos(a_1 + th), r_out * math.sin(a_1 + th))
        pm2 = (rm * math.cos(a_m + th * 1.05), rm * math.sin(a_m + th * 1.05))
        p0b = (r_in * math.cos(a0 + th * 0.9), r_in * math.sin(a0 + th * 0.9))
        blades.append(
            f"M {fmt(p0[0])},{fmt(p0[1])} Q {fmt(pm1[0])},{fmt(pm1[1])} {fmt(p1[0])},{fmt(p1[1])} "
            f"L {fmt(p1b[0])},{fmt(p1b[1])} Q {fmt(pm2[0])},{fmt(pm2[1])} {fmt(p0b[0])},{fmt(p0b[1])} Z"
        )
    return [
        f'    <g transform="translate({fmt(cx)},{fmt(cy)})">',
        f'      <circle cx="0" cy="0" r="{fmt(r_out + 4.0)}" fill="#0b1120" stroke="#334155" stroke-width="2.0"/>',
        f'      <g class="{spin_cls}">',
        f'        <circle cx="0" cy="0" r="{fmt(r_out + 1.5)}" fill="none" stroke="#94a3b8" stroke-width="3.2"/>',
        f'        <path d="{" ".join(blades)}" fill="#cbd5e1" stroke="#0f172a" stroke-width="1.2" stroke-linejoin="round"/>',
        f'        <circle cx="0" cy="0" r="{fmt(r_in + 1.5)}" fill="#475569" stroke="#0f172a" stroke-width="1.4"/>',
        f'        <circle cx="0" cy="0" r="{fmt(r_in * 0.48)}" fill="#94a3b8" stroke="#0f172a" stroke-width="1.2"/>',
        f'        <rect x="{fmt(r_in * 0.12)}" y="-2.2" width="{fmt(r_in * 0.34)}" height="4.4" rx="0.8" fill="#0f172a"/>',
        "      </g>",
        "    </g>",
    ]


# ==============================================================================
# 1. Supply Fan & 20. Return Fan (2D Belt-Driven Side-Elevation Cutaway, Animated)
# ==============================================================================
def _pulley_sheave_2d(cx: float, cy: float, r: float, spin_cls: str, n_spokes: int = 4) -> list[str]:
    """Cast-iron V-belt sheave (pulley) with groove rim, rotating spokes, and keyed hub."""
    spokes = []
    r_inner = r - 4.2
    r_hub = max(4.2, r * 0.34)
    for i in range(n_spokes):
        ang = i * 2.0 * math.pi / n_spokes
        x1, y1 = r_hub * math.cos(ang), r_hub * math.sin(ang)
        x2, y2 = r_inner * math.cos(ang), r_inner * math.sin(ang)
        spokes.append(
            f'        <line x1="{fmt(x1)}" y1="{fmt(y1)}" x2="{fmt(x2)}" y2="{fmt(y2)}" '
            f'stroke="#94a3b8" stroke-width="{fmt(max(2.0, r * 0.14))}" stroke-linecap="round"/>'
        )
    return [
        f'    <g transform="translate({fmt(cx)},{fmt(cy)})">',
        f'      <circle cx="0" cy="0" r="{fmt(r + 1.4)}" fill="#1e293b" stroke="#0f172a" stroke-width="1.4"/>',
        f'      <circle cx="0" cy="0" r="{fmt(r - 1.2)}" fill="#475569" stroke="#0f172a" stroke-width="1.1"/>',
        f'      <circle cx="0" cy="0" r="{fmt(r_inner)}" fill="#1e293b" stroke="#0f172a" stroke-width="1.0"/>',
        f'      <g class="{spin_cls}">',
        *spokes,
        f'        <circle cx="0" cy="0" r="{fmt(r_hub)}" fill="#cbd5e1" stroke="#0f172a" stroke-width="1.2"/>',
        f'        <rect x="{fmt(r_hub * 0.15)}" y="-1.7" width="{fmt(r_hub * 0.65)}" height="3.4" rx="0.6" fill="#0f172a"/>',
        f'        <circle cx="{fmt(-r_inner * 0.68)}" cy="0" r="1.6" fill="#f8fafc"/>',
        "      </g>",
        "    </g>",
    ]


def _belt_loop_path(x1: float, y1: float, r1: float, x2: float, y2: float, r2: float) -> str:
    """Exact clockwise external-tangent SVG path wrapping around fan sheave (r1 > r2) and motor sheave (r2)."""
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    theta = math.atan2(dy, dx)
    alpha = math.acos(max(-1.0, min(1.0, (r1 - r2) / dist)))
    a_a = theta - alpha
    a_b = theta + alpha
    t1a = (x1 + r1 * math.cos(a_a), y1 + r1 * math.sin(a_a))
    t2a = (x2 + r2 * math.cos(a_a), y2 + r2 * math.sin(a_a))
    t2b = (x2 + r2 * math.cos(a_b), y2 + r2 * math.sin(a_b))
    t1b = (x1 + r1 * math.cos(a_b), y1 + r1 * math.sin(a_b))
    return (
        f"M {fmt(t1a[0])},{fmt(t1a[1])} "
        f"L {fmt(t2a[0])},{fmt(t2a[1])} "
        f"A {fmt(r2)},{fmt(r2)} 0 0 1 {fmt(t2b[0])},{fmt(t2b[1])} "
        f"L {fmt(t1b[0])},{fmt(t1b[1])} "
        f"A {fmt(r1)},{fmt(r1)} 0 1 1 {fmt(t1a[0])},{fmt(t1a[1])} Z"
    )


def build_fan_2d_svg(is_return: bool = False) -> str:
    color = "#f59e0b" if is_return else "#38bdf8"
    kf_fan = "ret2dFanSpin" if is_return else "sup2dFanSpin"
    kf_mot = "ret2dMotSpin" if is_return else "sup2dMotSpin"
    kf_belt = "ret2dBeltRun" if is_return else "sup2dBeltRun"
    spin_dir = "-360deg" if is_return else "360deg"
    belt_from, belt_to = ("0", "18") if is_return else ("18", "0")

    style = f"""    .airflow-line {{
      stroke-dasharray: 16 26;
      animation: airFlowMove2d var(--flow-dur, 1.1s) linear infinite;
    }}
    .fan-spin {{
      transform-box: view-box;
      transform-origin: 0px 0px;
      animation: {kf_fan} var(--fan-dur, 1.4s) linear infinite;
    }}
    .motor-spin {{
      transform-box: view-box;
      transform-origin: 0px 0px;
      animation: {kf_mot} calc(var(--fan-dur, 1.4s) * 0.62) linear infinite;
    }}
    .belt-run {{
      stroke-dasharray: 8 10;
      animation: {kf_belt} calc(var(--fan-dur, 1.4s) * 0.42) linear infinite;
    }}
    @keyframes airFlowMove2d {{
      from {{ stroke-dashoffset: 42; }}
      to   {{ stroke-dashoffset: 0; }}
    }}
    @keyframes {kf_fan} {{
      from {{ transform: rotate(0deg); }}
      to   {{ transform: rotate({spin_dir}); }}
    }}
    @keyframes {kf_mot} {{
      from {{ transform: rotate(0deg); }}
      to   {{ transform: rotate({spin_dir}); }}
    }}
    @keyframes {kf_belt} {{
      from {{ stroke-dashoffset: {belt_from}; }}
      to   {{ stroke-dashoffset: {belt_to}; }}
    }}"""

    body_parts = [horiz_cutaway_back((140.0, 260.0, 380.0))]

    # Airflow arrows inside chamber (entering intake side -> discharging tangentially out top of scroll)
    flow = ['  <g id="chamber-airflow" class="airflow-group" fill="none" stroke-linecap="round">']
    if not is_return:
        for sy, dl in [(198.0, "0s"), (252.0, "-0.35s"), (306.0, "-0.7s")]:
            flow.extend(arrow_2d((66.0, sy), (138.0, sy), color, dl, True, 3.0, 7.5, "    "))
        for sy, dl in [(188.0, "-0.15s"), (218.0, "-0.55s")]:
            flow.extend(arrow_2d((286.0, sy), (444.0, sy), color, dl, True, 3.2, 8.0, "    "))
    else:
        for sy, dl in [(198.0, "0s"), (252.0, "-0.35s"), (306.0, "-0.7s")]:
            flow.extend(arrow_2d((446.0, sy), (374.0, sy), color, dl, True, 3.0, 7.5, "    "))
        for sy, dl in [(188.0, "-0.15s"), (218.0, "-0.55s")]:
            flow.extend(arrow_2d((226.0, sy), (68.0, sy), color, dl, True, 3.2, 8.0, "    "))
    flow.append("  </g>")
    body_parts.append("\n".join(flow))

    # Belt-driven centrifugal fan geometry (exact mirror between supply and return)
    cx_f, cy_f = (212.0, 240.0) if not is_return else (300.0, 240.0)
    cx_m, cy_m = (358.0, 296.0) if not is_return else (154.0, 296.0)
    r_wheel = 54.0
    r_f_sheave = 20.5
    r_m_sheave = 12.5

    mech = ['  <g id="belt-driven-fan-assembly">']

    # Common structural steel vibration-isolated fan/motor skid base on chamber floor (y = 338..355)
    skid_x0, skid_x1 = (138.0, 410.0) if not is_return else (102.0, 374.0)
    mech.append(
        f'    <rect x="{fmt(skid_x0)}" y="340" width="{fmt(skid_x1 - skid_x0)}" height="9" rx="1.5" '
        f'fill="#64748b" stroke="#0f172a" stroke-width="1.5"/>'
    )
    # Vibration isolator springs under skid base
    for sp_x in (skid_x0 + 18.0, (skid_x0 + skid_x1) * 0.5, skid_x1 - 18.0):
        mech.append(f'    <rect x="{fmt(sp_x - 8)}" y="349" width="16" height="7" rx="1.5" fill="#f59e0b" stroke="#0f172a" stroke-width="1.2"/>')
        mech.append(f'    <line x1="{fmt(sp_x - 6)}" y1="352.5" x2="{fmt(sp_x + 6)}" y2="352.5" stroke="#0f172a" stroke-width="1.1"/>')

    # Centrifugal fan scroll volute housing with tangential horizontal discharge chute
    if not is_return:
        # Scroll volute around (212, 240), radius 64, discharging right at y in [176, 236] out to x = 296
        scroll_d = (
            "M 212,176 L 294,176 L 294,234 L 274,234 "
            "A 64,64 0 1 1 212,176 Z"
        )
        chute_flange = '<rect x="290" y="171" width="8" height="68" rx="1.5" fill="#94a3b8" stroke="#0f172a" stroke-width="1.4"/>'
        # Pedestal legs supporting scroll housing onto skid base
        legs = (
            '    <polygon points="164,284 182,298 182,340 160,340" fill="#334155" stroke="#0f172a" stroke-width="1.4" stroke-linejoin="round"/>\n'
            '    <polygon points="242,298 260,284 264,340 242,340" fill="#334155" stroke="#0f172a" stroke-width="1.4" stroke-linejoin="round"/>'
        )
    else:
        # Mirrored scroll volute around (300, 240), discharging left at y in [176, 236] out to x = 218
        scroll_d = (
            "M 300,176 L 218,176 L 218,234 L 238,234 "
            "A 64,64 0 1 0 300,176 Z"
        )
        chute_flange = '<rect x="214" y="171" width="8" height="68" rx="1.5" fill="#94a3b8" stroke="#0f172a" stroke-width="1.4"/>'
        legs = (
            '    <polygon points="348,284 330,298 330,340 352,340" fill="#334155" stroke="#0f172a" stroke-width="1.4" stroke-linejoin="round"/>\n'
            '    <polygon points="270,298 252,284 248,340 270,340" fill="#334155" stroke="#0f172a" stroke-width="1.4" stroke-linejoin="round"/>'
        )

    mech.append(legs)
    mech.append(f'    <path d="{scroll_d}" fill="url(#bulkheadBlue)" stroke="#0f172a" stroke-width="1.8" stroke-linejoin="round"/>')
    mech.append(f"    {chute_flange}")

    # Exposed cutaway spinning backward-inclined squirrel-cage fan wheel inside scroll
    mech.extend(spinning_impeller_2d(cx_f, cy_f, r_wheel, 22.0, 12, "fan-spin", reverse=is_return))

    # Offset TEFC Drive Motor (end-elevation ribbed housing on adjustable tensioning slide rail)
    # Adjustable motor slide-base rail + tensioning bolt
    mech.append(
        f'    <rect x="{fmt(cx_m - 38)}" y="331" width="76" height="9" rx="1.5" fill="#475569" stroke="#0f172a" stroke-width="1.4"/>'
    )
    bolt_x = (cx_m + 38.0) if not is_return else (cx_m - 48.0)
    mech.append(f'    <rect x="{fmt(bolt_x)}" y="333.5" width="10" height="4" fill="#cbd5e1" stroke="#0f172a" stroke-width="1.0"/>')
    # Motor mounting feet
    mech.append(
        f'    <polygon points="{fmt(cx_m - 26)},318 {fmt(cx_m - 12)},318 {fmt(cx_m - 18)},331 {fmt(cx_m - 32)},331" '
        f'fill="#2c5175" stroke="#0f172a" stroke-width="1.4" stroke-linejoin="round"/>'
    )
    mech.append(
        f'    <polygon points="{fmt(cx_m + 12)},318 {fmt(cx_m + 26)},318 {fmt(cx_m + 32)},331 {fmt(cx_m + 18)},331" '
        f'fill="#2c5175" stroke="#0f172a" stroke-width="1.4" stroke-linejoin="round"/>'
    )
    # Top electrical conduit junction box on TEFC motor
    jbox_x = (cx_m + 16.0) if not is_return else (cx_m - 34.0)
    mech.append(
        f'    <rect x="{fmt(jbox_x)}" y="{fmt(cy_m - 36)}" width="18" height="16" rx="2.5" '
        f'fill="#475569" stroke="#0f172a" stroke-width="1.4"/>'
    )
    # Round ribbed TEFC motor frame (end view parallel to fan shaft)
    mech.append(f'    <circle cx="{fmt(cx_m)}" cy="{fmt(cy_m)}" r="31" fill="url(#motorBlueV)" stroke="#0f172a" stroke-width="1.8"/>')
    # Radial cooling fins around motor housing perimeter
    for k in range(16):
        ang = k * 2.0 * math.pi / 16.0
        fx0, fy0 = cx_m + 24.5 * math.cos(ang), cy_m + 24.5 * math.sin(ang)
        fx1, fy1 = cx_m + 31.0 * math.cos(ang), cy_m + 31.0 * math.sin(ang)
        mech.append(
            f'    <line x1="{fmt(fx0)}" y1="{fmt(fy0)}" x2="{fmt(fx1)}" y2="{fmt(fy1)}" '
            f'stroke="#0f172a" stroke-width="1.6" opacity="0.62"/>'
        )
    mech.append(f'    <circle cx="{fmt(cx_m)}" cy="{fmt(cy_m)}" r="23.5" fill="#3b6791" stroke="#0f172a" stroke-width="1.4"/>')
    mech.append(f'    <circle cx="{fmt(cx_m)}" cy="{fmt(cy_m)}" r="19.0" fill="#1e293b" stroke="#475569" stroke-width="1.0"/>')

    # Foreground V-Belt Drive (exact tangent belt loop + animated cogs + spinning driven & driving sheaves)
    belt_d = _belt_loop_path(cx_f, cy_f, r_f_sheave, cx_m, cy_m, r_m_sheave)
    mech.append('    <g id="v-belt-drive">')
    # Subtle drop shadow behind belt
    mech.append(f'      <path d="{belt_d}" fill="none" stroke="#020617" stroke-width="8.5" opacity="0.45" stroke-linejoin="round"/>')
    # Solid dark rubber V-belt body
    mech.append(f'      <path d="{belt_d}" fill="none" stroke="#1e293b" stroke-width="6.4" stroke-linejoin="round"/>')
    mech.append(f'      <path d="{belt_d}" fill="none" stroke="#334155" stroke-width="4.2" stroke-linejoin="round"/>')
    # Animated moving V-belt cogs / rib markings
    mech.append(f'      <path d="{belt_d}" class="belt-run" fill="none" stroke="#94a3b8" stroke-width="2.6" stroke-linecap="butt"/>')
    # Large driven fan sheave (concentric with fan wheel) & smaller faster driving motor sheave
    mech.extend(_pulley_sheave_2d(cx_f, cy_f, r_f_sheave, "fan-spin", n_spokes=4))
    mech.extend(_pulley_sheave_2d(cx_m, cy_m, r_m_sheave, "motor-spin", n_spokes=3))
    mech.append("    </g>")

    mech.append("  </g>")
    body_parts.append("\n".join(mech))
    body_parts.append(horiz_cutaway_shell())

    if is_return:
        return wrap_svg(
            "2D Elevation HVAC Cutaway — Belt-Driven Return Fan",
            "A 2D orthographic side-elevation cutaway galvanized HVAC duct containing a belt-driven reverse-flow centrifugal return fan with spinning squirrel-cage wheel, scroll housing, spoked sheaves, animated V-belt, offset TEFC drive motor on a slide base, and warm-amber return airflow.",
            style,
            "",
            "\n\n".join(body_parts),
        )
    return wrap_svg(
        "2D Elevation HVAC Cutaway — Belt-Driven Supply Fan",
        "A 2D orthographic side-elevation cutaway galvanized HVAC duct containing a belt-driven centrifugal supply fan with spinning squirrel-cage wheel, scroll housing, spoked sheaves, animated V-belt, offset TEFC drive motor on a slide base, and supply airflow.",
        style,
        "",
        "\n\n".join(body_parts),
    )


# ==============================================================================
# 2. Cold Coil & 3. Reheat / Preheat Coil (2D Side-Elevation, Animated)
# ==============================================================================
def build_coil_2d_svg(kind: str) -> str:
    is_cold = kind == "cold"
    in_col = "#94a3b8" if is_cold else "#38bdf8"
    out_col = "#38bdf8" if is_cold else "#f97316"
    glow_col = "#38bdf8" if is_cold else "#f97316"
    pipe_h = "url(#chilledPipeH)" if is_cold else "url(#copperPipeH)"
    pipe_v = "url(#chilledPipeV)" if is_cold else "url(#copperPipeV)"
    valve_col = "#0284c7" if is_cold else "#dc2626"
    tube_stroke = "#38bdf8" if is_cold else "#fb923c"

    style = """    .airflow-line {
      stroke-dasharray: 16 26;
      animation: airFlowMove2d var(--flow-dur, 1.1s) linear infinite;
    }
    .coil-thermal-pulse {
      animation: thermalPulse2d var(--fan-dur, 2.2s) ease-in-out infinite;
    }
    .condensate-drop {
      animation: dripFall2d var(--fan-dur, 1.8s) ease-in infinite;
    }
    .heat-wave {
      stroke-dasharray: 10 14;
      animation: waveRise2d var(--flow-dur, 1.3s) linear infinite;
    }
    @keyframes airFlowMove2d {
      from { stroke-dashoffset: 42; }
      to   { stroke-dashoffset: 0; }
    }
    @keyframes thermalPulse2d {
      0%, 100% { opacity: 0.18; }
      50%      { opacity: 0.56; }
    }
    @keyframes dripFall2d {
      0%   { transform: translateY(0px); opacity: 0; }
      18%  { opacity: 0.95; }
      85%  { opacity: 0.95; }
      100% { transform: translateY(16px); opacity: 0; }
    }
    @keyframes waveRise2d {
      from { stroke-dashoffset: 24; }
      to   { stroke-dashoffset: 0; }
    }"""

    parts = [horiz_cutaway_back((145.0, 367.0))]

    # Upstream & downstream airflow
    flow = ['  <g id="chamber-airflow" class="airflow-group" fill="none" stroke-linecap="round">']
    for sy, dl in [(194.0, "0s"), (256.0, "-0.35s"), (318.0, "-0.7s")]:
        flow.extend(arrow_2d((66.0, sy), (186.0, sy), in_col, dl, True, 3.0, 7.5, "    "))
        flow.extend(arrow_2d((326.0, sy), (446.0, sy), out_col, dl, True, 3.2, 8.0, "    "))
    flow.append("  </g>")
    parts.append("\n".join(flow))

    # Multi-row finned coil bank centered at x in [198, 314], y in [162, 342] (leaving room for drain pan on cold coil)
    cx0, cx1 = 198.0, 314.0
    cy0 = 160.0
    cy1 = 336.0 if is_cold else 352.0
    coil = ['  <g id="coil-bank">']
    # Outer coil casing frame
    coil.append(f'    <rect x="{fmt(cx0)}" y="{fmt(cy0)}" width="{fmt(cx1 - cx0)}" height="{fmt(cy1 - cy0)}" fill="#cbd5e1" stroke="#0f172a" stroke-width="2.0"/>')
    # Vertical aluminum fin pack lines
    for fx in range(int(cx0) + 6, int(cx1) - 4, 5):
        coil.append(f'    <line x1="{fx}" y1="{fmt(cy0 + 4)}" x2="{fx}" y2="{fmt(cy1 - 4)}" stroke="#64748b" stroke-width="1.0" opacity="0.65"/>')
    # Horizontal serpentined fluid tubes + side U-bend return loops
    n_rows = 6
    tube_ys = [cy0 + 18.0 + i * (cy1 - cy0 - 36.0) / (n_rows - 1) for i in range(n_rows)]
    for ty in tube_ys:
        coil.append(f'    <line x1="{fmt(cx0 + 4)}" y1="{fmt(ty)}" x2="{fmt(cx1 - 4)}" y2="{fmt(ty)}" stroke="{tube_stroke}" stroke-width="3.2" opacity="0.55"/>')
    # Exposed U-bend loops on both left and right faces of the coil casing
    for i in range(0, n_rows - 1, 2):
        y_a, y_b = tube_ys[i], tube_ys[i + 1]
        r_u = (y_b - y_a) * 0.5
        coil.append(
            f'    <path d="M {fmt(cx1)},{fmt(y_a)} A {fmt(r_u)},{fmt(r_u)} 0 0 1 {fmt(cx1)},{fmt(y_b)}" '
            f'fill="none" stroke="#0f172a" stroke-width="11.5" stroke-linecap="round"/>'
        )
        coil.append(
            f'    <path d="M {fmt(cx1)},{fmt(y_a)} A {fmt(r_u)},{fmt(r_u)} 0 0 1 {fmt(cx1)},{fmt(y_b)}" '
            f'fill="none" stroke="{pipe_v}" stroke-width="7.8" stroke-linecap="round"/>'
        )
    for i in range(1, n_rows - 1, 2):
        y_a, y_b = tube_ys[i], tube_ys[i + 1]
        r_u = (y_b - y_a) * 0.5
        coil.append(
            f'    <path d="M {fmt(cx0)},{fmt(y_a)} A {fmt(r_u)},{fmt(r_u)} 0 0 0 {fmt(cx0)},{fmt(y_b)}" '
            f'fill="none" stroke="#0f172a" stroke-width="11.5" stroke-linecap="round"/>'
        )
        coil.append(
            f'    <path d="M {fmt(cx0)},{fmt(y_a)} A {fmt(r_u)},{fmt(r_u)} 0 0 0 {fmt(cx0)},{fmt(y_b)}" '
            f'fill="none" stroke="{pipe_v}" stroke-width="7.8" stroke-linecap="round"/>'
        )
    # Pulsing thermal overlay on fin face
    coil.append(
        f'    <rect class="coil-thermal-pulse" x="{fmt(cx0 + 3)}" y="{fmt(cy0 + 3)}" width="{fmt(cx1 - cx0 - 6)}" height="{fmt(cy1 - cy0 - 6)}" fill="{glow_col}"/>'
    )
    # Top and bottom stainless casing rails
    coil.append(f'    <rect x="{fmt(cx0 - 3)}" y="{fmt(cy0 - 2)}" width="{fmt(cx1 - cx0 + 6)}" height="8" fill="#64748b" stroke="#0f172a" stroke-width="1.4"/>')
    coil.append(f'    <rect x="{fmt(cx0 - 3)}" y="{fmt(cy1 - 6)}" width="{fmt(cx1 - cx0 + 6)}" height="8" fill="#64748b" stroke="#0f172a" stroke-width="1.4"/>')

    if is_cold:
        # Stainless condensate drain pan beneath coil + falling condensation drips
        coil.append('    <polygon points="184,338 328,338 322,354 190,354" fill="#94a3b8" stroke="#0f172a" stroke-width="1.6" stroke-linejoin="round"/>')
        coil.append('    <rect x="192" y="346" width="128" height="6" fill="#0284c7" opacity="0.65"/>')
        for dx_d, dl in [(216, "0s"), (246, "-0.6s"), (276, "-1.2s"), (302, "-0.3s")]:
            coil.append(
                f'    <path class="condensate-drop" style="animation-delay:{dl}" '
                f'd="M {dx_d},326 Q {dx_d + 4},333 {dx_d},336 Q {dx_d - 4},333 {dx_d},326 Z" '
                f'fill="#38bdf8" stroke="#0369a1" stroke-width="0.9"/>'
            )
    else:
        # Rising thermal heat shimmer waves downstream of reheat coil
        for wx, dl in [(336, "0s"), (358, "-0.45s"), (380, "-0.9s")]:
            coil.append(
                f'    <path class="heat-wave" style="animation-delay:{dl}" '
                f'd="M {wx},338 Q {wx - 7},306 {wx},274 Q {wx + 7},242 {wx},210 Q {wx - 7},184 {wx},172" '
                f'fill="none" stroke="#fb923c" stroke-width="2.6" stroke-linecap="round" opacity="0.72"/>'
            )
    coil.append("  </g>")
    parts.append("\n".join(coil))

    # Foreground duct shell
    parts.append(horiz_cutaway_shell())

    # Top supply/return hydronic headers & isolation valve (y in [42, 144]) + bottom drain stub (cold coil)
    headers = ['  <g id="coil-headers">']
    for hx in (224.0, 288.0):
        headers.append(f'    <rect x="{fmt(hx - 7)}" y="66" width="14" height="78" fill="{pipe_h}" stroke="#0f172a" stroke-width="1.6"/>')
        headers.append(f'    <rect x="{fmt(hx - 11)}" y="136" width="22" height="8" rx="1.5" fill="#64748b" stroke="#0f172a" stroke-width="1.3"/>')
        headers.append(f'    <rect x="{fmt(hx - 11)}" y="60" width="22" height="10" rx="2" fill="{pipe_h}" stroke="#0f172a" stroke-width="1.4"/>')
    # Crossbar & isolation handwheel valve on supply header
    headers.append(f'    <rect x="210" y="96" width="28" height="12" rx="3" fill="#475569" stroke="#0f172a" stroke-width="1.4"/>')
    headers.append(f'    <line x1="224" y1="84" x2="224" y2="96" stroke="#cbd5e1" stroke-width="4.0"/>')
    headers.append(f'    <rect x="206" y="78" width="36" height="8" rx="4" fill="{valve_col}" stroke="#0f172a" stroke-width="1.4"/>')
    # Temperature / flow tags on top pipes
    headers.append(f'    <circle cx="224" cy="48" r="10" fill="{valve_col}" stroke="#0f172a" stroke-width="1.4"/>')
    headers.append('    <path d="M 224,42 L 224,54 M 220,50 L 224,54 L 228,50" fill="none" stroke="#f8fafc" stroke-width="2.0" stroke-linecap="round" stroke-linejoin="round"/>')
    headers.append(f'    <circle cx="288" cy="48" r="10" fill="{valve_col}" stroke="#0f172a" stroke-width="1.4" opacity="0.82"/>')
    headers.append('    <path d="M 288,54 L 288,42 M 284,46 L 288,42 L 292,46" fill="none" stroke="#f8fafc" stroke-width="2.0" stroke-linecap="round" stroke-linejoin="round"/>')
    if is_cold:
        # Bottom condensate drain trap stub below bottom duct wall (y in [368, 412])
        headers.append('    <rect x="248" y="368" width="16" height="28" fill="url(#steelH)" stroke="#0f172a" stroke-width="1.6"/>')
        headers.append('    <rect x="244" y="368" width="24" height="7" rx="1.5" fill="#64748b" stroke="#0f172a" stroke-width="1.3"/>')
        headers.append('    <path d="M 256,396 L 256,410 Q 256,422 270,422 Q 284,422 284,410 L 284,404 L 306,404" fill="none" stroke="#0f172a" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>')
        headers.append('    <path d="M 256,396 L 256,410 Q 256,422 270,422 Q 284,422 284,410 L 284,404 L 306,404" fill="none" stroke="#94a3b8" stroke-width="7.2" stroke-linecap="round" stroke-linejoin="round"/>')
    headers.append("  </g>")
    parts.append("\n".join(headers))

    if is_cold:
        return wrap_svg(
            "2D Elevation HVAC Cutaway — Cold Coil",
            "A 2D orthographic side-elevation cutaway galvanized HVAC duct containing a chilled-water finned cooling coil, blue headers and isolation valve, stainless condensate drain pan with falling drips, and cooling airflow.",
            style,
            "",
            "\n\n".join(parts),
        )
    return wrap_svg(
        "2D Elevation HVAC Cutaway — Reheat / Preheat Coil",
        "A 2D orthographic side-elevation cutaway galvanized HVAC duct containing a hot-water finned reheat/preheat coil, copper headers and red valve, rising heat shimmer waves, and warming airflow.",
        style,
        "",
        "\n\n".join(parts),
    )


# ==============================================================================
# 4. Horizontal Louvered Damper & 5. Vertical Louvered Damper (True 90deg 2D)
# ==============================================================================
def _damper_2d_style(
    th_open: float,
    th_closed: float,
    r_crank: float,
    cls_prefix: str,
    kf_prefix: str,
) -> str:
    """Pure 2D true-90deg CSS keyframes for airfoil blades, crank arms, and rigid linkage bar."""
    steps = [
        (0, 0.0), (12, 0.0),
        (17, 1 / 6), (22, 2 / 6), (27, 3 / 6), (32, 4 / 6), (37, 5 / 6), (42, 1.0),
        (58, 1.0),
        (63, 5 / 6), (68, 4 / 6), (73, 3 / 6), (78, 2 / 6), (83, 1 / 6), (88, 0.0),
        (100, 0.0),
    ]

    def tip(deg: float) -> tuple[float, float]:
        rad = math.radians(deg)
        return (r_crank * math.cos(rad), r_crank * math.sin(rad))

    x0, y0 = tip(th_open)
    blade_kf = "\n".join(
        f"      {p}% {{ transform: rotate({th_open + (th_closed - th_open) * f:.1f}deg); }}"
        for p, f in steps
    )
    link_kf = "\n".join(
        f"      {p}% {{ transform: translate({fmt(tx - x0)}px, {fmt(ty - y0)}px); }}"
        for p, f in steps
        for tx, ty in [tip(th_open + (th_closed - th_open) * f)]
    )
    cp, kp = cls_prefix, kf_prefix
    return f"""    .airflow-line {{
      stroke-dasharray: 16 26;
      animation: airFlowMove2d var(--flow-dur, 1.1s) linear infinite;
    }}
    .airflow-modulated {{
      animation: {kp}FlowPulse var(--fan-dur, 3.6s) linear infinite;
    }}
    .{cp}blade-rot {{
      transform-box: view-box;
      transform-origin: 0px 0px;
      animation: {kp}BladeRot var(--fan-dur, 3.6s) linear infinite;
    }}
    .{cp}linkage-bar {{
      animation: {kp}LinkSlide var(--fan-dur, 3.6s) linear infinite;
    }}
    .actuator-arm {{
      transform-box: view-box;
      transform-origin: 0px 0px;
      animation: {kp}ActSwing var(--fan-dur, 3.6s) ease-in-out infinite;
    }}
    .led-open {{
      animation: {kp}LedOpen var(--fan-dur, 3.6s) linear infinite;
    }}
    .led-closed {{
      animation: {kp}LedClosed var(--fan-dur, 3.6s) linear infinite;
    }}
    @keyframes airFlowMove2d {{
      from {{ stroke-dashoffset: 42; }}
      to   {{ stroke-dashoffset: 0; }}
    }}
    @keyframes {kp}FlowPulse {{
      0%, 12%, 88%, 100% {{ opacity: 1; }}
      40%, 60%           {{ opacity: 0.04; }}
    }}
    @keyframes {kp}BladeRot {{
{blade_kf}
    }}
    @keyframes {kp}LinkSlide {{
{link_kf}
    }}
    @keyframes {kp}ActSwing {{
      0%, 12%, 88%, 100% {{ transform: rotate(-45deg); }}
      42%, 58%           {{ transform: rotate(45deg); }}
    }}
    @keyframes {kp}LedOpen {{
      0%, 25%, 75%, 100% {{ opacity: 1; }}
      33%, 67%           {{ opacity: 0.15; }}
    }}
    @keyframes {kp}LedClosed {{
      0%, 25%, 75%, 100% {{ opacity: 0.15; }}
      33%, 67%           {{ opacity: 1; }}
    }}"""


def _actuator_dial_2d(cx: float, cy: float, w: float = 76.0, h: float = 54.0) -> list[str]:
    """Orange rotary damper actuator housing with green/red OPEN-CLOSED dial, LEDs, and 90deg pointer."""
    x0, y0 = cx - w * 0.5, cy - h * 0.5
    return [
        f'    <rect x="{fmt(x0)}" y="{fmt(y0)}" width="{fmt(w)}" height="{fmt(h)}" rx="6" fill="url(#actuatorOrange)" stroke="#0f172a" stroke-width="2.0"/>',
        f'    <rect x="{fmt(x0 + 8)}" y="{fmt(y0 + 7)}" width="{fmt(w - 16)}" height="{fmt(h - 14)}" rx="4" fill="#0f172a" stroke="#334155" stroke-width="1.2"/>',
        f'    <g transform="translate({fmt(cx)},{fmt(cy + 2)})">',
        '      <circle cx="0" cy="0" r="15" fill="#1e293b" stroke="#64748b" stroke-width="1.3"/>',
        '      <path d="M -11,-7 A 13,13 0 0 1 0,-13" fill="none" stroke="#22c55e" stroke-width="3.2" stroke-linecap="round"/>',
        '      <path d="M 0,-13 A 13,13 0 0 1 11,-7" fill="none" stroke="#ef4444" stroke-width="3.2" stroke-linecap="round"/>',
        '      <circle class="led-open" cx="-20" cy="10" r="3.4" fill="#22c55e" stroke="#0f172a" stroke-width="0.9"/>',
        '      <circle class="led-closed" cx="20" cy="10" r="3.4" fill="#ef4444" stroke="#0f172a" stroke-width="0.9"/>',
        '      <g class="actuator-arm">',
        '        <line x1="0" y1="4" x2="0" y2="-13.5" stroke="#f8fafc" stroke-width="3.4" stroke-linecap="round"/>',
        '        <circle cx="0" cy="-11.5" r="2.0" fill="#fb923c"/>',
        '        <circle cx="0" cy="0" r="4.0" fill="#cbd5e1" stroke="#0f172a" stroke-width="1.1"/>',
        "      </g>",
        "    </g>",
    ]


def build_louvered_damper_2d_svg() -> str:
    # Horizontal duct: OPEN = 0deg (flat horizontal), CLOSED = -90deg (vertical sealed wall)
    th_open, th_closed = 0.0, -90.0
    r_crank = 14.0
    style = _damper_2d_style(th_open, th_closed, r_crank, "h2d-", "h2d")
    blade_half = 23.5  # 47px chord x 4 blades = 188px sealing the 184px aperture wall-to-wall!
    extra_defs = f"""    <g id="airfoilBlade2d">
      <path d="M {fmt(-blade_half)},0 Q -10,-7.6 0,-7.6 Q 10,-7.6 {fmt(blade_half)},0 Q 10,7.6 0,7.6 Q -10,7.6 {fmt(-blade_half)},0 Z" fill="url(#steelV)" stroke="#0f172a" stroke-width="1.9" stroke-linejoin="round"/>
      <line x1="{fmt(-blade_half + 4)}" y1="0" x2="{fmt(blade_half - 4)}" y2="0" stroke="#f8fafc" stroke-width="1.6" opacity="0.82"/>
      <circle cx="{fmt(-blade_half + 1.5)}" cy="0" r="2.4" fill="#0f172a"/>
      <circle cx="{fmt(blade_half - 1.5)}" cy="0" r="2.4" fill="#0f172a"/>
      <circle cx="0" cy="0" r="4.2" fill="#cbd5e1" stroke="#0f172a" stroke-width="1.3"/>
      <circle cx="0" cy="0" r="1.6" fill="#0f172a"/>
    </g>"""

    parts = [horiz_cutaway_back((150.0, 362.0))]

    # Upstream continuous airflow (left) + downstream modulated airflow (right)
    flow_in = ['  <g id="upstream-airflow" class="airflow-group" fill="none" stroke-linecap="round">']
    for sy, dl in [(187.0, "0s"), (233.0, "-0.3s"), (279.0, "-0.6s"), (325.0, "-0.9s")]:
        flow_in.extend(arrow_2d((66.0, sy), (206.0, sy), "#38bdf8", dl, True, 2.8, 7.0, "    "))
    flow_in.append("  </g>")
    parts.append("\n".join(flow_in))

    flow_out = ['  <g id="downstream-airflow" class="airflow-group airflow-modulated" fill="none" stroke-linecap="round">']
    for sy, dl in [(187.0, "-0.1s"), (233.0, "-0.4s"), (279.0, "-0.7s"), (325.0, "-1.0s")]:
        flow_out.extend(arrow_2d((298.0, sy), (446.0, sy), "#38bdf8", dl, True, 3.0, 7.6, "    "))
    flow_out.append("  </g>")
    parts.append("\n".join(flow_out))

    # Damper steel channel frame + 4 true-90deg rotating airfoil blades + synced orange crank linkage
    dcx = 256.0
    blade_ys = [187.0, 233.0, 279.0, 325.0]
    damper = ['  <g id="louvered-damper">']
    # Top/bottom damper channel rails inside chamber
    damper.append('    <rect x="224" y="156" width="64" height="8" fill="#64748b" stroke="#0f172a" stroke-width="1.6"/>')
    damper.append('    <rect x="224" y="348" width="64" height="8" fill="#64748b" stroke="#0f172a" stroke-width="1.6"/>')
    # Subtle rear jamb guide bar
    damper.append('    <rect x="251" y="164" width="10" height="184" fill="#1e293b" stroke="#334155" stroke-width="1.0" opacity="0.6"/>')
    for idx, by in enumerate(blade_ys):
        damper.append(f'    <g id="damper-blade-{idx + 1}" transform="translate({fmt(dcx)},{fmt(by)})">')
        damper.append('      <g class="h2d-blade-rot"><use href="#airfoilBlade2d"/></g>')
        # Crank arm attached to blade axle
        damper.append('      <g class="h2d-blade-rot">')
        damper.append(f'        <line x1="0" y1="0" x2="{fmt(r_crank)}" y2="0" stroke="#0f172a" stroke-width="4.4" stroke-linecap="round"/>')
        damper.append(f'        <line x1="0" y1="0" x2="{fmt(r_crank)}" y2="0" stroke="#f8fafc" stroke-width="2.0" stroke-linecap="round"/>')
        damper.append(f'        <circle cx="{fmt(r_crank)}" cy="0" r="2.6" fill="#fb923c" stroke="#0f172a" stroke-width="0.9"/>')
        damper.append("      </g>")
        damper.append("    </g>")
    # Synchronized vertical orange linkage bar connecting all 4 crank tips
    lx0 = dcx + r_crank * math.cos(math.radians(th_open))
    ly_top = blade_ys[0] + r_crank * math.sin(math.radians(th_open))
    ly_bot = blade_ys[-1] + r_crank * math.sin(math.radians(th_open))
    damper.append('    <g class="h2d-linkage-bar">')
    damper.append(f'      <line x1="{fmt(lx0)}" y1="{fmt(ly_top)}" x2="{fmt(lx0)}" y2="{fmt(ly_bot)}" stroke="#0f172a" stroke-width="5.2" stroke-linecap="round"/>')
    damper.append(f'      <line x1="{fmt(lx0)}" y1="{fmt(ly_top)}" x2="{fmt(lx0)}" y2="{fmt(ly_bot)}" stroke="#fb923c" stroke-width="2.6" stroke-linecap="round"/>')
    for by in blade_ys:
        damper.append(f'      <circle cx="{fmt(lx0)}" cy="{fmt(by + r_crank * math.sin(math.radians(th_open)))}" r="2.2" fill="#fef08a" stroke="#0f172a" stroke-width="0.8"/>')
    damper.append("    </g>")
    damper.append("  </g>")
    parts.append("\n".join(damper))

    parts.append(horiz_cutaway_shell())

    # Top-mounted orange rotary damper actuator + drive shaft collar
    act = ['  <g id="damper-actuator">']
    act.append('    <rect x="248" y="128" width="16" height="16" fill="url(#steelH)" stroke="#0f172a" stroke-width="1.5"/>')
    act.extend(_actuator_dial_2d(256.0, 100.0))
    act.append("  </g>")
    parts.append("\n".join(act))

    return wrap_svg(
        "2D Elevation HVAC Cutaway — Louvered Damper",
        "A 2D orthographic side-elevation cutaway galvanized HVAC duct with a 4-blade parallel airfoil louvered damper rotating a full 90 degrees between horizontal open and vertical closed positions, synced orange crank linkage, top rotary actuator with OPEN/CLOSED LEDs, and modulated airflow.",
        style,
        extra_defs,
        "\n\n".join(parts),
    )


def build_vertical_louvered_damper_2d_svg() -> str:
    # Vertical duct with downward airflow (top -> bottom): OPEN = -90deg (vertical), CLOSED = 0deg (horizontal sealed deck)
    th_open, th_closed = -90.0, 0.0
    r_crank = 14.0
    style = _damper_2d_style(th_open, th_closed, r_crank, "v2d-", "v2d")
    blade_half = 23.5
    extra_defs = f"""    <g id="vAirfoilBlade2d">
      <path d="M {fmt(-blade_half)},0 Q -10,-7.6 0,-7.6 Q 10,-7.6 {fmt(blade_half)},0 Q 10,7.6 0,7.6 Q -10,7.6 {fmt(-blade_half)},0 Z" fill="url(#steelV)" stroke="#0f172a" stroke-width="1.9" stroke-linejoin="round"/>
      <line x1="{fmt(-blade_half + 4)}" y1="0" x2="{fmt(blade_half - 4)}" y2="0" stroke="#f8fafc" stroke-width="1.6" opacity="0.82"/>
      <circle cx="{fmt(-blade_half + 1.5)}" cy="0" r="2.4" fill="#0f172a"/>
      <circle cx="{fmt(blade_half - 1.5)}" cy="0" r="2.4" fill="#0f172a"/>
      <circle cx="0" cy="0" r="4.2" fill="#cbd5e1" stroke="#0f172a" stroke-width="1.3"/>
      <circle cx="0" cy="0" r="1.6" fill="#0f172a"/>
    </g>"""

    parts = [vert_cutaway_back((150.0, 362.0))]

    # Continuous upstream downward airflow (top -> damper) + modulated downstream airflow (damper -> bottom)
    flow_in = ['  <g id="upstream-airflow" class="airflow-group" fill="none" stroke-linecap="round">']
    for sx, dl in [(187.0, "0s"), (233.0, "-0.3s"), (279.0, "-0.6s"), (325.0, "-0.9s")]:
        flow_in.extend(arrow_2d((sx, 66.0), (sx, 206.0), "#38bdf8", dl, True, 2.8, 7.0, "    "))
    flow_in.append("  </g>")
    parts.append("\n".join(flow_in))

    flow_out = ['  <g id="downstream-airflow" class="airflow-group airflow-modulated" fill="none" stroke-linecap="round">']
    for sx, dl in [(187.0, "-0.1s"), (233.0, "-0.4s"), (279.0, "-0.7s"), (325.0, "-1.0s")]:
        flow_out.extend(arrow_2d((sx, 298.0), (sx, 446.0), "#38bdf8", dl, True, 3.0, 7.6, "    "))
    flow_out.append("  </g>")
    parts.append("\n".join(flow_out))

    # Horizontal damper frame & 4 blades arrayed across x in [187, 233, 279, 325] at y = 256
    dcy = 256.0
    blade_xs = [187.0, 233.0, 279.0, 325.0]
    damper = ['  <g id="vertical-louvered-damper">']
    damper.append('    <rect x="156" y="224" width="8" height="64" fill="#64748b" stroke="#0f172a" stroke-width="1.6"/>')
    damper.append('    <rect x="348" y="224" width="8" height="64" fill="#64748b" stroke="#0f172a" stroke-width="1.6"/>')
    damper.append('    <rect x="164" y="251" width="184" height="10" fill="#1e293b" stroke="#334155" stroke-width="1.0" opacity="0.6"/>')
    for idx, bx in enumerate(blade_xs):
        damper.append(f'    <g id="damper-blade-{idx + 1}" transform="translate({fmt(bx)},{fmt(dcy)})">')
        damper.append('      <g class="v2d-blade-rot"><use href="#vAirfoilBlade2d"/></g>')
        damper.append('      <g class="v2d-blade-rot">')
        damper.append(f'        <line x1="0" y1="0" x2="{fmt(r_crank)}" y2="0" stroke="#0f172a" stroke-width="4.4" stroke-linecap="round"/>')
        damper.append(f'        <line x1="0" y1="0" x2="{fmt(r_crank)}" y2="0" stroke="#f8fafc" stroke-width="2.0" stroke-linecap="round"/>')
        damper.append(f'        <circle cx="{fmt(r_crank)}" cy="0" r="2.6" fill="#fb923c" stroke="#0f172a" stroke-width="0.9"/>')
        damper.append("      </g>")
        damper.append("    </g>")
    dx_t0 = r_crank * math.cos(math.radians(th_open))
    dy_t0 = r_crank * math.sin(math.radians(th_open))
    damper.append('    <g class="v2d-linkage-bar">')
    damper.append(f'      <line x1="{fmt(blade_xs[0] + dx_t0)}" y1="{fmt(dcy + dy_t0)}" x2="{fmt(blade_xs[-1] + dx_t0)}" y2="{fmt(dcy + dy_t0)}" stroke="#0f172a" stroke-width="5.2" stroke-linecap="round"/>')
    damper.append(f'      <line x1="{fmt(blade_xs[0] + dx_t0)}" y1="{fmt(dcy + dy_t0)}" x2="{fmt(blade_xs[-1] + dx_t0)}" y2="{fmt(dcy + dy_t0)}" stroke="#fb923c" stroke-width="2.6" stroke-linecap="round"/>')
    for bx in blade_xs:
        damper.append(f'      <circle cx="{fmt(bx + dx_t0)}" cy="{fmt(dcy + dy_t0)}" r="2.2" fill="#fef08a" stroke="#0f172a" stroke-width="0.8"/>')
    damper.append("    </g>")
    damper.append("  </g>")
    parts.append("\n".join(damper))

    parts.append(vert_cutaway_shell())

    # Side-mounted rotary actuator on right exterior wall (x in [368, 464])
    act = ['  <g id="damper-actuator">']
    act.append('    <rect x="368" y="248" width="16" height="16" fill="url(#steelV)" stroke="#0f172a" stroke-width="1.5"/>')
    act.extend(_actuator_dial_2d(422.0, 256.0, 76.0, 56.0))
    act.append("  </g>")
    parts.append("\n".join(act))

    return wrap_svg(
        "2D Elevation HVAC Cutaway — Vertical Louvered Damper",
        "A 2D orthographic side-elevation cutaway vertical galvanized HVAC duct with a 4-blade parallel airfoil louvered damper rotating a full 90 degrees between vertical open and horizontal closed positions, synced orange linkage bar, side rotary actuator, and downward modulated airflow.",
        style,
        extra_defs,
        "\n\n".join(parts),
    )


# ==============================================================================
# 6. Filter Bank (2D Side-Elevation Deep-Pleated MERV Rack + ΔP Gauge)
# ==============================================================================
def build_filter_bank_2d_svg() -> str:
    parts = [horiz_cutaway_back((145.0, 367.0))]

    flow = ['  <g id="chamber-airflow" class="airflow-group" fill="none" stroke-linecap="round">']
    for sy in (194.0, 256.0, 318.0):
        flow.extend(arrow_2d((70.0, sy), (186.0, sy), "#94a3b8", animated=False, sw=2.8, head=7.2, indent="    "))
        flow.extend(arrow_2d((326.0, sy), (442.0, sy), "#38bdf8", animated=False, sw=3.0, head=7.6, indent="    "))
    flow.append("  </g>")
    parts.append("\n".join(flow))

    # 2-tier deep-pleated V-bank / zigzag MERV filter cartridges in aluminum channel rack
    fx0, fx1 = 204.0, 308.0
    filt = ['  <g id="filter-bank">']
    # Outer aluminum filter rack frame & center divider mullion
    filt.append(f'    <rect x="{fmt(fx0)}" y="156" width="{fmt(fx1 - fx0)}" height="200" fill="#1e293b" stroke="#0f172a" stroke-width="2.0"/>')
    # Deep V-pleat filter media (top cartridge y in [164, 250], bottom cartridge y in [262, 348])
    for cy0, cy1 in [(164.0, 250.0), (262.0, 348.0)]:
        filt.append(f'    <rect x="{fmt(fx0 + 6)}" y="{fmt(cy0)}" width="{fmt(fx1 - fx0 - 12)}" height="{fmt(cy1 - cy0)}" fill="#e2e8f0" stroke="#0f172a" stroke-width="1.5"/>')
        n_pleats = 7
        step = (cy1 - cy0) / n_pleats
        pts = []
        for i in range(n_pleats):
            ya = cy0 + i * step
            ym = ya + step * 0.5
            yb = ya + step
            pts.append(f"{fmt(fx0 + 10)},{fmt(ya)} {fmt(fx1 - 10)},{fmt(ym)} {fmt(fx0 + 10)},{fmt(yb)}")
            # Shaded upper/lower pleat facets for realistic 3D fold depth
            filt.append(f'    <polygon points="{fmt(fx0 + 8)},{fmt(ya)} {fmt(fx1 - 8)},{fmt(ym)} {fmt(fx0 + 8)},{fmt(ym)}" fill="#ffffff" opacity="0.55"/>')
            filt.append(f'    <polygon points="{fmt(fx0 + 8)},{fmt(ym)} {fmt(fx1 - 8)},{fmt(ym)} {fmt(fx0 + 8)},{fmt(yb)}" fill="#64748b" opacity="0.28"/>')
        filt.append(f'    <polyline points="{" ".join(pts)}" fill="none" stroke="#334155" stroke-width="1.6" stroke-linejoin="round"/>')
        # Metallic cartridge end caps & pull handle tab
        filt.append(f'    <rect x="{fmt(fx0 + 2)}" y="{fmt(cy0 - 2)}" width="{fmt(fx1 - fx0 - 4)}" height="6" fill="#94a3b8" stroke="#0f172a" stroke-width="1.2"/>')
        filt.append(f'    <rect x="{fmt(fx0 + 2)}" y="{fmt(cy1 - 4)}" width="{fmt(fx1 - fx0 - 4)}" height="6" fill="#94a3b8" stroke="#0f172a" stroke-width="1.2"/>')
    # Center mullion bar & dark perimeter gaskets
    filt.append(f'    <rect x="{fmt(fx0)}" y="251" width="{fmt(fx1 - fx0)}" height="10" fill="#64748b" stroke="#0f172a" stroke-width="1.5"/>')
    filt.append(f'    <rect x="{fmt(fx0 - 5)}" y="156" width="6" height="200" fill="#475569" stroke="#0f172a" stroke-width="1.5"/>')
    filt.append(f'    <rect x="{fmt(fx1 - 1)}" y="156" width="6" height="200" fill="#475569" stroke="#0f172a" stroke-width="1.5"/>')
    # Static pressure sensing taps upstream & downstream of filter rack
    filt.append('    <line x1="184" y1="156" x2="184" y2="174" stroke="#ef4444" stroke-width="3.2" stroke-linecap="round"/>')
    filt.append('    <line x1="328" y1="156" x2="328" y2="174" stroke="#38bdf8" stroke-width="3.2" stroke-linecap="round"/>')
    filt.append("  </g>")
    parts.append("\n".join(filt))

    parts.append(horiz_cutaway_shell())

    # Top-mounted Magnehelic differential pressure gauge + high/low sensing tubes
    gauge = ['  <g id="dp-gauge">']
    gauge.append('    <path d="M 184,144 L 184,102 L 222,102" fill="none" stroke="#0f172a" stroke-width="5.2" stroke-linejoin="round"/>')
    gauge.append('    <path d="M 184,144 L 184,102 L 222,102" fill="none" stroke="#ef4444" stroke-width="2.6" stroke-linejoin="round"/>')
    gauge.append('    <path d="M 328,144 L 328,102 L 290,102" fill="none" stroke="#0f172a" stroke-width="5.2" stroke-linejoin="round"/>')
    gauge.append('    <path d="M 328,144 L 328,102 L 290,102" fill="none" stroke="#38bdf8" stroke-width="2.6" stroke-linejoin="round"/>')
    gauge.append('    <rect x="248" y="126" width="16" height="18" fill="#64748b" stroke="#0f172a" stroke-width="1.5"/>')
    gauge.append('    <circle cx="256" cy="96" r="34" fill="#475569" stroke="#0f172a" stroke-width="2.2"/>')
    gauge.append('    <circle cx="256" cy="96" r="27" fill="#f8fafc" stroke="#1e293b" stroke-width="1.4"/>')
    gauge.append('    <path d="M 237,108 A 22,22 0 0 1 256,74" fill="none" stroke="#22c55e" stroke-width="3.4" stroke-linecap="round"/>')
    gauge.append('    <path d="M 256,74 A 22,22 0 0 1 275,108" fill="none" stroke="#f59e0b" stroke-width="3.4" stroke-linecap="round"/>')
    gauge.append('    <line x1="256" y1="96" x2="245" y2="79" stroke="#dc2626" stroke-width="2.6" stroke-linecap="round"/>')
    gauge.append('    <circle cx="256" cy="96" r="4.0" fill="#1e293b"/>')
    gauge.append('    <text x="256" y="114" text-anchor="middle" font-family="ui-monospace,monospace" font-size="9.5" font-weight="700" fill="#0f172a">ΔP</text>')
    gauge.append("  </g>")
    parts.append("\n".join(gauge))

    return wrap_svg(
        "2D Elevation HVAC Cutaway — Filter Bank",
        "A 2D orthographic side-elevation cutaway galvanized HVAC duct containing a 2-tier deep-pleated MERV air filter rack with top differential pressure gauge and high/low pressure taps.",
        "",
        "",
        "\n\n".join(parts),
    )


# ==============================================================================
# 7, 8, 9. 2D Duct Splitters & Tees (Exact 0.00 px Flange Parity)
# ==============================================================================
def _manual_quadrant_2d(cx: float, cy: float, angle_deg: float = -35.0) -> list[str]:
    rad = math.radians(angle_deg)
    hx, hy = cx + 26.0 * math.cos(rad), cy + 26.0 * math.sin(rad)
    return [
        f'    <circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="15" fill="#64748b" stroke="#1e293b" stroke-width="1.6"/>',
        f'    <path d="M {fmt(cx - 10)},{fmt(cy)} A 10,10 0 0 1 {fmt(cx + 10)},{fmt(cy)}" fill="none" stroke="#e2e8f0" stroke-width="1.6" stroke-dasharray="3 2"/>',
        f'    <line x1="{fmt(cx)}" y1="{fmt(cy)}" x2="{fmt(hx)}" y2="{fmt(hy)}" stroke="#1e293b" stroke-width="6.0" stroke-linecap="round"/>',
        f'    <line x1="{fmt(cx)}" y1="{fmt(cy)}" x2="{fmt(hx)}" y2="{fmt(hy)}" stroke="#ef4444" stroke-width="3.2" stroke-linecap="round"/>',
        f'    <circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="4.5" fill="#cbd5e1" stroke="#1e293b" stroke-width="1.3"/>',
    ]


def build_splitter_down_2d_svg() -> str:
    """2D Straight +X duct with 45-deg beveled wye drop branch down to bottom flange (y = 512), +Z upward arrow."""
    body = ['  <g id="wye-splitter-down">']
    # Left & right horizontal duct collars
    body.append(solid_panel_h(FL_W, 92.0))
    body.append(solid_panel_h(382.0, CANVAS - FL_W))
    # Bottom vertical branch collar
    body.append(solid_panel_v(422.0, CANVAS - FL_W))
    # Main 45-deg wye junction body (beveled on left incoming +X side down to vertical drop)
    wye_poly = f"92,{fmt(D0)} 382,{fmt(D0)} 382,{fmt(D1)} {fmt(D1)},{fmt(D1)} {fmt(D1)},422 {fmt(D0)},422 {fmt(D0)},408 104,{fmt(D1)} 92,{fmt(D1)}"
    body.append(f'    <polygon points="{wye_poly}" fill="url(#ductBodyV)" stroke="#1e293b" stroke-width="1.8" stroke-linejoin="round"/>')
    # Subtle bevel seam & dashed internal splitter vane
    body.append(f'    <line x1="{fmt(D0)}" y1="408" x2="{fmt(D1)}" y2="408" stroke="#475569" stroke-width="1.2" opacity="0.65"/>')
    body.append(f'    <line x1="138" y1="{fmt(D1 - 14)}" x2="348" y2="{fmt(D0 + 62)}" stroke="#334155" stroke-width="1.8" stroke-dasharray="6 4" opacity="0.68"/>')
    body.extend(_manual_quadrant_2d(246.0, 276.0, -32.0))
    # Intermediate seam lines + flush companion end flanges
    body.append(flange_v(0.0))
    body.append(flange_v(84.0, 10.0, D0 - 8.0, D1 + 8.0))
    body.append(flange_v(378.0, 10.0, D0 - 8.0, D1 + 8.0))
    body.append(flange_v(CANVAS - FL_W))
    body.append(flange_h(CANVAS - FL_W))
    body.append("  </g>")

    arrows = ['  <g id="airflow-indicators" class="airflow-group" fill="none" stroke-linecap="round">']
    arrows.extend(arrow_2d((22.0, MID), (76.0, MID), "#38bdf8", animated=False, sw=3.2, head=8.5, indent="    "))
    arrows.extend(arrow_2d((414.0, MID), (476.0, MID), "#38bdf8", animated=False, sw=3.2, head=8.5, indent="    "))
    arrows.extend(arrow_2d((MID, 486.0), (MID, 426.0), "#38bdf8", animated=False, sw=3.2, head=8.5, indent="    "))
    arrows.append("  </g>")

    return wrap_svg(
        "2D Elevation HVAC Duct Splitter (Right + Down)",
        "A 2D orthographic side-elevation galvanized rectangular HVAC Y duct splitter continuing straight along +X with a 45-degree wye vertical drop branch to the bottom flange and manual balancing quadrant.",
        "",
        "",
        "\n\n".join(["\n".join(body), "\n".join(arrows)]),
    )


def build_return_splitter_2d_svg() -> str:
    """2D Return Duct Splitter: straight -X (right -> left) with 45-deg wye vertical rise up to top flange (y = 0), +Z upward arrow."""
    body = ['  <g id="return-duct-splitter">']
    body.append(solid_panel_h(FL_W, 130.0))
    body.append(solid_panel_h(420.0, CANVAS - FL_W))
    body.append(solid_panel_v(FL_W, 90.0))
    # Main 45-deg wye junction body beveled on incoming right (+X) side rising upward to top branch
    wye_poly = f"130,{fmt(D0)} {fmt(D0)},{fmt(D0)} {fmt(D0)},90 {fmt(D1)},90 {fmt(D1)},104 408,{fmt(D0)} 420,{fmt(D0)} 420,{fmt(D1)} 130,{fmt(D1)}"
    body.append(f'    <polygon points="{wye_poly}" fill="url(#ductBodyV)" stroke="#1e293b" stroke-width="1.8" stroke-linejoin="round"/>')
    body.append(f'    <line x1="{fmt(D0)}" y1="104" x2="{fmt(D1)}" y2="104" stroke="#475569" stroke-width="1.2" opacity="0.65"/>')
    body.append(f'    <line x1="374" y1="{fmt(D0 + 14)}" x2="164" y2="{fmt(D1 - 62)}" stroke="#334155" stroke-width="1.8" stroke-dasharray="6 4" opacity="0.68"/>')
    body.extend(_manual_quadrant_2d(266.0, 236.0, -148.0))
    body.append(flange_v(0.0))
    body.append(flange_v(124.0, 10.0, D0 - 8.0, D1 + 8.0))
    body.append(flange_v(416.0, 10.0, D0 - 8.0, D1 + 8.0))
    body.append(flange_v(CANVAS - FL_W))
    body.append(flange_h(0.0))
    body.append("  </g>")

    arrows = ['  <g id="airflow-indicators" class="airflow-group" fill="none" stroke-linecap="round">']
    arrows.extend(arrow_2d((488.0, MID), (434.0, MID), "#38bdf8", animated=False, sw=3.2, head=8.5, indent="    "))
    arrows.extend(arrow_2d((98.0, MID), (34.0, MID), "#38bdf8", animated=False, sw=3.2, head=8.5, indent="    "))
    arrows.extend(arrow_2d((MID, 86.0), (MID, 26.0), "#38bdf8", animated=False, sw=3.2, head=8.5, indent="    "))
    arrows.append("  </g>")

    return wrap_svg(
        "2D Elevation HVAC Return Duct Splitter",
        "A 2D orthographic side-elevation galvanized rectangular HVAC return duct splitter flowing straight left (-X) with a 45-degree wye vertical rise (+Z) to the top flange and manual balancing quadrant.",
        "",
        "",
        "\n\n".join(["\n".join(body), "\n".join(arrows)]),
    )


def build_duct_tee_4way_2d_svg() -> str:
    """2D Dual / 4-Way Duct Splitter connecting horizontal (left/right) and vertical (up/down) branches."""
    body = ['  <g id="duct-tee-4way">']
    body.append(solid_panel_h(FL_W, D0))
    body.append(solid_panel_h(D1, CANVAS - FL_W))
    body.append(solid_panel_v(FL_W, D0))
    body.append(solid_panel_v(D1, CANVAS - FL_W))
    # Central cross junction plenum box
    body.append(f'    <rect x="{fmt(D0)}" y="{fmt(D0)}" width="{fmt(D1 - D0)}" height="{fmt(D1 - D0)}" fill="url(#ductBodyV)" stroke="#1e293b" stroke-width="1.8"/>')
    body.append(f'    <line x1="{fmt(D0 + 4)}" y1="{fmt(D0 + 4)}" x2="{fmt(D1 - 4)}" y2="{fmt(D1 - 4)}" stroke="#475569" stroke-width="1.0" opacity="0.45"/>')
    body.append(f'    <line x1="{fmt(D1 - 4)}" y1="{fmt(D0 + 4)}" x2="{fmt(D0 + 4)}" y2="{fmt(D1 - 4)}" stroke="#f8fafc" stroke-width="1.0" opacity="0.55"/>')
    body.extend(_manual_quadrant_2d(MID, MID, -40.0))
    # Flush companion end flanges on all 4 sides
    body.append(flange_v(0.0))
    body.append(flange_v(CANVAS - FL_W))
    body.append(flange_h(0.0))
    body.append(flange_h(CANVAS - FL_W))
    body.append("  </g>")

    arrows = ['  <g id="airflow-indicators" class="airflow-group" fill="none" stroke-linecap="round">']
    arrows.extend(arrow_2d((24.0, MID), (96.0, MID), "#38bdf8", animated=False, sw=3.0, head=8.0, indent="    "))
    arrows.extend(arrow_2d((414.0, MID), (484.0, MID), "#38bdf8", animated=False, sw=3.0, head=8.0, indent="    "))
    arrows.extend(arrow_2d((MID, 98.0), (MID, 28.0), "#38bdf8", animated=False, sw=3.0, head=8.0, indent="    "))
    arrows.extend(arrow_2d((MID, 414.0), (MID, 484.0), "#38bdf8", animated=False, sw=3.0, head=8.0, indent="    "))
    arrows.append("  </g>")

    return wrap_svg(
        "2D Elevation HVAC Dual / 4-Way Duct Splitter",
        "A 2D orthographic side-elevation galvanized rectangular HVAC 4-way duct splitter connecting horizontal left/right and vertical up/down duct runs with bolted flanges and a center balancing quadrant.",
        "",
        "",
        "\n\n".join(["\n".join(body), "\n".join(arrows)]),
    )


def build_wye_splitter_xy_2d_svg() -> str:
    """2D Symmetric Bullhead Wye Splitter: +X inlet (left) splitting into +Y (up) and -Y (down) branches."""
    body = ['  <g id="wye-splitter-xy">']
    # Left horizontal inlet collar (+X)
    body.append(solid_panel_h(FL_W, 92.0))
    # Top vertical outlet collar (+Y) and bottom vertical outlet collar (-Y)
    body.append(solid_panel_v(FL_W, 90.0))
    body.append(solid_panel_v(422.0, CANVAS - FL_W))

    # Symmetric 45-deg beveled bullhead wye junction body
    wye_poly = (
        f"92,{fmt(D0)} {fmt(D0)},90 {fmt(D1)},90 {fmt(D1)},422 "
        f"{fmt(D0)},422 92,{fmt(D1)}"
    )
    body.append(
        f'    <polygon points="{wye_poly}" fill="url(#ductBodyV)" stroke="#1e293b" stroke-width="1.8" stroke-linejoin="round"/>'
    )
    # Subtle galvanized panel shading & symmetric wye crease lines meeting at center split
    body.append(
        f'    <polygon points="94,{fmt(D0 + 1)} {fmt(D0 + 1)},92 {fmt(D1 - 2)},92 {fmt(D1 - 2)},{fmt(MID)} 94,{fmt(MID)}" '
        f'fill="#ffffff" opacity="0.10"/>'
    )
    body.append(
        f'    <polygon points="94,{fmt(MID)} {fmt(D1 - 2)},{fmt(MID)} {fmt(D1 - 2)},420 {fmt(D0 + 1)},420 94,{fmt(D1 - 1)}" '
        f'fill="#0f172a" opacity="0.06"/>'
    )
    # Center horizontal wye seam + top/bottom transition seams
    body.append(f'    <line x1="94" y1="{fmt(MID)}" x2="{fmt(D1 - 2)}" y2="{fmt(MID)}" stroke="#475569" stroke-width="1.4" opacity="0.65"/>')
    body.append(f'    <line x1="94" y1="{fmt(MID + 1.4)}" x2="{fmt(D1 - 2)}" y2="{fmt(MID + 1.4)}" stroke="#f8fafc" stroke-width="1.0" opacity="0.55"/>')
    body.append(f'    <line x1="{fmt(D0)}" y1="90" x2="{fmt(D1)}" y2="90" stroke="#475569" stroke-width="1.2" opacity="0.65"/>')
    body.append(f'    <line x1="{fmt(D0)}" y1="422" x2="{fmt(D1)}" y2="422" stroke="#475569" stroke-width="1.2" opacity="0.65"/>')

    # Symmetric curved dashed internal turning/splitter vanes guiding +X -> +Y (up) and +X -> -Y (down)
    body.append(
        f'    <path d="M 118,{fmt(MID - 18)} Q 256,{fmt(MID - 18)} {fmt(MID)},116" '
        f'fill="none" stroke="#334155" stroke-width="1.9" stroke-dasharray="6 4" opacity="0.70"/>'
    )
    body.append(
        f'    <path d="M 118,{fmt(MID + 18)} Q 256,{fmt(MID + 18)} {fmt(MID)},396" '
        f'fill="none" stroke="#334155" stroke-width="1.9" stroke-dasharray="6 4" opacity="0.70"/>'
    )
    # Right-side internal splitter wedge nose seam at (368, 256)
    body.append(
        f'    <path d="M {fmt(D1 - 4)},120 Q 332,{fmt(MID)} {fmt(D1 - 4)},392" '
        f'fill="none" stroke="#334155" stroke-width="1.4" stroke-dasharray="5 4" opacity="0.48"/>'
    )

    # Center manual balancing splitter quadrant
    body.extend(_manual_quadrant_2d(244.0, MID, -32.0))

    # Intermediate bolted collar on left inlet + flush companion end flanges on left, top, and bottom
    body.append(flange_v(0.0))
    body.append(flange_v(84.0, 10.0, D0 - 8.0, D1 + 8.0))
    body.append(flange_h(0.0))
    body.append(flange_h(CANVAS - FL_W))
    body.append("  </g>")

    arrows = ['  <g id="airflow-indicators" class="airflow-group" fill="none" stroke-linecap="round">']
    # Incoming +X arrow on left inlet
    arrows.extend(arrow_2d((22.0, MID), (76.0, MID), "#38bdf8", animated=False, sw=3.2, head=8.5, indent="    "))
    # Outgoing +Y (upward) arrow on top branch
    arrows.extend(arrow_2d((MID, 84.0), (MID, 24.0), "#38bdf8", animated=False, sw=3.2, head=8.5, indent="    "))
    # Outgoing -Y (downward) arrow on bottom branch
    arrows.extend(arrow_2d((MID, 428.0), (MID, 488.0), "#38bdf8", animated=False, sw=3.2, head=8.5, indent="    "))
    arrows.append("  </g>")

    return wrap_svg(
        "2D Elevation HVAC Wye Duct Splitter (+X to +Y / -Y)",
        "A 2D orthographic side-elevation galvanized rectangular HVAC symmetric wye duct splitter taking +X airflow from the left flange and splitting into two branches: upward (+Y) to the top flange and downward (-Y) to the bottom flange, with bolted companion flanges and a center balancing quadrant.",
        "",
        "",
        "\n\n".join(["\n".join(body), "\n".join(arrows)]),
    )


# ==============================================================================
# 10 & 11. 90-Degree 2D Duct Elbows (Left -> Down & Bottom -> Right)
# ==============================================================================
def build_duct_elbow_2d_svg(direction: str) -> str:
    """Smooth 3-gore radiused 90-degree galvanized 2D duct elbow with exact 0.00 px edge flange parity.

    direction == 'down':      Left flange (x = 0) -> Bottom flange (y = 512)      [+X to -Y]
    direction == 'up':        Bottom flange (y = 512) -> Right flange (x = 512)   [+Y to +X]
    direction == 'top-right': Top flange (y = 0) -> Right flange (x = 512)        [-Y to +X]
    """
    r_in = 84.0
    r_out = r_in + (D1 - D0)  # 308.0
    if direction == "down":
        # Center of curvature at (60, 452):
        # At x = 60: y_top = 144 (D0), y_bot = 368 (D1); at y = 452: x_left = 144 (D0), x_right = 368 (D1)
        cx, cy = 60.0, 452.0
        a_start, a_end = -90.0, 0.0
    elif direction == "up":
        # Center of curvature at (452, 452):
        # At y = 452: x_left = 144 (D0), x_right = 368 (D1); at x = 452: y_top = 144 (D0), y_bot = 368 (D1)
        cx, cy = 452.0, 452.0
        a_start, a_end = 180.0, 270.0
    else:
        # direction == "top-right" (-Y to +X, L-shaped elbow):
        # Center of curvature at (452, 60):
        # At x = 452 (90 deg): y_top = 144 (D0), y_bot = 368 (D1); at y = 60 (180 deg): x_left = 144 (D0), x_right = 368 (D1)
        cx, cy = 452.0, 60.0
        a_start, a_end = 90.0, 180.0

    def pt(r: float, deg: float) -> tuple[float, float]:
        rad = math.radians(deg)
        return (cx + r * math.cos(rad), cy + r * math.sin(rad))

    p_o0, p_o1 = pt(r_out, a_start), pt(r_out, a_end)
    p_i1, p_i0 = pt(r_in, a_end), pt(r_in, a_start)
    elbow_d = (
        f"M {fmt(p_o0[0])},{fmt(p_o0[1])} "
        f"A {fmt(r_out)},{fmt(r_out)} 0 0 1 {fmt(p_o1[0])},{fmt(p_o1[1])} "
        f"L {fmt(p_i1[0])},{fmt(p_i1[1])} "
        f"A {fmt(r_in)},{fmt(r_in)} 0 0 0 {fmt(p_i0[0])},{fmt(p_i0[1])} Z"
    )
    mid_arc_d = (
        f"M {fmt(pt(r_out - 24, a_start)[0])},{fmt(pt(r_out - 24, a_start)[1])} "
        f"A {fmt(r_out - 24)},{fmt(r_out - 24)} 0 0 1 {fmt(pt(r_out - 24, a_end)[0])},{fmt(pt(r_out - 24, a_end)[1])}"
    )

    body = ['  <g id="duct-elbow-2d">']
    if direction == "down":
        body.append(solid_panel_h(FL_W, 60.0))
        body.append(solid_panel_v(452.0, CANVAS - FL_W))
    elif direction == "up":
        body.append(solid_panel_v(452.0, CANVAS - FL_W))
        body.append(solid_panel_h(452.0, CANVAS - FL_W))
    else:
        body.append(solid_panel_v(FL_W, 60.0))
        body.append(solid_panel_h(452.0, CANVAS - FL_W))

    body.append(f'    <path d="{elbow_d}" fill="url(#ductBodyV)" stroke="#1e293b" stroke-width="1.8" stroke-linejoin="round"/>')
    # Subtle outer sheen arc
    body.append(f'    <path d="{mid_arc_d}" fill="none" stroke="#ffffff" stroke-width="10" opacity="0.16"/>')
    # 3-gore radial sheet-metal seams at 30deg and 60deg
    for frac in (1.0 / 3.0, 2.0 / 3.0):
        ang = a_start + (a_end - a_start) * frac
        q0, q1 = pt(r_in + 2.0, ang), pt(r_out - 2.0, ang)
        q0h, q1h = pt(r_in + 2.0, ang + 0.9), pt(r_out - 2.0, ang + 0.9)
        body.append(f'    <line x1="{fmt(q0[0])}" y1="{fmt(q0[1])}" x2="{fmt(q1[0])}" y2="{fmt(q1[1])}" stroke="#475569" stroke-width="1.5" opacity="0.72"/>')
        body.append(f'    <line x1="{fmt(q0h[0])}" y1="{fmt(q0h[1])}" x2="{fmt(q1h[0])}" y2="{fmt(q1h[1])}" stroke="#f8fafc" stroke-width="1.1" opacity="0.68"/>')
    # Subtle dashed internal turning-vane arc indicator
    r_mid = (r_in + r_out) * 0.5
    v0, v1 = pt(r_mid, a_start + 12.0), pt(r_mid, a_end - 12.0)
    body.append(
        f'    <path d="M {fmt(v0[0])},{fmt(v0[1])} A {fmt(r_mid)},{fmt(r_mid)} 0 0 1 {fmt(v1[0])},{fmt(v1[1])}" '
        f'fill="none" stroke="#334155" stroke-width="1.6" stroke-dasharray="6 5" opacity="0.50"/>'
    )

    # Junction seams & flush companion flanges
    if direction == "down":
        body.append(flange_v(55.0, 10.0, D0 - 6.0, D1 + 6.0))
        body.append(flange_h(447.0, 10.0, D0 - 6.0, D1 + 6.0))
        body.append(flange_v(0.0))
        body.append(flange_h(CANVAS - FL_W))
    elif direction == "up":
        body.append(flange_h(447.0, 10.0, D0 - 6.0, D1 + 6.0))
        body.append(flange_v(447.0, 10.0, D0 - 6.0, D1 + 6.0))
        body.append(flange_h(CANVAS - FL_W))
        body.append(flange_v(CANVAS - FL_W))
    else:
        body.append(flange_h(55.0, 10.0, D0 - 6.0, D1 + 6.0))
        body.append(flange_v(447.0, 10.0, D0 - 6.0, D1 + 6.0))
        body.append(flange_h(0.0))
        body.append(flange_v(CANVAS - FL_W))
    body.append("  </g>")

    arrows = ['  <g id="airflow-indicators" class="airflow-group" fill="none" stroke-linecap="round">']
    if direction == "down":
        arrows.extend(arrow_2d((22.0, MID), (94.0, MID), "#38bdf8", animated=False, sw=3.2, head=8.5, indent="    "))
        arrows.extend(arrow_2d((MID, 412.0), (MID, 486.0), "#38bdf8", animated=False, sw=3.2, head=8.5, indent="    "))
    elif direction == "up":
        arrows.extend(arrow_2d((MID, 488.0), (MID, 416.0), "#38bdf8", animated=False, sw=3.2, head=8.5, indent="    "))
        arrows.extend(arrow_2d((414.0, MID), (488.0, MID), "#38bdf8", animated=False, sw=3.2, head=8.5, indent="    "))
    else:
        arrows.extend(arrow_2d((MID, 24.0), (MID, 96.0), "#38bdf8", animated=False, sw=3.2, head=8.5, indent="    "))
        arrows.extend(arrow_2d((414.0, MID), (488.0, MID), "#38bdf8", animated=False, sw=3.2, head=8.5, indent="    "))
    arrows.append("  </g>")

    if direction == "down":
        return wrap_svg(
            "2D Elevation HVAC 90-Degree Duct Elbow (Left to Down)",
            "A 2D orthographic side-elevation galvanized rectangular HVAC 90-degree radiused duct elbow turning from the left flange down to the bottom flange with 3-gore seams and bolted companion flanges.",
            "",
            "",
            "\n\n".join(["\n".join(body), "\n".join(arrows)]),
        )
    if direction == "up":
        return wrap_svg(
            "2D Elevation HVAC 90-Degree Duct Elbow (Bottom to Right)",
            "A 2D orthographic side-elevation galvanized rectangular HVAC 90-degree radiused duct elbow turning from the bottom flange to the right flange with 3-gore seams and bolted companion flanges.",
            "",
            "",
            "\n\n".join(["\n".join(body), "\n".join(arrows)]),
        )
    return wrap_svg(
        "2D Elevation HVAC 90-Degree Duct Elbow (-Y to +X)",
        "A 2D orthographic side-elevation galvanized rectangular HVAC 90-degree radiused duct elbow turning downward (-Y) airflow from the top flange to rightward (+X) airflow out the right flange with 3-gore seams and bolted companion flanges.",
        "",
        "",
        "\n\n".join(["\n".join(body), "\n".join(arrows)]),
    )


# ==============================================================================
# 12 & 13. Blank Straight Ducts (Horizontal & Vertical)
# ==============================================================================
def build_blank_duct_2d_svg(vertical: bool = False) -> str:
    if not vertical:
        duct = [
            '  <g id="horizontal-blank-duct">',
            solid_panel_h(FL_W, 134.0),
            solid_panel_h(144.0, 256.0),
            solid_panel_h(256.0, 368.0),
            solid_panel_h(378.0, CANVAS - FL_W),
            flange_v(134.0, 10.0, D0 - 8.0, D1 + 8.0),
            flange_v(368.0, 10.0, D0 - 8.0, D1 + 8.0),
            flange_v(0.0),
            flange_v(CANVAS - FL_W),
            "  </g>",
        ]
        return wrap_svg(
            "2D Elevation HVAC Blank Duct (Horizontal)",
            "A 2D orthographic side-elevation enclosed horizontal galvanized rectangular HVAC duct run with bolted companion end flanges and cross-break sheet-metal creases.",
            "",
            "",
            "\n".join(duct),
        )
    duct = [
        '  <g id="vertical-blank-duct">',
        solid_panel_v(FL_W, 134.0),
        solid_panel_v(144.0, 256.0),
        solid_panel_v(256.0, 368.0),
        solid_panel_v(378.0, CANVAS - FL_W),
        flange_h(134.0, 10.0, D0 - 8.0, D1 + 8.0),
        flange_h(368.0, 10.0, D0 - 8.0, D1 + 8.0),
        flange_h(0.0),
        flange_h(CANVAS - FL_W),
        "  </g>",
    ]
    return wrap_svg(
        "2D Elevation HVAC Blank Duct (Vertical)",
        "A 2D orthographic side-elevation enclosed vertical galvanized rectangular HVAC duct riser with bolted companion end flanges and cross-break sheet-metal creases.",
        "",
        "",
        "\n".join(duct),
    )


# ==============================================================================
# 14. Fan Wall (2D Side-Elevation Stacked Direct-Drive EC Fan Array, Animated)
# ==============================================================================
def build_fan_wall_2d_svg() -> str:
    style = """    .airflow-line {
      stroke-dasharray: 16 26;
      animation: airFlowMove2d var(--flow-dur, 1.1s) linear infinite;
    }
    .fan-spin {
      transform-box: view-box;
      transform-origin: 0px 0px;
      animation: fw2dSpin var(--fan-dur, 1.2s) linear infinite;
    }
    @keyframes airFlowMove2d {
      from { stroke-dashoffset: 42; }
      to   { stroke-dashoffset: 0; }
    }
    @keyframes fw2dSpin {
      from { transform: rotate(0deg); }
      to   { transform: rotate(360deg); }
    }"""

    parts = [horiz_cutaway_back((140.0, 372.0))]

    flow = ['  <g id="chamber-airflow" class="airflow-group" fill="none" stroke-linecap="round">']
    for sy, dl in [(206.0, "0s"), (306.0, "-0.45s")]:
        flow.extend(arrow_2d((66.0, sy), (176.0, sy), "#38bdf8", dl, True, 2.8, 7.2, "    "))
        flow.extend(arrow_2d((320.0, sy), (446.0, sy), "#38bdf8", dl, True, 3.2, 8.0, "    "))
    flow.append("  </g>")
    parts.append("\n".join(flow))

    fw = ['  <g id="fan-wall-array">']
    # Blue modular fan-wall bulkhead frame + horizontal divider rail
    fw.append(f'    <rect x="184" y="{fmt(I0)}" width="128" height="{fmt(I1 - I0)}" fill="url(#bulkheadBlue)" stroke="#0f172a" stroke-width="2.0"/>')
    fw.append('    <rect x="184" y="251" width="128" height="10" fill="#1e3c59" stroke="#0f172a" stroke-width="1.5"/>')
    # 2 stacked EC fan cells (upper cy=206, lower cy=306)
    for idx, cy in enumerate((206.0, 306.0)):
        fw.append(f'    <g id="fan-cell-{idx + 1}">')
        fw.append(f'      <rect x="192" y="{fmt(cy - 41)}" width="112" height="82" rx="4" fill="#152033" stroke="#0f172a" stroke-width="1.5"/>')
        fw.extend(spinning_impeller_2d(248.0, cy, 33.0, 12.0, 9, "fan-spin", reverse=False))
        # Protective rear discharge grille bars on right face of cell
        fw.append(f'      <rect x="304" y="{fmt(cy - 34)}" width="8" height="68" fill="#475569" stroke="#0f172a" stroke-width="1.2"/>')
        fw.append("    </g>")
    fw.append("  </g>")
    parts.append("\n".join(fw))

    parts.append(horiz_cutaway_shell())

    # Top-mounted VFD control enclosure with status LEDs & digital frequency readout
    vfd = ['  <g id="vfd-control-box">']
    vfd.append('    <rect x="248" y="128" width="16" height="16" fill="#475569" stroke="#0f172a" stroke-width="1.5"/>')
    vfd.append('    <rect x="210" y="64" width="92" height="66" rx="5" fill="url(#motorBlueV)" stroke="#0f172a" stroke-width="2.0"/>')
    vfd.append('    <rect x="220" y="74" width="72" height="26" rx="3" fill="#0f172a" stroke="#334155" stroke-width="1.2"/>')
    vfd.append('    <text x="256" y="92" text-anchor="middle" font-family="ui-monospace,monospace" font-size="14" font-weight="700" fill="#38bdf8">60.0 Hz</text>')
    vfd.append('    <circle cx="228" cy="114" r="4.0" fill="#22c55e" stroke="#0f172a" stroke-width="1.0"/>')
    vfd.append('    <circle cx="244" cy="114" r="4.0" fill="#38bdf8" stroke="#0f172a" stroke-width="1.0"/>')
    vfd.append('    <rect x="262" y="109" width="28" height="10" rx="2" fill="#cbd5e1" stroke="#0f172a" stroke-width="1.0"/>')
    vfd.append("  </g>")
    parts.append("\n".join(vfd))

    return wrap_svg(
        "2D Elevation HVAC Cutaway — Fan Wall",
        "A 2D orthographic side-elevation cutaway galvanized HVAC duct containing a modular direct-drive EC plenum fan wall array with spinning impellers, top VFD drive box, and parallel airflow.",
        style,
        "",
        "\n\n".join(parts),
    )


# ==============================================================================
# 15. Air Velocity Sensor (2D Side-Elevation Dual Airfoil Struts + FPM LCD)
# ==============================================================================
def build_air_velocity_sensor_2d_svg() -> str:
    parts = [horiz_cutaway_back((150.0, 362.0))]

    flow = ['  <g id="chamber-airflow" class="airflow-group" fill="none" stroke-linecap="round">']
    for sy in (194.0, 256.0, 318.0):
        flow.extend(arrow_2d((68.0, sy), (192.0, sy), "#38bdf8", animated=False, sw=2.8, head=7.2, indent="    "))
        flow.extend(arrow_2d((322.0, sy), (444.0, sy), "#38bdf8", animated=False, sw=2.8, head=7.2, indent="    "))
    flow.append("  </g>")
    parts.append("\n".join(flow))

    # Dual vertical aerodynamic airfoil struts + glowing thermal-dispersion sensor nodes
    sen = ['  <g id="air-velocity-station">']
    for sx in (224.0, 288.0):
        sen.append(f'    <rect x="{fmt(sx - 9)}" y="156" width="18" height="200" rx="4" fill="url(#steelH)" stroke="#0f172a" stroke-width="1.8"/>')
        sen.append(f'    <line x1="{fmt(sx - 3)}" y1="160" x2="{fmt(sx - 3)}" y2="352" stroke="#ffffff" stroke-width="1.5" opacity="0.65"/>')
        for ny in (194.0, 256.0, 318.0):
            sen.append(f'    <rect x="{fmt(sx - 13)}" y="{fmt(ny - 6)}" width="12" height="12" rx="2" fill="#1e293b" stroke="#0f172a" stroke-width="1.2"/>')
            sen.append(f'    <circle cx="{fmt(sx - 7)}" cy="{fmt(ny)}" r="3.4" fill="#38bdf8" stroke="#0f172a" stroke-width="0.9"/>')
        # Bottom floor mounting foot
        sen.append(f'    <rect x="{fmt(sx - 14)}" y="348" width="28" height="8" rx="1.5" fill="#475569" stroke="#0f172a" stroke-width="1.3"/>')
    # Cross tie bar linking struts
    sen.append('    <rect x="233" y="252" width="46" height="8" fill="#64748b" stroke="#0f172a" stroke-width="1.3"/>')
    sen.append("  </g>")
    parts.append("\n".join(sen))

    parts.append(horiz_cutaway_shell())

    # Top NEMA transmitter displaying 1250 FPM
    tx = ['  <g id="fpm-transmitter">']
    tx.append('    <path d="M 224,144 L 224,118 L 242,118 M 288,144 L 288,118 L 270,118" fill="none" stroke="#0f172a" stroke-width="6.0" stroke-linejoin="round"/>')
    tx.append('    <path d="M 224,144 L 224,118 L 242,118 M 288,144 L 288,118 L 270,118" fill="none" stroke="#94a3b8" stroke-width="3.2" stroke-linejoin="round"/>')
    tx.append('    <rect x="196" y="54" width="120" height="72" rx="6" fill="url(#ductBodyV)" stroke="#0f172a" stroke-width="2.0"/>')
    tx.append('    <rect x="206" y="64" width="100" height="36" rx="3" fill="#0f172a" stroke="#334155" stroke-width="1.3"/>')
    tx.append('    <text x="256" y="88" text-anchor="middle" font-family="ui-monospace,monospace" font-size="16" font-weight="700" fill="#38bdf8">1250 FPM</text>')
    tx.append('    <circle cx="216" cy="113" r="3.8" fill="#22c55e" stroke="#0f172a" stroke-width="0.9"/>')
    tx.append('    <text x="262" y="116" text-anchor="middle" font-family="system-ui,sans-serif" font-size="9.5" font-weight="700" fill="#1e293b">AIR VELOCITY</text>')
    tx.append("  </g>")
    parts.append("\n".join(tx))

    return wrap_svg(
        "2D Elevation HVAC Cutaway — Air Velocity Sensor",
        "A 2D orthographic side-elevation cutaway galvanized HVAC duct containing a dual-strut aerodynamic airflow measuring station with thermal-dispersion sensing nodes and a top digital 1250 FPM transmitter.",
        "",
        "",
        "\n\n".join(parts),
    )


# ==============================================================================
# 16 & 17. High / Low Static Pressure Probes (Straight Unjointed Sensor + Gauge)
# ==============================================================================
def build_static_probe_2d_svg(kind: str) -> str:
    is_high = kind == "high"
    accent = "#ef4444" if is_high else "#0284c7"
    tag = "HI" if is_high else "LO"
    needle_x, needle_y = (274.0, 74.0) if is_high else (238.0, 76.0)

    parts = [horiz_cutaway_back((160.0, 352.0))]

    flow = ['  <g id="chamber-airflow" class="airflow-group" fill="none" stroke-linecap="round">']
    for sy in (198.0, 256.0, 314.0):
        flow.extend(arrow_2d((70.0, sy), (214.0, sy), "#38bdf8", animated=False, sw=2.8, head=7.2, indent="    "))
        flow.extend(arrow_2d((298.0, sy), (442.0, sy), "#38bdf8", animated=False, sw=2.8, head=7.2, indent="    "))
    flow.append("  </g>")
    parts.append("\n".join(flow))

    # Straight unjointed vertical stainless probe descending from duct roof (matching temp probe style)
    probe = ['  <g id="static-pressure-probe">']
    probe.append('    <rect x="242" y="156" width="28" height="10" rx="2" fill="#475569" stroke="#0f172a" stroke-width="1.4"/>')
    probe.append('    <rect x="250" y="166" width="12" height="148" rx="6" fill="url(#steelH)" stroke="#0f172a" stroke-width="1.8"/>')
    probe.append(f'    <rect x="249" y="176" width="14" height="10" rx="1.5" fill="{accent}" stroke="#0f172a" stroke-width="1.1"/>')
    # Static sensing pickup holes along the lower probe shaft
    for py in (274.0, 286.0, 298.0):
        probe.append(f'    <circle cx="256" cy="{fmt(py)}" r="2.2" fill="#0f172a"/>')
    probe.append("  </g>")
    parts.append("\n".join(probe))

    parts.append(horiz_cutaway_shell())

    # Top pneumatic tubing + color-coded HI/LO static pressure gauge
    top = ['  <g id="static-gauge">']
    top.append('    <rect x="246" y="132" width="20" height="12" rx="2" fill="#64748b" stroke="#0f172a" stroke-width="1.4"/>')
    top.append('    <path d="M 256,132 L 256,118" fill="none" stroke="#0f172a" stroke-width="7.0"/>')
    top.append(f'    <path d="M 256,132 L 256,118" fill="none" stroke="{accent}" stroke-width="4.0"/>')
    top.append(f'    <circle cx="256" cy="84" r="36" fill="{accent}" stroke="#0f172a" stroke-width="2.2"/>')
    top.append('    <circle cx="256" cy="84" r="28" fill="#f8fafc" stroke="#1e293b" stroke-width="1.5"/>')
    top.append(f'    <path d="M 234,94 A 23,23 0 0 1 278,94" fill="none" stroke="{accent}" stroke-width="3.2" opacity="0.45"/>')
    top.append(f'    <line x1="256" y1="84" x2="{fmt(needle_x)}" y2="{fmt(needle_y)}" stroke="{accent}" stroke-width="3.0" stroke-linecap="round"/>')
    top.append('    <circle cx="256" cy="84" r="4.5" fill="#1e293b"/>')
    top.append(f'    <text x="256" y="105" text-anchor="middle" font-family="ui-monospace,monospace" font-size="11.5" font-weight="800" fill="{accent}">{tag}</text>')
    top.append("  </g>")
    parts.append("\n".join(top))

    label = "High" if is_high else "Low"
    return wrap_svg(
        f"2D Elevation HVAC Cutaway — {label} Static Pressure Probe",
        f"A 2D orthographic side-elevation cutaway galvanized HVAC duct with a straight vertical stainless {label.lower()} static pressure probe connected to a top {tag} static pressure gauge.",
        "",
        "",
        "\n\n".join(parts),
    )


# ==============================================================================
# 18. Freezestat Probe (2D Side-Elevation Serpentine Copper Capillary Grid)
# ==============================================================================
def build_freezestat_probe_2d_svg() -> str:
    parts = [horiz_cutaway_back((150.0, 362.0))]

    flow = ['  <g id="chamber-airflow" class="airflow-group" fill="none" stroke-linecap="round">']
    for sy in (194.0, 256.0, 318.0):
        flow.extend(arrow_2d((68.0, sy), (186.0, sy), "#38bdf8", animated=False, sw=2.8, head=7.2, indent="    "))
        flow.extend(arrow_2d((326.0, sy), (444.0, sy), "#38bdf8", animated=False, sw=2.8, head=7.2, indent="    "))
    flow.append("  </g>")
    parts.append("\n".join(flow))

    # Braced vertical support struts + serpentine copper capillary element spanning full chamber height
    fz = ['  <g id="freezestat-grid">']
    for sx in (210.0, 302.0):
        fz.append(f'    <rect x="{fmt(sx - 4)}" y="156" width="8" height="200" fill="#64748b" stroke="#0f172a" stroke-width="1.4"/>')
    # Serpentine copper capillary path zigzagging across [210, 302]
    ys = [174.0, 206.0, 238.0, 270.0, 302.0, 334.0]
    segs = [f"M 256,156 L 256,{fmt(ys[0])} L 304,{fmt(ys[0])}"]
    for i in range(len(ys) - 1):
        ya, yb = ys[i], ys[i + 1]
        r_c = (yb - ya) * 0.5
        if i % 2 == 0:
            segs.append(f"A {fmt(r_c)},{fmt(r_c)} 0 0 1 304,{fmt(yb)} L 208,{fmt(yb)}")
        else:
            segs.append(f"A {fmt(r_c)},{fmt(r_c)} 0 0 0 208,{fmt(yb)} L 304,{fmt(yb)}")
    cap_d = " ".join(segs)
    fz.append(f'    <path d="{cap_d}" fill="none" stroke="#0f172a" stroke-width="7.8" stroke-linecap="round" stroke-linejoin="round"/>')
    fz.append(f'    <path d="{cap_d}" fill="none" stroke="url(#copperPipeV)" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/>')
    # Mounting clips holding capillary onto struts
    for y in ys:
        fz.append(f'    <rect x="206" y="{fmt(y - 3)}" width="8" height="6" rx="1" fill="#e2e8f0" stroke="#0f172a" stroke-width="0.9"/>')
        fz.append(f'    <rect x="298" y="{fmt(y - 3)}" width="8" height="6" rx="1" fill="#e2e8f0" stroke="#0f172a" stroke-width="0.9"/>')
    fz.append("  </g>")
    parts.append("\n".join(fz))

    parts.append(horiz_cutaway_shell())

    # Top-mounted yellow/amber NEMA freezestat control box with red manual-reset button
    box = ['  <g id="freezestat-controller">']
    box.append('    <rect x="249" y="126" width="14" height="18" fill="url(#copperPipeH)" stroke="#0f172a" stroke-width="1.5"/>')
    box.append('    <rect x="212" y="56" width="88" height="72" rx="6" fill="#eab308" stroke="#0f172a" stroke-width="2.0"/>')
    box.append('    <rect x="220" y="64" width="72" height="56" rx="3" fill="#fef08a" stroke="#854d0e" stroke-width="1.2"/>')
    box.append('    <rect x="226" y="70" width="60" height="20" rx="2" fill="#0f172a"/>')
    box.append('    <text x="256" y="84" text-anchor="middle" font-family="ui-monospace,monospace" font-size="11" font-weight="700" fill="#38bdf8">35°F</text>')
    # Red manual-reset pushbutton
    box.append('    <circle cx="242" cy="105" r="7.5" fill="#dc2626" stroke="#0f172a" stroke-width="1.4"/>')
    box.append('    <text x="271" y="108" text-anchor="middle" font-family="system-ui,sans-serif" font-size="8.5" font-weight="800" fill="#713f12">RESET</text>')
    box.append("  </g>")
    parts.append("\n".join(box))

    return wrap_svg(
        "2D Elevation HVAC Cutaway — Freezestat Probe",
        "A 2D orthographic side-elevation cutaway galvanized HVAC duct containing a serpentine copper capillary low-limit freezestat grid wired to a top yellow manual-reset control enclosure.",
        "",
        "",
        "\n\n".join(parts),
    )


# ==============================================================================
# 19. Temp / Humidity Probe (2D Side-Elevation Stainless Sintered Probe + T/RH LCD)
# ==============================================================================
def build_temp_humidity_probe_2d_svg() -> str:
    parts = [horiz_cutaway_back((160.0, 352.0))]

    flow = ['  <g id="chamber-airflow" class="airflow-group" fill="none" stroke-linecap="round">']
    for sy in (198.0, 256.0, 314.0):
        flow.extend(arrow_2d((70.0, sy), (214.0, sy), "#38bdf8", animated=False, sw=2.8, head=7.2, indent="    "))
        flow.extend(arrow_2d((298.0, sy), (442.0, sy), "#38bdf8", animated=False, sw=2.8, head=7.2, indent="    "))
    flow.append("  </g>")
    parts.append("\n".join(flow))

    # Straight stainless-steel duct probe with slotted sintered tip
    probe = ['  <g id="temp-humidity-probe">']
    probe.append('    <rect x="240" y="156" width="32" height="10" rx="2" fill="#475569" stroke="#0f172a" stroke-width="1.4"/>')
    probe.append('    <rect x="250" y="166" width="12" height="122" fill="url(#steelH)" stroke="#0f172a" stroke-width="1.8"/>')
    # Slotted sintered stainless tip
    probe.append('    <rect x="248" y="286" width="16" height="34" rx="7" fill="#94a3b8" stroke="#0f172a" stroke-width="1.8"/>')
    for sy in (294.0, 300.0, 306.0, 312.0):
        probe.append(f'    <line x1="251" y1="{fmt(sy)}" x2="261" y2="{fmt(sy)}" stroke="#0f172a" stroke-width="1.8" stroke-linecap="round"/>')
    probe.append("  </g>")
    parts.append("\n".join(probe))

    parts.append(horiz_cutaway_shell())

    # Top NEMA 4X digital T/RH transmitter
    tx = ['  <g id="trh-transmitter">']
    tx.append('    <rect x="246" y="128" width="20" height="16" fill="#64748b" stroke="#0f172a" stroke-width="1.5"/>')
    tx.append('    <rect x="198" y="54" width="116" height="76" rx="6" fill="url(#ductBodyV)" stroke="#0f172a" stroke-width="2.0"/>')
    tx.append('    <rect x="208" y="64" width="96" height="44" rx="3" fill="#0f172a" stroke="#334155" stroke-width="1.3"/>')
    tx.append('    <text x="256" y="83" text-anchor="middle" font-family="ui-monospace,monospace" font-size="14" font-weight="700" fill="#fb923c">55.0°F</text>')
    tx.append('    <text x="256" y="101" text-anchor="middle" font-family="ui-monospace,monospace" font-size="13" font-weight="700" fill="#38bdf8">48% RH</text>')
    tx.append('    <circle cx="218" cy="119" r="3.4" fill="#22c55e" stroke="#0f172a" stroke-width="0.8"/>')
    tx.append('    <text x="262" y="122" text-anchor="middle" font-family="system-ui,sans-serif" font-size="9" font-weight="700" fill="#1e293b">TEMP / RH</text>')
    tx.append("  </g>")
    parts.append("\n".join(tx))

    return wrap_svg(
        "2D Elevation HVAC Cutaway — Temp / Humidity Probe",
        "A 2D orthographic side-elevation cutaway galvanized HVAC duct with a straight stainless temperature and humidity probe with slotted sintered tip descending from a top digital T/RH transmitter.",
        "",
        "",
        "\n\n".join(parts),
    )


def build_steam_humidifier_2d_svg() -> str:
    """Build a 2D orthographic side-elevation cutaway with an animated steam dispersion humidifier."""
    style = """    .airflow-line {
      stroke-dasharray: 16 26;
      animation: airFlowMove2d var(--flow-dur, 1.1s) linear infinite;
    }
    .steam-plume {
      animation: steamDrift2d var(--fan-dur, 2.2s) ease-out infinite;
    }
    .steam-wisp {
      stroke-dasharray: 12 18;
      animation: steamWisp2d var(--flow-dur, 1.2s) linear infinite;
    }
    @keyframes airFlowMove2d {
      from { stroke-dashoffset: 42; }
      to   { stroke-dashoffset: 0; }
    }
    @keyframes steamDrift2d {
      0%   { transform: translate(0px, 0px) scale(0.55); opacity: 0; }
      18%  { opacity: 0.84; }
      68%  { opacity: 0.48; }
      100% { transform: translate(118px, -10px) scale(1.30); opacity: 0; }
    }
    @keyframes steamWisp2d {
      from { stroke-dashoffset: 30; }
      to   { stroke-dashoffset: 0; }
    }"""

    extra_defs = """    <linearGradient id="brassValve2d" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fef08a"/>
      <stop offset="50%" stop-color="#eab308"/>
      <stop offset="100%" stop-color="#a16207"/>
    </linearGradient>
    <linearGradient id="steamActuator2d" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#34d399"/>
      <stop offset="55%" stop-color="#059669"/>
      <stop offset="100%" stop-color="#065f46"/>
    </linearGradient>
    <radialGradient id="steamPuff2d" cx="45%" cy="45%" r="55%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.96"/>
      <stop offset="55%" stop-color="#e0f2fe" stop-opacity="0.74"/>
      <stop offset="100%" stop-color="#bae6fd" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="chamberClip2d">
      <rect x="58" y="156" width="396" height="200"/>
    </clipPath>"""

    parts = [horiz_cutaway_back((145.0, 367.0))]

    # Upstream neutral airflow & downstream humidified aqua-cyan airflow
    flow = ['  <g id="chamber-airflow" class="airflow-group" fill="none" stroke-linecap="round">']
    for sy, dl in [(190.0, "0s"), (256.0, "-0.35s"), (318.0, "-0.7s")]:
        flow.extend(arrow_2d((66.0, sy), (180.0, sy), "#94a3b8", dl, True, 3.0, 7.5, "    "))
        flow.extend(arrow_2d((314.0, sy), (446.0, sy), "#38bdf8", dl, True, 3.2, 8.0, "    "))
    flow.append("  </g>")
    parts.append("\n".join(flow))

    # Stainless steam dispersion manifold & nozzles inside cutaway chamber (x around 204..228)
    man = ['  <g id="steam-dispersion-manifold">']
    # Top and bottom stainless mounting flanges inside duct
    man.append('    <rect x="192" y="156" width="42" height="8" rx="1.5" fill="#64748b" stroke="#0f172a" stroke-width="1.4"/>')
    # Stainless condensate drip pan at floor of duct
    man.append('    <polygon points="184,340 248,340 242,355 190,355" fill="#94a3b8" stroke="#0f172a" stroke-width="1.6" stroke-linejoin="round"/>')
    man.append('    <rect x="192" y="347" width="48" height="5" fill="#475569" opacity="0.8"/>')

    # Main vertical stainless steam header pipe (x in [198, 214], y in [164, 340])
    man.append('    <rect x="198" y="164" width="16" height="176" fill="url(#steelH)" stroke="#0f172a" stroke-width="1.8"/>')
    man.append('    <line x1="203" y1="168" x2="203" y2="336" stroke="#ffffff" stroke-width="2.0" opacity="0.72" stroke-linecap="round"/>')
    # Secondary parallel dispersion tube (x in [218, 228]) with tie collars
    man.append('    <rect x="218" y="172" width="10" height="160" rx="3" fill="url(#steelH)" stroke="#0f172a" stroke-width="1.6"/>')
    for cy_tie in (184, 256, 322):
        man.append(f'    <rect x="212" y="{cy_tie - 4}" width="8" height="8" fill="#64748b" stroke="#0f172a" stroke-width="1.1"/>')

    # Five brass steam injection nozzles mounted along downstream (+X) edge of dispersion header
    nozzle_ys = (184.0, 218.0, 252.0, 286.0, 320.0)
    for ny in nozzle_ys:
        # Collar + tapered brass nozzle pointing right
        man.append(
            f'    <polygon points="228,{fmt(ny - 4.5)} 241,{fmt(ny - 2.6)} 241,{fmt(ny + 2.6)} 228,{fmt(ny + 4.5)}" '
            f'fill="url(#brassValve2d)" stroke="#0f172a" stroke-width="1.3" stroke-linejoin="round"/>'
        )
        man.append(f'    <circle cx="241" cy="{fmt(ny)}" r="2.0" fill="#fef9c3" stroke="#0f172a" stroke-width="0.7"/>')
    man.append("  </g>")
    parts.append("\n".join(man))

    # Animated billowing steam plumes & wavy vapor wisps downstream of nozzles
    steam = ['  <g id="steam-plumes" class="airflow-group" clip-path="url(#chamberClip2d)">']
    for idx, ny in enumerate(nozzle_ys):
        dl_w = f"{-((idx * 0.24) % 1.2):.2f}s"
        w_d = f"M 244,{fmt(ny)} C 276,{fmt(ny - 10)} 308,{fmt(ny + 10)} 348,{fmt(ny - 4)} T 410,{fmt(ny - 6)}"
        steam.append(
            f'    <path d="{w_d}" class="steam-wisp" style="animation-delay:{dl_w}" '
            f'fill="none" stroke="#e0f2fe" stroke-width="2.6" stroke-linecap="round" opacity="0.80"/>'
        )
        # Two staggered billowing steam puffs per nozzle row
        for p_idx, (rx, ry, extra_dl) in enumerate([(18.0, 12.0, 0.0), (15.5, 10.5, 1.1)]):
            dl_p = f"{-((idx * 0.36 + extra_dl) % 2.2):.2f}s"
            steam.append(
                f'    <g transform="translate(250,{fmt(ny)})">'
                f'<g class="steam-plume" style="animation-delay:{dl_p}">'
                f'<ellipse cx="0" cy="0" rx="{fmt(rx)}" ry="{fmt(ry)}" fill="url(#steamPuff2d)"/>'
                f'<ellipse cx="10" cy="-4" rx="{fmt(rx * 0.72)}" ry="{fmt(ry * 0.75)}" fill="url(#steamPuff2d)"/>'
                f'<ellipse cx="-5" cy="4" rx="{fmt(rx * 0.64)}" ry="{fmt(ry * 0.66)}" fill="url(#steamPuff2d)"/>'
                f"</g></g>"
            )
    steam.append("  </g>")
    parts.append("\n".join(steam))

    # Foreground galvanized duct shell
    parts.append(horiz_cutaway_shell())

    # External top steam supply riser, brass modulating control valve, green actuator & pressure gauge
    # + bottom condensate steam-trap drain
    ext = ['  <g id="steam-valve-and-trap">']
    vx = 206.0
    # Top duct penetration collar + stainless riser pipe
    ext.append(f'    <rect x="{fmt(vx - 12)}" y="136" width="24" height="8" rx="1.5" fill="#64748b" stroke="#0f172a" stroke-width="1.4"/>')
    ext.append(f'    <rect x="{fmt(vx - 7)}" y="52" width="14" height="84" fill="url(#steelH)" stroke="#0f172a" stroke-width="1.6"/>')
    ext.append(f'    <rect x="{fmt(vx - 11)}" y="46" width="22" height="10" rx="2" fill="url(#steelH)" stroke="#0f172a" stroke-width="1.4"/>')
    # Steam supply flow badge at top (y = 32)
    ext.append(f'    <circle cx="{fmt(vx)}" cy="32" r="10.5" fill="#059669" stroke="#0f172a" stroke-width="1.4"/>')
    ext.append(f'    <path d="M {fmt(vx)},26 L {fmt(vx)},38 M {fmt(vx - 4)},34 L {fmt(vx)},38 L {fmt(vx + 4)},34" fill="none" stroke="#f8fafc" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>')

    # Brass modulating steam control valve body on riser (y in [82, 112])
    ext.append(f'    <rect x="{fmt(vx - 12)}" y="84" width="24" height="26" rx="4" fill="url(#brassValve2d)" stroke="#0f172a" stroke-width="1.6"/>')
    ext.append(f'    <rect x="{fmt(vx - 15)}" y="80" width="30" height="6" rx="1.5" fill="#ca8a04" stroke="#0f172a" stroke-width="1.2"/>')
    ext.append(f'    <rect x="{fmt(vx - 15)}" y="108" width="30" height="6" rx="1.5" fill="#ca8a04" stroke="#0f172a" stroke-width="1.2"/>')

    # Modulating electric steam actuator mounted to right of valve (x in [234, 294], y in [74, 118])
    ext.append('    <rect x="218" y="92" width="18" height="10" fill="#64748b" stroke="#0f172a" stroke-width="1.4"/>')
    ext.append('    <rect x="234" y="74" width="60" height="44" rx="6" fill="url(#steamActuator2d)" stroke="#0f172a" stroke-width="1.8"/>')
    ext.append('    <rect x="241" y="81" width="46" height="18" rx="3" fill="#0f172a" stroke="#334155" stroke-width="1.1"/>')
    ext.append('    <text x="264" y="94" font-family="ui-monospace,Menlo,monospace" font-size="11" font-weight="700" fill="#a7f3d0" text-anchor="middle">STEAM</text>')
    ext.append('    <circle cx="250" cy="108" r="3.4" fill="#fef08a" stroke="#0f172a" stroke-width="0.9"/>')
    ext.append('    <rect x="259" y="105" width="24" height="6" rx="2" fill="#064e3b" stroke="#0f172a" stroke-width="0.9"/>')

    # Compact steam pressure gauge tee'd off left side of riser (x = 166, y = 76)
    ext.append('    <line x1="199" y1="76" x2="176" y2="76" stroke="#0f172a" stroke-width="5.2" stroke-linecap="round"/>')
    ext.append('    <line x1="199" y1="76" x2="176" y2="76" stroke="#eab308" stroke-width="2.8" stroke-linecap="round"/>')
    ext.append('    <circle cx="164" cy="76" r="15" fill="#475569" stroke="#0f172a" stroke-width="1.6"/>')
    ext.append('    <circle cx="164" cy="76" r="11.5" fill="#f8fafc" stroke="#334155" stroke-width="1.0"/>')
    ext.append('    <path d="M 156,79 A 8.5,8.5 0 0 1 172,79" fill="none" stroke="#94a3b8" stroke-width="1.5"/>')
    ext.append('    <line x1="164" y1="76" x2="170" y2="69" stroke="#dc2626" stroke-width="1.9" stroke-linecap="round"/>')
    ext.append('    <circle cx="164" cy="76" r="2.0" fill="#0f172a"/>')

    # Bottom condensate steam-trap drain below duct wall (y in [368, 424])
    ext.append('    <rect x="208" y="368" width="16" height="24" fill="url(#steelH)" stroke="#0f172a" stroke-width="1.6"/>')
    ext.append('    <rect x="204" y="368" width="24" height="7" rx="1.5" fill="#64748b" stroke="#0f172a" stroke-width="1.3"/>')
    ext.append('    <path d="M 216,392 L 216,408 Q 216,420 230,420 Q 244,420 244,408 L 244,402 L 266,402" fill="none" stroke="#0f172a" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>')
    ext.append('    <path d="M 216,392 L 216,408 Q 216,420 230,420 Q 244,420 244,408 L 244,402 L 266,402" fill="none" stroke="#94a3b8" stroke-width="7.2" stroke-linecap="round" stroke-linejoin="round"/>')
    # Brass steam trap canister on drain line
    ext.append('    <rect x="207" y="388" width="18" height="14" rx="4" fill="url(#brassValve2d)" stroke="#0f172a" stroke-width="1.4"/>')
    ext.append("  </g>")
    parts.append("\n".join(ext))

    return wrap_svg(
        "2D Elevation HVAC Cutaway — Steam Humidifier",
        "A 2D orthographic side-elevation cutaway galvanized HVAC duct containing a stainless-steel steam dispersion humidifier manifold with brass nozzles, billowing animated steam plumes, top modulating steam control valve with actuator and pressure gauge, condensate steam trap, and humidified airflow.",
        style,
        extra_defs,
        "\n\n".join(parts),
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    generators = {
        "supply-fan.svg": lambda: build_fan_2d_svg(is_return=False),
        "cold-coil.svg": lambda: build_coil_2d_svg("cold"),
        "reheat-coil.svg": lambda: build_coil_2d_svg("reheat"),
        "steam-humidifier.svg": build_steam_humidifier_2d_svg,
        "louvered-damper.svg": build_louvered_damper_2d_svg,
        "vertical-louvered-damper.svg": build_vertical_louvered_damper_2d_svg,
        "filter-bank.svg": build_filter_bank_2d_svg,
        "y-duct-splitter-vertical.svg": build_splitter_down_2d_svg,
        "return-duct-splitter.svg": build_return_splitter_2d_svg,
        "wye-splitter-xy.svg": build_wye_splitter_xy_2d_svg,
        "duct-tee-4way.svg": build_duct_tee_4way_2d_svg,
        "duct-elbow-down.svg": lambda: build_duct_elbow_2d_svg("down"),
        "duct-elbow-up.svg": lambda: build_duct_elbow_2d_svg("up"),
        "duct-elbow-top-right.svg": lambda: build_duct_elbow_2d_svg("top-right"),
        "duct-section.svg": lambda: build_blank_duct_2d_svg(vertical=False),
        "vertical-duct-section.svg": lambda: build_blank_duct_2d_svg(vertical=True),
        "fan-wall.svg": build_fan_wall_2d_svg,
        "air-velocity-sensor.svg": build_air_velocity_sensor_2d_svg,
        "high-static-pressure-probe.svg": lambda: build_static_probe_2d_svg("high"),
        "low-static-pressure-probe.svg": lambda: build_static_probe_2d_svg("low"),
        "freezestat-probe.svg": build_freezestat_probe_2d_svg,
        "temp-humidity-probe.svg": build_temp_humidity_probe_2d_svg,
        "return-fan.svg": lambda: build_fan_2d_svg(is_return=True),
    }
    for filename, fn in generators.items():
        svg = fn()
        out = OUT_DIR / filename
        out.write_text(svg, encoding="utf-8", newline="\n")
        print(f"Wrote {len(svg):6d} chars -> 2d/{out.name}")


if __name__ == "__main__":
    main()
