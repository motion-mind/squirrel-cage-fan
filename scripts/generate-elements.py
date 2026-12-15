#!/usr/bin/env python3
"""Procedural isometric SVG generator for HVAC AHU cutaway elements.

Generates 19 standalone 512x512 square SVGs in the same isometric galvanized
cutaway ductwork style as supply-fan.svg:
  1.  cold-coil.svg                    (animated)
  2.  reheat-coil.svg                  (animated)
  3.  louvered-damper.svg              (animated)
  4.  vertical-louvered-damper.svg     (animated)
  5.  y-duct-splitter-vertical.svg
  6.  return-duct-splitter.svg
  7.  dual-duct-splitter.svg
  8.  duct-bend-yx.svg
  9.  duct-section.svg
  10. y-duct-section.svg
  11. vertical-duct-section.svg
  12. fan-wall.svg                     (animated)
  13. filter-bank.svg
  14. air-velocity-sensor.svg
  15. high-static-pressure-probe.svg
  16. low-static-pressure-probe.svg
  17. freezestat-probe.svg
  18. temp-humidity-probe.svg
  19. return-fan.svg                   (animated)
"""

from __future__ import annotations

import math
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

COS30 = math.cos(math.pi / 6.0)
SIN30 = 0.5
ROOT_DIR = Path(__file__).resolve().parent.parent

# Canonical shared isometric grid (100% identical across all 13 AHU/VAV tiles)
STD_OX = 256.0
STD_OY = 242.0
STD_SCALE = 0.85
STD_DUCT_HALF = 64.0
STD_DUCT_X_REAR = -190.0
STD_DUCT_X_FRONT = 190.0


def fmt(v: float) -> str:
    d = Decimal(f"{v:.15g}").quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if d == 0:
        return "0.00"
    return f"{d:.2f}"


def fmt5(v: float) -> str:
    s = f"{v:.5f}"
    return "0.00000" if s == "-0.00000" else s


def fmt_pt(p: tuple[float, float]) -> str:
    return f"{fmt(p[0])},{fmt(p[1])}"


class IsoCanvas:
    """True 30-degree isometric projection helpers matching supply-fan.svg."""

    def __init__(self, ox: float = STD_OX, oy: float = STD_OY, scale: float = STD_SCALE):
        self.ox = ox
        self.oy = oy
        self.scale = scale

    def iso(self, x: float, y: float, z: float) -> tuple[float, float]:
        sx = self.ox + (x - y) * COS30 * self.scale
        sy = self.oy + (x + y) * SIN30 * self.scale - z * self.scale
        return (sx, sy)

    def poly_pts(self, pts3d: list[tuple[float, float, float]]) -> str:
        return " ".join(fmt_pt(self.iso(*p)) for p in pts3d)

    def path_pts(self, pts3d: list[tuple[float, float, float]], close: bool = True) -> str:
        parts = []
        for i, p in enumerate(pts3d):
            pt = self.iso(*p)
            parts.append(f"M {fmt_pt(pt)}" if i == 0 else f" L {fmt_pt(pt)}")
        if close:
            parts.append(" Z")
        return "".join(parts)

    def mat_yz(self) -> str:
        """Affine matrix for Y-Z plane (normal +X): local (p, q) -> y = yc - p, z = zc - q."""
        s = self.scale
        return f"matrix({fmt5(COS30 * s)} {fmt5(-SIN30 * s)} 0.00000 {fmt5(s)} 0 0)"

    def mat_xz(self) -> str:
        """Affine matrix for X-Z plane (normal +Y): local (u, v) -> x = xc + u, z = zc - v."""
        s = self.scale
        return f"matrix({fmt5(COS30 * s)} {fmt5(SIN30 * s)} 0.00000 {fmt5(s)} 0 0)"

    def mat_xy(self) -> str:
        """Affine matrix for X-Y plane (normal +Z): local (u, v) -> x = xc + u, y = yc + v."""
        s = self.scale
        return (
            f"matrix({fmt5(COS30 * s)} {fmt5(SIN30 * s)} "
            f"{fmt5(-COS30 * s)} {fmt5(SIN30 * s)} 0 0)"
        )

    @staticmethod
    def box_faces(
        x0: float, x1: float, y0: float, y1: float, z0: float, z1: float
    ) -> tuple[
        list[tuple[float, float, float]],
        list[tuple[float, float, float]],
        list[tuple[float, float, float]],
    ]:
        top = [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        fl = [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)]
        fr = [(x1, y0, z1), (x1, y1, z1), (x1, y1, z0), (x1, y0, z0)]
        return (top, fl, fr)

    def draw_box(
        self,
        x0: float,
        x1: float,
        y0: float,
        y1: float,
        z0: float,
        z1: float,
        top_fill: str,
        fl_fill: str,
        fr_fill: str,
        stroke: str = "#0f172a",
        sw: float = 1.2,
        indent: str = "    ",
    ) -> list[str]:
        top, fl, fr = self.box_faces(x0, x1, y0, y1, z0, z1)
        return [
            f'{indent}<polygon points="{self.poly_pts(top)}" fill="{top_fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>',
            f'{indent}<polygon points="{self.poly_pts(fl)}" fill="{fl_fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>',
            f'{indent}<polygon points="{self.poly_pts(fr)}" fill="{fr_fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>',
        ]

    def draw_cylinder_x(
        self,
        x0: float,
        x1: float,
        yc: float,
        zc: float,
        r: float,
        fill: str,
        stroke: str = "#0f172a",
        sw: float = 1.2,
        steps: int = 18,
        indent: str = "    ",
    ) -> str:
        back = []
        front = []
        for i in range(steps + 1):
            ang = (-45.0 + 180.0 * i / steps) * math.pi / 180.0
            cy = yc + r * math.cos(ang)
            cz = zc + r * math.sin(ang)
            back.append((x0, cy, cz))
            front.append((x1, cy, cz))
        front.reverse()
        return f'{indent}<polygon points="{self.poly_pts(back + front)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'

    def draw_cylinder_z(
        self,
        xc: float,
        yc: float,
        z0: float,
        z1: float,
        r: float,
        fill: str,
        top_fill: str | None = None,
        stroke: str = "#0f172a",
        sw: float = 1.2,
        steps: int = 18,
        indent: str = "    ",
    ) -> list[str]:
        """Vertical cylinder along Z from z0 to z1, visible front half in iso (+X, +Y)."""
        bot = []
        top = []
        for i in range(steps + 1):
            ang = (-45.0 + 180.0 * i / steps) * math.pi / 180.0
            cx = xc + r * math.cos(ang)
            cy = yc + r * math.sin(ang)
            bot.append((cx, cy, z0))
            top.append((cx, cy, z1))
        top.reverse()
        lines = [
            f'{indent}<polygon points="{self.poly_pts(bot + top)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'
        ]
        if top_fill is not None:
            ct = self.iso(xc, yc, z1)
            lines.append(
                f'{indent}<g transform="translate({fmt(ct[0])},{fmt(ct[1])}) {self.mat_xy()}">'
                f'<circle cx="0" cy="0" r="{fmt(r)}" fill="{top_fill}" stroke="{stroke}" stroke-width="{sw}"/></g>'
            )
        return lines

    def draw_cylinder_y(
        self,
        xc: float,
        y0: float,
        y1: float,
        zc: float,
        r: float,
        fill: str,
        stroke: str = "#0f172a",
        sw: float = 1.1,
        steps: int = 16,
        indent: str = "    ",
    ) -> str:
        """Horizontal cylinder along Y from y0 to y1."""
        back = []
        front = []
        for i in range(steps + 1):
            ang = (-45.0 + 180.0 * i / steps) * math.pi / 180.0
            cx = xc + r * math.cos(ang)
            cz = zc + r * math.sin(ang)
            back.append((cx, y0, cz))
            front.append((cx, y1, cz))
        front.reverse()
        return f'{indent}<polygon points="{self.poly_pts(back + front)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'


COMMON_DEFS = """    <filter id="softShadow" x="-15%" y="-15%" width="130%" height="130%">
      <feGaussianBlur stdDeviation="8"/>
    </filter>

    <!-- Galvanized Duct Gradients -->
    <linearGradient id="ductTop" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#f1f5f9"/>
      <stop offset="50%" stop-color="#dce4ed"/>
      <stop offset="100%" stop-color="#cbd5e1"/>
    </linearGradient>
    <linearGradient id="ductSide" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#b8c5d4"/>
      <stop offset="55%" stop-color="#94a3b8"/>
      <stop offset="100%" stop-color="#7c8ea3"/>
    </linearGradient>
    <linearGradient id="flangeTop" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#cbd5e1"/>
      <stop offset="100%" stop-color="#94a3b8"/>
    </linearGradient>
    <linearGradient id="flangeSide" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#7c8ea3"/>
      <stop offset="100%" stop-color="#586a80"/>
    </linearGradient>
    <linearGradient id="flangeFront" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#64748b"/>
      <stop offset="100%" stop-color="#475569"/>
    </linearGradient>
    <linearGradient id="ductInterior" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0f172a"/>
      <stop offset="100%" stop-color="#1e293b"/>
    </linearGradient>

    <!-- AHU Chamber Interior Gradients -->
    <linearGradient id="chamberBackWall" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#1e293b"/>
      <stop offset="60%" stop-color="#162032"/>
      <stop offset="100%" stop-color="#0f172a"/>
    </linearGradient>
    <linearGradient id="chamberFloor" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#334155"/>
      <stop offset="55%" stop-color="#283548"/>
      <stop offset="100%" stop-color="#1e293b"/>
    </linearGradient>
    <linearGradient id="rearPassageGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#090e1a"/>
      <stop offset="100%" stop-color="#1e293b"/>
    </linearGradient>
    <linearGradient id="bulkheadFace" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#4a79a5"/>
      <stop offset="55%" stop-color="#335d85"/>
      <stop offset="100%" stop-color="#21405e"/>
    </linearGradient>
    <linearGradient id="copperPipe" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#f6b282"/>
      <stop offset="45%" stop-color="#d97736"/>
      <stop offset="100%" stop-color="#8a3d14"/>
    </linearGradient>
    <linearGradient id="copperHoriz" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#f6b282"/>
      <stop offset="45%" stop-color="#d97736"/>
      <stop offset="100%" stop-color="#8a3d14"/>
    </linearGradient>
    <linearGradient id="steelRod" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#f8fafc"/>
      <stop offset="45%" stop-color="#cbd5e1"/>
      <stop offset="100%" stop-color="#475569"/>
    </linearGradient>
    <linearGradient id="shaftGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#f8fafc"/>
      <stop offset="45%" stop-color="#cbd5e1"/>
      <stop offset="100%" stop-color="#475569"/>
    </linearGradient>
    <linearGradient id="motorBody" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#6b9cc9"/>
      <stop offset="35%" stop-color="#45739e"/>
      <stop offset="75%" stop-color="#2c5175"/>
      <stop offset="100%" stop-color="#1a344d"/>
    </linearGradient>
    <radialGradient id="hubPlateGrad" cx="40%" cy="35%" r="65%">
      <stop offset="0%" stop-color="#64748b"/>
      <stop offset="65%" stop-color="#3b4d63"/>
      <stop offset="100%" stop-color="#1e293b"/>
    </radialGradient>"""


class StandardDuctLayout:
    """Reusable isometric galvanized AHU cutaway duct builder matching supply-fan.svg."""

    def __init__(
        self,
        canvas: IsoCanvas,
        duct_x_rear: float = STD_DUCT_X_REAR,
        cham_x0: float = -126.0,
        cham_x1: float = 126.0,
        duct_x_front: float = STD_DUCT_X_FRONT,
        duct_y0: float = -STD_DUCT_HALF,
        duct_y1: float = STD_DUCT_HALF,
        duct_z0: float = -STD_DUCT_HALF,
        duct_z1: float = STD_DUCT_HALF,
        cut_x0: float = -110.0,
        cut_x1: float = 110.0,
        cut_y_back: float = -44.0,
        cut_z_sill: float = -48.0,
        wall_t: float = 3.2,
    ):
        self.c = canvas
        self.duct_x_rear = duct_x_rear
        self.cham_x0 = cham_x0
        self.cham_x1 = cham_x1
        self.duct_x_front = duct_x_front
        self.y0 = duct_y0
        self.y1 = duct_y1
        self.z0 = duct_z0
        self.z1 = duct_z1
        self.cut_x0 = cut_x0
        self.cut_x1 = cut_x1
        self.cut_y_back = cut_y_back
        self.cut_z_sill = cut_z_sill
        self.wall_t = wall_t

    @property
    def inner_bounds(self) -> tuple[float, float, float, float, float, float]:
        return (
            self.cham_x0 + 3.5,
            self.cham_x1 - 3.5,
            self.y0 + self.wall_t,
            self.y1 - self.wall_t,
            self.z0 + self.wall_t,
            self.z1 - self.wall_t,
        )

    def open_duct_clip_def(self) -> str:
        iy0, iy1 = self.y0 + 4.0, self.y1 - 4.0
        iz0, iz1 = self.z0 + 4.0, self.z1 - 4.0
        ox = self.duct_x_front + 3.5
        rect = [(ox, iy0, iz1), (ox, iy1, iz1), (ox, iy1, iz0), (ox, iy0, iz0)]
        return (
            '    <clipPath id="openDuctClip">\n'
            f'      <polygon points="{self.c.poly_pts(rect)}"/>\n'
            "    </clipPath>"
        )

    def ground_shadow(self) -> str:
        zg = self.z0 - 16.0
        poly = [
            (self.duct_x_rear - 10, self.y0 - 12, zg),
            (self.duct_x_front + 14, self.y0 - 12, zg),
            (self.duct_x_front + 14, self.y1 + 14, zg),
            (self.duct_x_rear - 10, self.y1 + 14, zg),
        ]
        return f'  <polygon points="{self.c.poly_pts(poly)}" fill="#0f172a" opacity="0.14" filter="url(#softShadow)"/>'

    def flange_svg(
        self, x_pos: float, thick: float = 7.0, pad: float = 8.0, open_end: bool = False
    ) -> str:
        x0 = x_pos - thick / 2.0
        x1 = x_pos + thick / 2.0
        y0, y1 = self.y0 - pad, self.y1 + pad
        z0, z1 = self.z0 - pad, self.z1 + pad
        top, fl, fr = self.c.box_faces(x0, x1, y0, y1, z0, z1)
        lines = [
            f'    <polygon points="{self.c.poly_pts(top)}" fill="url(#flangeTop)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
            f'    <polygon points="{self.c.poly_pts(fl)}" fill="url(#flangeSide)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
        ]
        if open_end:
            lines.append(
                f'    <polygon points="{self.c.poly_pts(fr)}" fill="url(#flangeFront)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>'
            )
            iy0, iy1 = self.y0 + 4.0, self.y1 - 4.0
            iz0, iz1 = self.z0 + 4.0, self.z1 - 4.0
            inner_rect = [(x1, iy0, iz1), (x1, iy1, iz1), (x1, iy1, iz0), (x1, iy0, iz0)]
            lines.append(
                f'    <polygon points="{self.c.poly_pts(inner_rect)}" fill="url(#ductInterior)" stroke="#0f172a" stroke-width="1.5" stroke-linejoin="round"/>'
            )
            depth = 68.0
            inner_floor = [(x1, iy0, iz0), (x1, iy1, iz0), (x1 - depth, iy1, iz0), (x1 - depth, iy0, iz0)]
            inner_back = [(x1, iy0, iz1), (x1, iy0, iz0), (x1 - depth, iy0, iz0), (x1 - depth, iy0, iz1)]
            ps1 = self.c.iso(x1, iy0, iz0)
            ps2 = self.c.iso(x1 - depth, iy0, iz0)
            lines.append('    <g clip-path="url(#openDuctClip)">')
            lines.append(f'      <polygon points="{self.c.poly_pts(inner_floor)}" fill="#334155" opacity="0.85"/>')
            lines.append(f'      <polygon points="{self.c.poly_pts(inner_back)}" fill="#1e293b" opacity="0.92"/>')
            lines.append(
                f'      <line x1="{fmt(ps1[0])}" y1="{fmt(ps1[1])}" x2="{fmt(ps2[0])}" y2="{fmt(ps2[1])}" stroke="#475569" stroke-width="1.2"/>'
            )
            lines.append("    </g>")
            bolts = [
                (x1, y0 + 5.0, z1 - 5.0),
                (x1, 0.0, z1 - 5.0),
                (x1, y1 - 5.0, z1 - 5.0),
                (x1, y1 - 5.0, 0.0),
                (x1, y1 - 5.0, z0 + 5.0),
                (x1, 0.0, z0 + 5.0),
                (x1, y0 + 5.0, z0 + 5.0),
                (x1, y0 + 5.0, 0.0),
            ]
            for b in bolts:
                sp = self.c.iso(*b)
                lines.append(
                    f'    <circle cx="{fmt(sp[0])}" cy="{fmt(sp[1])}" r="2.1" fill="#e2e8f0" stroke="#1e293b" stroke-width="0.9"/>'
                )
        else:
            lines.append(
                f'    <polygon points="{self.c.poly_pts(fr)}" fill="url(#flangeFront)" stroke="#1e293b" stroke-width="1.4" stroke-linejoin="round"/>'
            )
            for by in (self.y0 * 0.75, 0.0, self.y1 * 0.75):
                sp = self.c.iso(x_pos, by, z1)
                lines.append(
                    f'    <ellipse cx="{fmt(sp[0])}" cy="{fmt(sp[1])}" rx="2.3" ry="1.4" fill="#f1f5f9" stroke="#1e293b" stroke-width="0.8"/>'
                )
            for bz in (self.z0 * 0.72, 0.0, self.z1 * 0.72):
                sp = self.c.iso(x_pos, y1, bz)
                lines.append(
                    f'    <circle cx="{fmt(sp[0])}" cy="{fmt(sp[1])}" r="1.9" fill="#cbd5e1" stroke="#1e293b" stroke-width="0.8"/>'
                )
        return "\n".join(lines)

    def duct_section_svg(self, xa: float, xb: float) -> str:
        top, fl, _ = self.c.box_faces(xa, xb, self.y0, self.y1, self.z0, self.z1)
        lines = [
            f'    <polygon points="{self.c.poly_pts(top)}" fill="url(#ductTop)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
            f'    <polygon points="{self.c.poly_pts(fl)}" fill="url(#ductSide)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
        ]
        xm = (xa + xb) / 2.0
        tc = self.c.iso(xm, 0.0, self.z1)
        t00 = self.c.iso(xa + 2, self.y0 + 2, self.z1)
        t10 = self.c.iso(xb - 2, self.y0 + 2, self.z1)
        t11 = self.c.iso(xb - 2, self.y1 - 2, self.z1)
        t01 = self.c.iso(xa + 2, self.y1 - 2, self.z1)
        lines.extend(
            [
                f'    <polygon points="{fmt_pt(t00)} {fmt_pt(t10)} {fmt_pt(tc)}" fill="#ffffff" opacity="0.22"/>',
                f'    <polygon points="{fmt_pt(t01)} {fmt_pt(t11)} {fmt_pt(tc)}" fill="#475569" opacity="0.09"/>',
                f'    <line x1="{fmt(t00[0])}" y1="{fmt(t00[1])}" x2="{fmt(t11[0])}" y2="{fmt(t11[1])}" stroke="#94a3b8" stroke-width="0.9" opacity="0.55"/>',
                f'    <line x1="{fmt(t10[0])}" y1="{fmt(t10[1])}" x2="{fmt(t01[0])}" y2="{fmt(t01[1])}" stroke="#f8fafc" stroke-width="0.9" opacity="0.65"/>',
            ]
        )
        sc = self.c.iso(xm, self.y1, 0.0)
        s00 = self.c.iso(xa + 2, self.y1, self.z1 - 2)
        s10 = self.c.iso(xb - 2, self.y1, self.z1 - 2)
        s11 = self.c.iso(xb - 2, self.y1, self.z0 + 2)
        s01 = self.c.iso(xa + 2, self.y1, self.z0 + 2)
        lines.extend(
            [
                f'    <polygon points="{fmt_pt(s00)} {fmt_pt(s10)} {fmt_pt(sc)}" fill="#ffffff" opacity="0.14"/>',
                f'    <polygon points="{fmt_pt(s01)} {fmt_pt(s11)} {fmt_pt(sc)}" fill="#0f172a" opacity="0.10"/>',
                f'    <line x1="{fmt(s00[0])}" y1="{fmt(s00[1])}" x2="{fmt(s11[0])}" y2="{fmt(s11[1])}" stroke="#64748b" stroke-width="0.9" opacity="0.45"/>',
                f'    <line x1="{fmt(s10[0])}" y1="{fmt(s10[1])}" x2="{fmt(s01[0])}" y2="{fmt(s01[1])}" stroke="#e2e8f0" stroke-width="0.9" opacity="0.45"/>',
            ]
        )
        return "\n".join(lines)

    def rear_duct_svg(self) -> str:
        return (
            '  <g id="rear-duct">\n'
            f"{self.flange_svg(self.duct_x_rear, 7.0, 8.0, False)}\n"
            f"{self.duct_section_svg(self.duct_x_rear + 3.5, self.cham_x0 - 3.5)}\n"
            f"{self.flange_svg(self.cham_x0, 7.0, 8.0, False)}\n"
            "  </g>"
        )

    def front_duct_svg(self) -> str:
        return (
            '  <g id="front-duct">\n'
            f"{self.flange_svg(self.cham_x1, 7.0, 8.0, False)}\n"
            f"{self.duct_section_svg(self.cham_x1 + 3.5, self.duct_x_front - 3.5)}\n"
            f"{self.flange_svg(self.duct_x_front, 7.0, 8.0, True)}\n"
            "  </g>"
        )

    def chamber_interior_base(self, seams: tuple[float, ...] = (-30.0, 30.0, 88.0)) -> list[str]:
        xa, xb, y0, y1, z0, z1 = self.inner_bounds
        lines = [
            '  <g id="chamber-interior">',
            f'    <polygon points="{self.c.poly_pts([(xa,y0,z1),(xb,y0,z1),(xb,y0,z0),(xa,y0,z0)])}" fill="url(#chamberBackWall)" stroke="#0f172a" stroke-width="1.3"/>',
            f'    <polygon points="{self.c.poly_pts([(xa,y0,z1),(xa,y1,z1),(xa,y1,z0),(xa,y0,z0)])}" fill="url(#rearPassageGrad)" stroke="#0f172a" stroke-width="1.3"/>',
            f'    <polygon points="{self.c.poly_pts([(xa,y0,z0),(xb,y0,z0),(xb,y1,z0),(xa,y1,z0)])}" fill="url(#chamberFloor)" stroke="#0f172a" stroke-width="1.3"/>',
        ]
        for rx in seams:
            p1 = self.c.iso(rx, y0, z1)
            p2 = self.c.iso(rx, y0, z0)
            p3 = self.c.iso(rx, y1, z0)
            lines.append(
                f'    <line x1="{fmt(p1[0])}" y1="{fmt(p1[1])}" x2="{fmt(p2[0])}" y2="{fmt(p2[1])}" stroke="#334155" stroke-width="1.0" opacity="0.6"/>'
            )
            lines.append(
                f'    <line x1="{fmt(p2[0])}" y1="{fmt(p2[1])}" x2="{fmt(p3[0])}" y2="{fmt(p3[1])}" stroke="#475569" stroke-width="1.0" opacity="0.5"/>'
            )
        return lines

    def cutaway_shell_svg(self, rivets: tuple[float, ...] = (-68.0, -22.0, 22.0, 68.0)) -> str:
        xa = self.cham_x0 + 3.5
        xb = self.cham_x1 - 3.5
        y0, y1, z0, z1, t = self.y0, self.y1, self.z0, self.z1, self.wall_t
        cx0, cx1, cyb, czs = self.cut_x0, self.cut_x1, self.cut_y_back, self.cut_z_sill
        lines = [
            '  <g id="duct-cutaway-shell">',
            f'    <polygon points="{self.c.poly_pts([(cx0,cyb,z1),(cx1,cyb,z1),(cx1,cyb,z1-t),(cx0,cyb,z1-t)])}" fill="#e2e8f0" stroke="#1e293b" stroke-width="1.2" stroke-linejoin="round"/>',
            f'    <polygon points="{self.c.poly_pts([(cx0,cyb,z1),(cx0,y1,z1),(cx0,y1,z1-t),(cx0,cyb,z1-t)])}" fill="#f1f5f9" stroke="#1e293b" stroke-width="1.2" stroke-linejoin="round"/>',
            f'    <polygon points="{self.c.poly_pts([(cx0,y1-t,z1),(cx0,y1,z1),(cx0,y1,czs),(cx0,y1-t,czs)])}" fill="#cbd5e1" stroke="#1e293b" stroke-width="1.2" stroke-linejoin="round"/>',
            f'    <polygon points="{self.c.poly_pts([(cx0,y1-t,czs),(cx1,y1-t,czs),(cx1,y1,czs),(cx0,y1,czs)])}" fill="#f8fafc" stroke="#1e293b" stroke-width="1.2" stroke-linejoin="round"/>',
            f'    <polygon points="{self.c.poly_pts([(xa,y0,z1),(xb,y0,z1),(xb,y1,z1),(cx1,y1,z1),(cx1,cyb,z1),(cx0,cyb,z1),(cx0,y1,z1),(xa,y1,z1)])}" fill="url(#ductTop)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
            f'    <polygon points="{self.c.poly_pts([(xa,y1,z1),(cx0,y1,z1),(cx0,y1,czs),(cx1,y1,czs),(cx1,y1,z1),(xb,y1,z1),(xb,y1,z0),(xa,y1,z0)])}" fill="url(#ductSide)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
            f'    <path d="{self.c.path_pts([(cx0,y1,z1),(cx0,cyb,z1),(cx1,cyb,z1),(cx1,y1,z1)], False)}" fill="none" stroke="#f8fafc" stroke-width="1.5" opacity="0.9"/>',
            f'    <path d="{self.c.path_pts([(cx0,y1,z1),(cx0,y1,czs),(cx1,y1,czs),(cx1,y1,z1)], False)}" fill="none" stroke="#f8fafc" stroke-width="1.3" opacity="0.75"/>',
        ]
        for rx in rivets:
            sp = self.c.iso(rx, y1, czs - 9.0)
            lines.append(
                f'    <circle cx="{fmt(sp[0])}" cy="{fmt(sp[1])}" r="1.5" fill="#e2e8f0" stroke="#1e293b" stroke-width="0.7"/>'
            )
        lines.append("  </g>")
        return "\n".join(lines)

    def stream_arrow_svg(
        self,
        p0: tuple[float, float, float],
        p1: tuple[float, float, float],
        color: str,
        delay: str = "0s",
        animated: bool = True,
        sw: float = 2.6,
        head_size: float = 7.2,
        cls: str = "airflow-line",
        indent: str = "    ",
    ) -> list[str]:
        s0 = self.c.iso(*p0)
        s1 = self.c.iso(*p1)
        dx, dy = s1[0] - s0[0], s1[1] - s0[1]
        ln = math.hypot(dx, dy) or 1.0
        ux, uy = dx / ln, dy / ln
        nx, ny = -uy, ux
        w1 = (s1[0] - ux * head_size + nx * (head_size * 0.5), s1[1] - uy * head_size + ny * (head_size * 0.5))
        w2 = (s1[0] - ux * head_size - nx * (head_size * 0.5), s1[1] - uy * head_size - ny * (head_size * 0.5))
        d = f"M {fmt_pt(s0)} L {fmt_pt(s1)}"
        lines = [f'{indent}<path d="{d}" stroke="{color}" stroke-width="{sw - 0.4:.1f}" opacity="0.24"/>']
        if animated:
            lines.append(
                f'{indent}<path d="{d}" class="{cls}" style="animation-delay:{delay}" stroke="{color}" stroke-width="{sw:.1f}"/>'
            )
        else:
            lines.append(f'{indent}<path d="{d}" stroke="{color}" stroke-width="{sw:.1f}" opacity="0.78"/>')
        lines.append(
            f'{indent}<path d="M {fmt_pt(w1)} L {fmt_pt(s1)} L {fmt_pt(w2)}" stroke="{color}" stroke-width="{sw - 0.5:.1f}" stroke-linejoin="round" opacity="0.88"/>'
        )
        return lines

    def rear_airflow(
        self, color: str = "#38bdf8", reverse: bool = False, animated: bool = True, cls: str = "airflow-line"
    ) -> str:
        lines = ['  <g id="rear-airflow-indicators" class="airflow-group" fill="none" stroke-linecap="round">']
        streams = [
            ((self.duct_x_rear - 54.0, -20.0, 22.0), (self.duct_x_rear - 6.0, -20.0, 22.0), "0s"),
            ((self.duct_x_rear - 62.0, 0.0, 0.0), (self.duct_x_rear - 6.0, 0.0, 0.0), "-0.35s"),
            ((self.duct_x_rear - 50.0, 20.0, -22.0), (self.duct_x_rear - 6.0, 20.0, -22.0), "-0.7s"),
        ]
        for p0, p1, delay in streams:
            if reverse:
                p0, p1 = p1, p0
            lines.extend(self.stream_arrow_svg(p0, p1, color, delay, animated=animated, sw=2.6, head_size=7.0, cls=cls))
        lines.append("  </g>")
        return "\n".join(lines)

    def front_airflow(
        self, color: str = "#38bdf8", reverse: bool = False, animated: bool = True, cls: str = "airflow-line"
    ) -> str:
        lines = ['  <g id="airflow-indicators" class="airflow-group" fill="none" stroke-linecap="round">']
        streams = [
            ((self.duct_x_front - 4.0, -24.0, 22.0), (self.duct_x_front + 56.0, -24.0, 22.0), "0s"),
            ((self.duct_x_front - 4.0, 0.0, 0.0), (self.duct_x_front + 68.0, 0.0, 0.0), "-0.35s"),
            ((self.duct_x_front - 4.0, 24.0, -22.0), (self.duct_x_front + 52.0, 24.0, -22.0), "-0.7s"),
        ]
        for p0, p1, delay in streams:
            if reverse:
                p0, p1 = p1, p0
            lines.extend(self.stream_arrow_svg(p0, p1, color, delay, animated=animated, sw=2.8, head_size=7.5, cls=cls))
        lines.append("  </g>")
        return "\n".join(lines)


def wrap_svg(title: str, desc: str, style: str, extra_defs: str, body: str) -> str:
    style_block = f"  <style>\n{style}\n  </style>\n" if style.strip() else ""
    extra = f"\n{extra_defs}" if extra_defs.strip() else ""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" '
        'role="img" aria-labelledby="title desc">\n'
        f'  <title id="title">{title}</title>\n'
        f'  <desc id="desc">{desc}</desc>\n'
        f"{style_block}"
        "  <defs>\n"
        f"{COMMON_DEFS}"
        f"{extra}\n"
        "  </defs>\n\n"
        f"{body}\n"
        "</svg>"
    )


# ==============================================================================
# 1 & 2. Cold Coil & Reheat/Preheat Coil (Animated)
# ==============================================================================
def build_coil_svg(mode: str) -> str:
    """Build either 'cold' (chilled water cooling coil) or 'reheat' (hot water heating coil)."""
    is_cold = mode == "cold"
    c = IsoCanvas()
    d = StandardDuctLayout(c)
    xa, xb, y0, y1, z0, z1 = d.inner_bounds

    cx0, cx1 = -34.0, 20.0  # Coil bank shifted slightly left so downstream arrowheads & drain pan shine!
    cy0, cy1 = y0 + 2.5, y1 - 2.5
    cz0 = z0 + (11.0 if is_cold else 3.0)
    cz1 = z1 - 3.0

    in_color = "#fb923c" if is_cold else "#38bdf8"
    out_color = "#38bdf8" if is_cold else "#f97316"
    pipe_band = "#0284c7" if is_cold else "#dc2626"
    valve_color = "#0ea5e9" if is_cold else "#ef4444"
    glow_color = "#7dd3fc" if is_cold else "#fb923c"

    style = """    .airflow-line {
      stroke-dasharray: 16 26;
      animation: airFlowMove var(--flow-dur, 1.1s) linear infinite;
    }
    .coil-thermal-pulse {
      animation: thermalPulse var(--fan-dur, 2.2s) ease-in-out infinite;
    }
    .condensate-drop {
      animation: dripFall var(--fan-dur, 1.8s) ease-in infinite;
    }
    .heat-wave {
      stroke-dasharray: 8 14;
      animation: waveRise var(--flow-dur, 1.3s) linear infinite;
    }
    @keyframes airFlowMove {
      from { stroke-dashoffset: 42; }
      to   { stroke-dashoffset: 0; }
    }
    @keyframes thermalPulse {
      0%, 100% { opacity: 0.22; }
      50%      { opacity: 0.62; }
    }
    @keyframes dripFall {
      0%   { transform: translateY(0px); opacity: 0; }
      15%  { opacity: 0.95; }
      85%  { opacity: 0.95; }
      100% { transform: translateY(13px); opacity: 0; }
    }
    @keyframes waveRise {
      from { stroke-dashoffset: 22; }
      to   { stroke-dashoffset: 0; }
    }"""

    extra_defs = (
        d.open_duct_clip_def()
        + "\n"
        + (
            """    <linearGradient id="coilFinFace" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#e0f2fe"/>
      <stop offset="45%" stop-color="#93c5fd"/>
      <stop offset="100%" stop-color="#3b82f6"/>
    </linearGradient>
    <linearGradient id="coilFinTop" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#f0f9ff"/>
      <stop offset="100%" stop-color="#bae6fd"/>
    </linearGradient>
    <linearGradient id="waterPool" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="#0284c7" stop-opacity="0.92"/>
    </linearGradient>
    <linearGradient id="chilledPipe" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#bae6fd"/>
      <stop offset="45%" stop-color="#0ea5e9"/>
      <stop offset="100%" stop-color="#0369a1"/>
    </linearGradient>"""
            if is_cold
            else """    <linearGradient id="coilFinFace" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ffedd5"/>
      <stop offset="45%" stop-color="#fdba74"/>
      <stop offset="100%" stop-color="#ea580c"/>
    </linearGradient>
    <linearGradient id="coilFinTop" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fff7ed"/>
      <stop offset="100%" stop-color="#fed7aa"/>
    </linearGradient>"""
        )
    )

    pipe_grad = "url(#chilledPipe)" if is_cold else "url(#copperPipe)"
    pipe_cap = "#bae6fd" if is_cold else "#f6b282"
    pipe_solid = "#0ea5e9" if is_cold else "#d97736"
    pipe_tube_tint = "#0284c7" if is_cold else "#b45309"
    collar_band = "#1d4ed8" if is_cold else pipe_band

    interior = d.chamber_interior_base(seams=(-64.0, 56.0, 96.0))
    interior.append('    <g class="airflow-group" fill="none" stroke-linecap="round">')
    for sy, sz, delay in [(-20.0, 20.0, "0s"), (4.0, 2.0, "-0.35s"), (20.0, -16.0, "-0.7s")]:
        interior.extend(
            d.stream_arrow_svg(
                (xa + 6.0, sy, sz), (cx0 - 6.0, sy, sz), in_color, delay, sw=2.3, head_size=5.6, indent="      "
            )
        )
    interior.append("    </g>")

    sh = [(cx0 - 8.0, cy0, z0), (cx1 + 14.0, cy0, z0), (cx1 + 14.0, cy1, z0), (cx0 - 8.0, cy1, z0)]
    interior.append(f'    <polygon points="{c.poly_pts(sh)}" fill="#020617" opacity="0.42"/>')

    if is_cold:
        px0, px1 = cx0 - 10.0, cx1 + 22.0
        pz0, pz1 = z0, z0 + 9.0
        interior.append('    <g id="condensate-drain-pan">')
        interior.extend(c.draw_box(px0, px1, cy0, cy1, pz0, pz1, "#64748b", "#475569", "#334155", "#0f172a", 1.2))
        pool = [(px0 + 4, cy0 + 4, pz1), (px1 - 4, cy0 + 4, pz1), (px1 - 4, cy1 - 4, pz1), (px0 + 4, cy1 - 4, pz1)]
        interior.append(
            f'      <polygon points="{c.poly_pts(pool)}" fill="url(#waterPool)" stroke="#0369a1" stroke-width="0.9"/>'
        )
        r1, r2 = c.iso(px0 + 14, -18, pz1), c.iso(px1 - 12, -18, pz1)
        r3, r4 = c.iso(px0 + 18, 16, pz1), c.iso(px1 - 16, 16, pz1)
        interior.append(
            f'      <line x1="{fmt(r1[0])}" y1="{fmt(r1[1])}" x2="{fmt(r2[0])}" y2="{fmt(r2[1])}" stroke="#e0f2fe" stroke-width="1.2" opacity="0.65" stroke-linecap="round"/>'
        )
        interior.append(
            f'      <line x1="{fmt(r3[0])}" y1="{fmt(r3[1])}" x2="{fmt(r4[0])}" y2="{fmt(r4[1])}" stroke="#bae6fd" stroke-width="1.0" opacity="0.55" stroke-linecap="round"/>'
        )
        interior.append("    </g>")

    interior.append("  </g>")

    # Coil assembly
    coil = [f'  <g id="{"cold" if is_cold else "reheat"}-coil-assembly">']
    coil.extend(c.draw_box(cx0, cx1, cy0, cy1, cz0, cz1, "#94a3b8", "#64748b", "#475569", "#0f172a", 1.4))

    fx0, fx1 = cx0 + 4.0, cx1 - 3.0
    fy0, fy1 = cy0 + 4.5, cy1 - 4.5
    fz0, fz1 = cz0 + 4.5, cz1 - 4.5
    top_f, fl_f, fr_f = c.box_faces(fx0, fx1, fy0, fy1, fz0, fz1)
    coil.append(
        f'    <polygon points="{c.poly_pts(top_f)}" fill="url(#coilFinTop)" stroke="#1e293b" stroke-width="1.0" stroke-linejoin="round"/>'
    )
    coil.append(
        f'    <polygon points="{c.poly_pts(fr_f)}" fill="url(#coilFinFace)" stroke="#1e293b" stroke-width="1.2" stroke-linejoin="round"/>'
    )
    coil.append(f'    <polygon class="coil-thermal-pulse" points="{c.poly_pts(fr_f)}" fill="{glow_color}"/>')

    n_fins = 14
    for i in range(1, n_fins):
        fy = fy0 + (fy1 - fy0) * i / n_fins
        p_top, p_bot, p_back = c.iso(fx1, fy, fz1), c.iso(fx1, fy, fz0), c.iso(fx0, fy, fz1)
        coil.append(
            f'    <line x1="{fmt(p_top[0])}" y1="{fmt(p_top[1])}" x2="{fmt(p_bot[0])}" y2="{fmt(p_bot[1])}" stroke="#1e293b" stroke-width="0.9" opacity="0.55"/>'
        )
        coil.append(
            f'    <line x1="{fmt(p_back[0])}" y1="{fmt(p_back[1])}" x2="{fmt(p_top[0])}" y2="{fmt(p_top[1])}" stroke="#334155" stroke-width="0.8" opacity="0.45"/>'
        )

    tube_zs = [fz0 + (fz1 - fz0) * (k + 0.5) / 6.0 for k in range(6)]
    for tz in tube_zs:
        p1, p2 = c.iso(fx1, fy0 + 2.0, tz), c.iso(fx1, fy1 - 2.0, tz)
        coil.append(
            f'    <line x1="{fmt(p1[0])}" y1="{fmt(p1[1])}" x2="{fmt(p2[0])}" y2="{fmt(p2[1])}" stroke="{pipe_tube_tint}" stroke-width="1.8" opacity="0.45"/>'
        )

    coil.append(
        f'    <polygon points="{c.poly_pts(fl_f)}" fill="#334155" stroke="#0f172a" stroke-width="1.2" stroke-linejoin="round"/>'
    )
    mat_xz = c.mat_xz()
    for row_x in (fx0 + 10.0, fx1 - 10.0):
        for k in range(0, len(tube_zs) - 1, 2):
            z_mid = (tube_zs[k] + tube_zs[k + 1]) * 0.5
            r_bend = abs(tube_zs[k + 1] - tube_zs[k]) * 0.5
            cu_pt = c.iso(row_x, fy1 + 2.5, z_mid)
            coil.append(
                f'    <g transform="translate({fmt(cu_pt[0])},{fmt(cu_pt[1])}) {mat_xz}">'
                f'<ellipse cx="0" cy="0" rx="5.2" ry="{fmt(r_bend + 2.2)}" fill="none" stroke="#0f172a" stroke-width="5.2"/>'
                f'<ellipse cx="0" cy="0" rx="5.2" ry="{fmt(r_bend + 2.2)}" fill="none" stroke="{pipe_grad}" stroke-width="3.2"/>'
                f"</g>"
            )
        for tz in tube_zs:
            pt = c.iso(row_x, fy1 + 0.5, tz)
            coil.append(
                f'    <circle cx="{fmt(pt[0])}" cy="{fmt(pt[1])}" r="2.7" fill="{pipe_solid}" stroke="#0f172a" stroke-width="0.9"/>'
            )

    if is_cold:
        coil.append('    <g id="condensation-drips">')
        for dx_drop, dy_drop, delay in [(fx1 + 3, -24, "0s"), (fx1 + 3, -2, "-0.6s"), (fx1 + 3, 20, "-1.2s"), (fx1 + 3, 38, "-0.9s")]:
            dp = c.iso(dx_drop, dy_drop, cz0 + 1.0)
            coil.append(
                f'      <g class="condensate-drop" style="animation-delay:{delay}">'
                f'<path d="M {fmt(dp[0])},{fmt(dp[1]-2.5)} Q {fmt(dp[0]+2.4)},{fmt(dp[1]+1.5)} {fmt(dp[0])},{fmt(dp[1]+3.5)} '
                f'Q {fmt(dp[0]-2.4)},{fmt(dp[1]+1.5)} {fmt(dp[0])},{fmt(dp[1]-2.5)} Z" fill="#7dd3fc" stroke="#0284c7" stroke-width="0.7"/>'
                f"</g>"
            )
        coil.append("    </g>")
    else:
        coil.append('    <g id="heat-shimmer" class="airflow-group" fill="none" stroke-linecap="round">')
        for hy, delay in [(-22.0, "0s"), (2.0, "-0.45s"), (24.0, "-0.9s")]:
            p0, p1, p2, p3 = c.iso(fx1 + 10, hy, -24), c.iso(fx1 + 16, hy, -6), c.iso(fx1 + 10, hy, 12), c.iso(fx1 + 16, hy, 30)
            d_wave = f"M {fmt_pt(p0)} Q {fmt_pt(p1)} {fmt_pt(p2)} T {fmt_pt(p3)}"
            coil.append(
                f'      <path d="{d_wave}" class="heat-wave" style="animation-delay:{delay}" stroke="#fdba74" stroke-width="2.2" opacity="0.82"/>'
            )
        coil.append("    </g>")

    coil.append("  </g>")

    # Downstream internal airflow ending clearly inside the cutaway window so arrowheads are 100% visible!
    plenum_flow = ['  <g id="plenum-airflow" class="airflow-group" fill="none" stroke-linecap="round">']
    for sy, sz, x_end, delay in [(-24.0, 22.0, 74.0, "0s"), (0.0, 2.0, 78.0, "-0.35s"), (22.0, -18.0, 82.0, "-0.7s")]:
        plenum_flow.extend(
            d.stream_arrow_svg((cx1 + 8.0, sy, sz), (x_end, sy, sz), out_color, delay, sw=2.6, head_size=6.5)
        )
    plenum_flow.append("  </g>")

    # External top chilled/hot water header pipes & valve
    ext_pipes = ['  <g id="external-coil-piping">']
    pipe_y = -54.0
    for px, is_supply in [(cx0 + 14.0, True), (cx1 - 12.0, False)]:
        ct = c.iso(px, pipe_y, d.z1)
        ext_pipes.append(
            f'    <g transform="translate({fmt(ct[0])},{fmt(ct[1])}) {c.mat_xy()}">'
            f'<circle cx="0" cy="0" r="8.5" fill="#64748b" stroke="#0f172a" stroke-width="1.2"/></g>'
        )
        top_z = d.z1 + (42.0 if is_supply else 32.0)
        ext_pipes.extend(c.draw_cylinder_z(px, pipe_y, d.z1, top_z, 5.2, pipe_grad, pipe_cap, "#0f172a", 1.2))
        ext_pipes.extend(c.draw_cylinder_z(px, pipe_y, d.z1 + 10.0, d.z1 + 19.0, 5.8, collar_band, None, "#0f172a", 1.0))
        p_elb, p_out = c.iso(px, pipe_y, top_z), c.iso(px, pipe_y - 26.0, top_z)
        ext_pipes.append(
            f'    <line x1="{fmt(p_elb[0])}" y1="{fmt(p_elb[1])}" x2="{fmt(p_out[0])}" y2="{fmt(p_out[1])}" stroke="#0f172a" stroke-width="11.4" stroke-linecap="round"/>'
        )
        ext_pipes.append(
            f'    <line x1="{fmt(p_elb[0])}" y1="{fmt(p_elb[1])}" x2="{fmt(p_out[0])}" y2="{fmt(p_out[1])}" stroke="{pipe_solid}" stroke-width="8.6" stroke-linecap="round"/>'
        )
        if is_cold:
            ext_pipes.append(
                f'    <line x1="{fmt(p_elb[0])}" y1="{fmt(p_elb[1] - 2.0)}" x2="{fmt(p_out[0])}" y2="{fmt(p_out[1] - 2.0)}" stroke="#bae6fd" stroke-width="2.0" stroke-linecap="round" opacity="0.75"/>'
            )
        if is_supply:
            vh, vs = c.iso(px + 9.0, pipe_y + 2.0, d.z1 + 27.0), c.iso(px, pipe_y, d.z1 + 27.0)
            ext_pipes.append(
                f'    <line x1="{fmt(vs[0])}" y1="{fmt(vs[1])}" x2="{fmt(vh[0])}" y2="{fmt(vh[1])}" stroke="#1e293b" stroke-width="3.0" stroke-linecap="round"/>'
            )
            ext_pipes.append(
                f'    <ellipse cx="{fmt(vh[0])}" cy="{fmt(vh[1])}" rx="7.0" ry="4.5" fill="{valve_color}" stroke="#0f172a" stroke-width="1.3"/>'
            )
            ext_pipes.append(
                f'    <circle cx="{fmt(vh[0])}" cy="{fmt(vh[1])}" r="2.0" fill="#f8fafc" stroke="#0f172a" stroke-width="0.8"/>'
            )
    ext_pipes.append("  </g>")

    # Condensate drain pipe stub exiting front-left lower wall on cold coil
    drain_stub = ""
    if is_cold:
        dp0 = c.iso(cx1 + 8.0, d.y1, d.z0 + 8.0)
        dp1 = c.iso(cx1 + 8.0, d.y1 + 14.0, d.z0 + 8.0)
        dp2 = c.iso(cx1 + 8.0, d.y1 + 14.0, d.z0 - 12.0)
        drain_stub = (
            '  <g id="condensate-drain-pipe">\n'
            f'    <circle cx="{fmt(dp0[0])}" cy="{fmt(dp0[1])}" r="4.8" fill="#64748b" stroke="#0f172a" stroke-width="1.1"/>\n'
            f'    <path d="M {fmt_pt(dp0)} L {fmt_pt(dp1)} L {fmt_pt(dp2)}" fill="none" stroke="#0f172a" stroke-width="7.2" stroke-linecap="round" stroke-linejoin="round"/>\n'
            f'    <path d="M {fmt_pt(dp0)} L {fmt_pt(dp1)} L {fmt_pt(dp2)}" fill="none" stroke="#cbd5e1" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/>\n'
            "  </g>"
        )

    parts = [
        d.ground_shadow(),
        d.rear_airflow(in_color),
        d.rear_duct_svg(),
        "\n".join(interior),
        "\n".join(coil),
        "\n".join(plenum_flow),
        d.cutaway_shell_svg(),
        "\n".join(ext_pipes),
    ]
    if drain_stub:
        parts.append(drain_stub)
    parts.extend([d.front_duct_svg(), d.front_airflow(out_color)])

    if is_cold:
        return wrap_svg(
            "Isometric AHU Cutaway with Animated Cooling Coil",
            "An isometric cutaway galvanized HVAC duct containing a multi-row chilled-water finned cooling coil, blue chilled-water U-bends and top headers with blue valve, stainless condensate drain pan with animated condensation drips, and cooling airflow.",
            style,
            extra_defs,
            "\n\n".join(parts),
        )
    return wrap_svg(
        "Isometric AHU Cutaway with Animated Reheat/Preheat Coil",
        "An isometric cutaway galvanized HVAC duct containing a multi-row hot-water/steam finned reheat/preheat coil, copper U-bends, top supply/return headers with red valve, thermal heat shimmer, and warming airflow.",
        style,
        extra_defs,
        "\n\n".join(parts),
    )


def _build_louver_90_keyframes(
    s: float,
    th_open: float,
    th_closed: float,
    blade_chord: float = 27.0,
    r_crank: float = 9.5,
) -> tuple[str, str, str, str, str]:
    """Build exact 3D isometric CSS keyframes for a true 90-degree (0deg <-> -90deg) louver sweep.

    Splits each blade into a sunlit top face (theta in [0, -45]) and a shaded vertical/front face
    (theta in [-45, -90]) with strictly positive matrix determinants so CSS never suffers a
    sign-flip glitch crossing the -45deg edge-on isometric sightline.
    """
    r_edge = blade_chord * 0.5

    def wu_wn(th_deg: float) -> tuple[float, float]:
        th = math.radians(th_deg)
        wu = -0.5 * math.cos(th) + 0.5 * math.sin(th)
        wn = -COS30 * (math.cos(th) + math.sin(th))
        return wu, wn

    def top_mat(th_deg: float) -> str:
        wu, wn = wu_wn(th_deg)
        sy = max(0.0, -wn)
        sk = math.degrees(math.atan(-wu))
        return f"scaleY({fmt5(sy)}) skewX({sk:.3f}deg)"

    def front_mat(th_deg: float) -> str:
        wu, wn = wu_wn(th_deg)
        sy = max(0.0, wn)
        sk = math.degrees(math.atan(wu))
        return f"scaleY({fmt5(sy)}) skewX({sk:.3f}deg)"

    def tip_screen(th_deg: float, radius: float) -> tuple[float, float]:
        rad = math.radians(th_deg)
        u, v = radius * math.cos(rad), radius * math.sin(rad)
        return (u * COS30 * s, (u * SIN30 + v) * s)

    # 15-degree increments across the 90-degree sweep keep circular edge & linkage arcs sub-pixel accurate.
    # Exact -45deg edge-on crossing occurs at 27% (closing) and 73% (opening).
    base_kfs = [
        (0.0, 0.0),
        (12.0, 0.0),
        (17.0, 1.0 / 6.0),
        (22.0, 2.0 / 6.0),
        (27.0, 3.0 / 6.0),
        (32.0, 4.0 / 6.0),
        (37.0, 5.0 / 6.0),
        (42.0, 1.0),
        (58.0, 1.0),
        (63.0, 5.0 / 6.0),
        (68.0, 4.0 / 6.0),
        (73.0, 3.0 / 6.0),
        (78.0, 2.0 / 6.0),
        (83.0, 1.0 / 6.0),
        (88.0, 0.0),
        (100.0, 0.0),
    ]

    # Insert +/-0.1% guard keyframes around 27% and 73% so visible blade faces stay 100% opaque
    # right up to the sub-pixel edge-on swap at -45deg (no semi-transparent fading mid-stroke).
    face_kfs: list[tuple[float, float]] = []
    for pct, f in base_kfs:
        if pct == 27.0:
            face_kfs.extend([(26.9, 0.5 - 0.003333), (27.0, 0.5), (27.1, 0.5 + 0.003333)])
        elif pct == 73.0:
            face_kfs.extend([(72.9, 0.5 + 0.003333), (73.0, 0.5), (73.1, 0.5 - 0.003333)])
        else:
            face_kfs.append((pct, f))

    def fmt_pct(pct: float) -> str:
        return f"{int(pct)}%" if abs(pct - round(pct)) < 1e-6 else f"{pct:.1f}%"

    top_lines: list[str] = []
    front_lines: list[str] = []
    for pct, f in face_kfs:
        th = th_open + (th_closed - th_open) * f
        top_op = 1 if th > -45.0 else 0
        front_op = 1 if th < -45.0 else 0
        top_lines.append(f"      {fmt_pct(pct)} {{ transform: {top_mat(th)}; opacity: {top_op}; }}")
        front_lines.append(f"      {fmt_pct(pct)} {{ transform: {front_mat(th)}; opacity: {front_op}; }}")

    edge_lines = []
    crank_lines = []
    link_lines = []
    cx0, cy0 = tip_screen(th_open, r_crank)
    for pct, f in base_kfs:
        th = th_open + (th_closed - th_open) * f
        ex, ey = tip_screen(th, r_edge)
        cx, cy = tip_screen(th, r_crank)
        p_str = fmt_pct(pct)
        edge_lines.append(f"      {p_str} {{ transform: translate({fmt(ex)}px, {fmt(ey)}px); }}")
        crank_lines.append(f"      {p_str} {{ transform: rotate({th:.1f}deg); }}")
        link_lines.append(f"      {p_str} {{ transform: translate({fmt(cx - cx0)}px, {fmt(cy - cy0)}px); }}")

    return (
        "\n".join(top_lines),
        "\n".join(front_lines),
        "\n".join(edge_lines),
        "\n".join(crank_lines),
        "\n".join(link_lines),
    )


def _louver_90_style(
    top_kf: str,
    front_kf: str,
    edge_kf: str,
    crank_kf: str,
    link_kf: str,
    cls_prefix: str = "",
    kf_prefix: str = "h",
) -> str:
    cp = cls_prefix
    kp = kf_prefix
    return f"""    .airflow-line {{
      stroke-dasharray: 16 26;
      animation: airFlowMove var(--flow-dur, 1.1s) linear infinite;
    }}
    .airflow-modulated {{
      animation: flowPulse var(--fan-dur, 3.6s) linear infinite;
    }}
    .{cp}louver-top {{
      transform-box: view-box;
      transform-origin: 0px 0px;
      animation: {kp}LouverTop var(--fan-dur, 3.6s) linear infinite;
    }}
    .{cp}louver-front {{
      transform-box: view-box;
      transform-origin: 0px 0px;
      animation: {kp}LouverFront var(--fan-dur, 3.6s) linear infinite;
    }}
    .{cp}louver-edge {{
      animation: {kp}LouverEdge var(--fan-dur, 3.6s) linear infinite;
    }}
    .{cp}crank-arm {{
      transform-box: view-box;
      transform-origin: 0px 0px;
      animation: {kp}CrankSwing var(--fan-dur, 3.6s) linear infinite;
    }}
    .{cp}linkage-bar {{
      animation: {kp}LinkageSlide var(--fan-dur, 3.6s) linear infinite;
    }}
    .actuator-arm {{
      transform-box: view-box;
      transform-origin: 0px 0px;
      animation: actuatorSwing var(--fan-dur, 3.6s) ease-in-out infinite;
    }}
    .led-open {{
      animation: ledOpen var(--fan-dur, 3.6s) linear infinite;
    }}
    .led-closed {{
      animation: ledClosed var(--fan-dur, 3.6s) linear infinite;
    }}
    @keyframes airFlowMove {{
      from {{ stroke-dashoffset: 42; }}
      to   {{ stroke-dashoffset: 0; }}
    }}
    @keyframes flowPulse {{
      0%, 12%, 88%, 100% {{ opacity: 1; }}
      40%, 60%           {{ opacity: 0.03; }}
    }}
    @keyframes {kp}LouverTop {{
{top_kf}
    }}
    @keyframes {kp}LouverFront {{
{front_kf}
    }}
    @keyframes {kp}LouverEdge {{
{edge_kf}
    }}
    @keyframes {kp}CrankSwing {{
{crank_kf}
    }}
    @keyframes {kp}LinkageSlide {{
{link_kf}
    }}
    @keyframes actuatorSwing {{
      0%, 12%, 88%, 100% {{ transform: rotate(-45deg); }}
      42%, 58%           {{ transform: rotate(45deg); }}
    }}
    @keyframes ledOpen {{
      0%, 25%, 75%, 100% {{ opacity: 1; }}
      33%, 67%           {{ opacity: 0.15; }}
    }}
    @keyframes ledClosed {{
      0%, 25%, 75%, 100% {{ opacity: 0.15; }}
      33%, 67%           {{ opacity: 1; }}
    }}"""


def _louver_90_defs(blade_len: float, blade_chord: float) -> str:
    hb_l = blade_len * 0.5
    hb_c = blade_chord * 0.5
    return f"""    <linearGradient id="bladeTopMetal" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#f8fafc"/>
      <stop offset="45%" stop-color="#e2e8f0"/>
      <stop offset="100%" stop-color="#94a3b8"/>
    </linearGradient>
    <linearGradient id="bladeFrontMetal" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#cbd5e1"/>
      <stop offset="50%" stop-color="#7c8ea3"/>
      <stop offset="100%" stop-color="#475569"/>
    </linearGradient>
    <linearGradient id="actuatorOrange" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fb923c"/>
      <stop offset="55%" stop-color="#ea580c"/>
      <stop offset="100%" stop-color="#9a3412"/>
    </linearGradient>
    <g id="louverTopGeom">
      <rect x="{fmt(-hb_l)}" y="{fmt(-hb_c)}" width="{fmt(blade_len)}" height="{fmt(blade_chord)}" fill="url(#bladeTopMetal)" stroke="#0f172a" stroke-width="1.35" stroke-linejoin="round"/>
      <line x1="{fmt(-hb_l + 1.0)}" y1="0" x2="{fmt(hb_l - 1.0)}" y2="0" stroke="#ffffff" stroke-width="1.4" opacity="0.82"/>
      <rect x="{fmt(-hb_l)}" y="{fmt(-hb_c)}" width="{fmt(blade_len)}" height="2.2" fill="#0f172a" opacity="0.88"/>
      <rect x="{fmt(-hb_l)}" y="{fmt(hb_c - 2.2)}" width="{fmt(blade_len)}" height="2.2" fill="#0f172a" opacity="0.88"/>
    </g>
    <g id="louverFrontGeom">
      <rect x="{fmt(-hb_l)}" y="{fmt(-hb_c)}" width="{fmt(blade_len)}" height="{fmt(blade_chord)}" fill="url(#bladeFrontMetal)" stroke="#0f172a" stroke-width="1.35" stroke-linejoin="round"/>
      <line x1="{fmt(-hb_l + 1.0)}" y1="0" x2="{fmt(hb_l - 1.0)}" y2="0" stroke="#e2e8f0" stroke-width="1.2" opacity="0.58"/>
      <line x1="{fmt(-hb_l + 1.0)}" y1="1.8" x2="{fmt(hb_l - 1.0)}" y2="1.8" stroke="#1e293b" stroke-width="1.1" opacity="0.55"/>
      <rect x="{fmt(-hb_l)}" y="{fmt(-hb_c)}" width="{fmt(blade_len)}" height="2.2" fill="#0f172a" opacity="0.90"/>
      <rect x="{fmt(-hb_l)}" y="{fmt(hb_c - 2.2)}" width="{fmt(blade_len)}" height="2.2" fill="#0f172a" opacity="0.90"/>
    </g>
    <g id="bladeCapGeom">
      <path d="M {fmt(-hb_c)},0 Q -5,-2.5 0,-2.4 Q 5,-2.5 {fmt(hb_c)},0 Q 5,2.5 0,2.4 Q -5,2.5 {fmt(-hb_c)},0 Z" fill="#cbd5e1" stroke="#0f172a" stroke-width="1.3" stroke-linejoin="round"/>
      <circle cx="0" cy="0" r="1.8" fill="#334155"/>
    </g>"""


# ==============================================================================
# 3. Louvered Damper (Animated True-90deg Parallel-Blade Modulation + Linkage)
# ==============================================================================
def build_louvered_damper_svg() -> str:
    c = IsoCanvas()
    d = StandardDuctLayout(c)
    xa, xb, y0, y1, z0, z1 = d.inner_bounds
    s = c.scale

    # True 90-degree 3D isometric louver rotation around +Y pivot axles:
    # OPEN  =   0.0deg (truly horizontal blades aligned with +X airflow, sunlit top faces visible)
    # MID   = -45.0deg (clean edge-on transition across the isometric sightline)
    # CLOSED = -90.0deg (truly vertical blades sealing wall-to-wall, shaded front faces visible)
    th_open = 0.0
    th_closed = -90.0

    dcx = -12.0
    dx0, dx1 = dcx - 15.0, dcx + 15.0
    fy0, fy1 = y0 + 1.5, y1 - 1.5
    fz0, fz1 = z0 + 1.5, z1 - 1.5
    frame_t = 5.5
    blade_len = (fy1 - frame_t) - (fy0 + frame_t)
    blade_zs = [-40.35, -13.45, 13.45, 40.35]
    blade_chord = 27.0  # Seals full 107.6u aperture height wall-to-wall when vertical (-90deg)
    r_crank = 9.5

    top_kf, front_kf, edge_kf, crank_kf, link_kf = _build_louver_90_keyframes(
        s, th_open, th_closed, blade_chord, r_crank
    )
    style = _louver_90_style(top_kf, front_kf, edge_kf, crank_kf, link_kf)
    extra_defs = d.open_duct_clip_def() + "\n" + _louver_90_defs(blade_len, blade_chord)

    interior = d.chamber_interior_base(seams=(-66.0, 56.0))
    interior.append('    <g class="airflow-group" fill="none" stroke-linecap="round">')
    for sy, sz, delay in [(-18.0, 24.0, "0s"), (0.0, 0.0, "-0.35s"), (18.0, -24.0, "-0.7s")]:
        interior.extend(
            d.stream_arrow_svg((xa + 6.0, sy, sz), (dx0 - 6.0, sy, sz), "#38bdf8", delay, sw=2.4, head_size=5.8, indent="      ")
        )
    interior.append("    </g>")
    sh = [(dx0 - 4.0, y0 + 2, z0), (dx1 + 8.0, y0 + 2, z0), (dx1 + 8.0, y1 - 2, z0), (dx0 - 4.0, y1 - 2, z0)]
    interior.append(f'    <polygon points="{c.poly_pts(sh)}" fill="#020617" opacity="0.40"/>')
    interior.append("  </g>")

    damper = ['  <g id="louvered-damper">']
    damper.extend(c.draw_box(dx0, dx1, fy0, fy0 + frame_t, fz0, fz1, "#64748b", "#475569", "#334155", "#0f172a", 1.2))
    damper.extend(c.draw_box(dx0, dx1, fy0, fy1, fz0, fz0 + frame_t, "#64748b", "#475569", "#334155", "#0f172a", 1.2))

    # Deep dark aperture backing so open passages read with strong contrast
    ap_back = [
        (dx0 + 0.5, fy0 + frame_t, fz1 - frame_t),
        (dx0 + 0.5, fy1 - frame_t, fz1 - frame_t),
        (dx0 + 0.5, fy1 - frame_t, fz0 + frame_t),
        (dx0 + 0.5, fy0 + frame_t, fz0 + frame_t),
    ]
    damper.append(f'    <polygon points="{c.poly_pts(ap_back)}" fill="#060c18" opacity="0.90"/>')

    # 4 exact-3D louver blades sweeping true 0deg (horizontal OPEN) <-> -90deg (vertical CLOSED)
    mat_blade_base = f"matrix({fmt5(-COS30 * s)} {fmt5(SIN30 * s)} {fmt5(-SIN30 * s)} {fmt5(-COS30 * s)} 0 0)"
    mat_xz = c.mat_xz()
    for idx, bz in enumerate(blade_zs):
        pc = c.iso(dcx, 0.0, bz)
        p_l = c.iso(dcx, fy0 + frame_t + 0.5, bz)
        p_r = c.iso(dcx, fy1 - frame_t - 0.5, bz)
        damper.append(f'    <g id="damper-blade-{idx + 1}">')
        damper.append(
            f'      <g transform="translate({fmt(pc[0])},{fmt(pc[1])}) {mat_blade_base}">'
            f'<g class="louver-top"><use href="#louverTopGeom"/></g>'
            f'<g class="louver-front"><use href="#louverFrontGeom"/></g></g>'
        )
        # 3D metallic leading-edge rim tracking the exact circular +chord/2 arc across 0deg <-> -90deg
        damper.append('      <g class="louver-edge">')
        damper.append(
            f'        <line x1="{fmt(p_l[0])}" y1="{fmt(p_l[1])}" x2="{fmt(p_r[0])}" y2="{fmt(p_r[1])}" '
            f'stroke="#0f172a" stroke-width="3.6" stroke-linecap="round"/>'
        )
        damper.append(
            f'        <line x1="{fmt(p_l[0])}" y1="{fmt(p_l[1])}" x2="{fmt(p_r[0])}" y2="{fmt(p_r[1])}" '
            f'stroke="#f1f5f9" stroke-width="1.5" stroke-linecap="round" opacity="0.92"/>'
        )
        damper.append("      </g>")
        # Rotating 3D airfoil end-cap on the visible back-right inner jamb wall showing exact blade angle
        damper.append(
            f'      <g transform="translate({fmt(p_l[0])},{fmt(p_l[1])}) {mat_xz}">'
            f'<g class="crank-arm"><use href="#bladeCapGeom"/></g></g>'
        )
        damper.append("    </g>")

    # Pass-through cyan airflow streaks gliding between horizontal blades when OPEN (fade out when CLOSED)
    damper.append('    <g class="airflow-group airflow-modulated" fill="none" stroke-linecap="round">')
    for sy, sz, delay in [(-22.0, 26.9, "-0.1s"), (0.0, 0.0, "-0.45s"), (22.0, -26.9, "-0.8s")]:
        p_in = c.iso(dx0 + 2.0, sy, sz)
        p_out = c.iso(dx1 + 5.0, sy, sz)
        dd = f"M {fmt_pt(p_in)} L {fmt_pt(p_out)}"
        damper.append(
            f'      <path d="{dd}" class="airflow-line" style="animation-delay:{delay}" stroke="#38bdf8" stroke-width="2.4" opacity="0.82"/>'
        )
    damper.append("    </g>")

    # Front-left jamb & top header
    damper.extend(
        c.draw_box(dx0, dx1, fy1 - frame_t, fy1, fz0, fz1, "#94a3b8", "#64748b", "#475569", "#0f172a", 1.2)
    )
    damper.extend(
        c.draw_box(dx0, dx1, fy0, fy1, fz1 - frame_t, fz1, "#cbd5e1", "#94a3b8", "#64748b", "#0f172a", 1.2)
    )

    # External animated crank arms & vertical orange linkage bar sweeping true 0deg <-> -90deg!
    dx_t0 = r_crank * math.cos(math.radians(th_open))
    dz_t0 = -r_crank * math.sin(math.radians(th_open))
    bar_top = c.iso(dcx + dx_t0, fy1 + 1.0, blade_zs[-1] + dz_t0)
    bar_bot = c.iso(dcx + dx_t0, fy1 + 1.0, blade_zs[0] + dz_t0)
    damper.append('    <g id="damper-external-linkage">')
    for bz in blade_zs:
        pr = c.iso(dcx, fy1 + 0.8, bz)
        damper.append(f'      <g transform="translate({fmt(pr[0])},{fmt(pr[1])}) {mat_xz}">')
        damper.append('        <circle cx="0" cy="0" r="3.4" fill="#cbd5e1" stroke="#0f172a" stroke-width="1.0"/>')
        damper.append('        <g class="crank-arm">')
        damper.append('          <line x1="0" y1="0" x2="9.5" y2="0" stroke="#0f172a" stroke-width="3.8" stroke-linecap="round"/>')
        damper.append('          <line x1="0" y1="0" x2="9.5" y2="0" stroke="#f8fafc" stroke-width="1.9" stroke-linecap="round"/>')
        damper.append('          <circle cx="9.5" cy="0" r="1.8" fill="#fb923c" stroke="#0f172a" stroke-width="0.7"/>')
        damper.append("        </g>")
        damper.append('        <circle cx="0" cy="0" r="1.4" fill="#0f172a"/>')
        damper.append("      </g>")
    damper.append('      <g class="linkage-bar">')
    damper.append(f'        <line x1="{fmt(bar_top[0])}" y1="{fmt(bar_top[1])}" x2="{fmt(bar_bot[0])}" y2="{fmt(bar_bot[1])}" stroke="#0f172a" stroke-width="4.2" stroke-linecap="round"/>')
    damper.append(f'        <line x1="{fmt(bar_top[0])}" y1="{fmt(bar_top[1])}" x2="{fmt(bar_bot[0])}" y2="{fmt(bar_bot[1])}" stroke="#fb923c" stroke-width="2.1" stroke-linecap="round"/>')
    for bz in blade_zs:
        pp = c.iso(dcx + dx_t0, fy1 + 1.0, bz + dz_t0)
        damper.append(f'        <circle cx="{fmt(pp[0])}" cy="{fmt(pp[1])}" r="1.7" fill="#fef08a" stroke="#0f172a" stroke-width="0.7"/>')
    damper.append("      </g>")
    damper.append("    </g>")
    damper.append("  </g>")

    # Modulated downstream airflow (fades to near-zero when blades close)
    plenum_flow = ['  <g id="plenum-airflow" class="airflow-group airflow-modulated" fill="none" stroke-linecap="round">']
    for sy, sz, x_end, delay in [(-20.0, 24.0, 74.0, "0s"), (0.0, 0.0, 78.0, "-0.35s"), (20.0, -24.0, 82.0, "-0.7s")]:
        plenum_flow.extend(
            d.stream_arrow_svg((dx1 + 8.0, sy, sz), (x_end, sy, sz), "#38bdf8", delay, sw=2.8, head_size=6.8)
        )
    plenum_flow.append("  </g>")

    # Top-mounted rotary damper actuator with bold green/red OPEN-CLOSED dial, status LEDs, and 90-deg pointer
    act = ['  <g id="damper-actuator">']
    act.extend(c.draw_box(dcx - 20.0, dcx + 20.0, -61.0, -44.0, d.z1, d.z1 + 32.0, "url(#actuatorOrange)", "#c2410c", "#9a3412", "#0f172a", 1.3))
    g_plate = [(dcx - 15.5, -43.8, d.z1 + 28.0), (dcx + 15.5, -43.8, d.z1 + 28.0), (dcx + 15.5, -43.8, d.z1 + 4.0), (dcx - 15.5, -43.8, d.z1 + 4.0)]
    act.append(f'    <polygon points="{c.poly_pts(g_plate)}" fill="#0f172a" stroke="#1e293b" stroke-width="1.0"/>')
    ac_pt = c.iso(dcx, -43.4, d.z1 + 15.5)
    act.append(f'    <g transform="translate({fmt(ac_pt[0])},{fmt(ac_pt[1])}) {mat_xz}">')
    act.append('      <circle cx="0" cy="0" r="9.6" fill="#1e293b" stroke="#64748b" stroke-width="1.0"/>')
    act.append('      <path d="M -7.0,-5.0 A 8.6,8.6 0 0 1 0,-8.6" fill="none" stroke="#22c55e" stroke-width="2.6" stroke-linecap="round"/>')
    act.append('      <path d="M 0,-8.6 A 8.6,8.6 0 0 1 7.0,-5.0" fill="none" stroke="#ef4444" stroke-width="2.6" stroke-linecap="round"/>')
    act.append('      <circle class="led-open" cx="-10.5" cy="6.2" r="2.1" fill="#22c55e" stroke="#0f172a" stroke-width="0.6"/>')
    act.append('      <circle class="led-closed" cx="10.5" cy="6.2" r="2.1" fill="#ef4444" stroke="#0f172a" stroke-width="0.6"/>')
    act.append('      <g class="actuator-arm">')
    act.append('        <line x1="0" y1="2.8" x2="0" y2="-9.6" stroke="#f8fafc" stroke-width="3.2" stroke-linecap="round"/>')
    act.append('        <circle cx="0" cy="-8.2" r="1.6" fill="#fb923c"/>')
    act.append('        <circle cx="0" cy="0" r="3.0" fill="#cbd5e1" stroke="#0f172a" stroke-width="0.9"/>')
    act.append("      </g>")
    act.append("    </g>")
    act.append("  </g>")

    body = "\n\n".join(
        [
            d.ground_shadow(),
            d.rear_airflow("#38bdf8"),
            d.rear_duct_svg(),
            "\n".join(interior),
            "\n".join(damper),
            "\n".join(plenum_flow),
            d.cutaway_shell_svg(),
            "\n".join(act),
            d.front_duct_svg(),
            f'  <g class="airflow-modulated">\n{d.front_airflow("#38bdf8")}\n  </g>',
        ]
    )

    return wrap_svg(
        "Isometric AHU Cutaway with Animated Louvered Damper",
        "An isometric cutaway galvanized HVAC duct with a 4-blade parallel airfoil louvered damper rotating a full 90 degrees between horizontal open and vertical closed positions, external animated crank linkage, top-mounted rotary actuator with OPEN/CLOSED indicator LEDs, and synchronized airflow modulation.",
        style,
        extra_defs,
        body,
    )


# ==============================================================================
# 4a, 4b, 4c. Y Duct Splitters (3 Grid-Connectable Isometric Layouts)
# ==============================================================================
def _splitter_cross_break(
    c: IsoCanvas, p00, p10, p11, p01, light: str = "#f8fafc", dark: str = "#94a3b8", op1: float = 0.5, op2: float = 0.6
) -> list[str]:
    s00, s10, s11, s01 = c.iso(*p00), c.iso(*p10), c.iso(*p11), c.iso(*p01)
    return [
        f'    <line x1="{fmt(s00[0])}" y1="{fmt(s00[1])}" x2="{fmt(s11[0])}" y2="{fmt(s11[1])}" stroke="{dark}" stroke-width="0.9" opacity="{op1}"/>',
        f'    <line x1="{fmt(s10[0])}" y1="{fmt(s10[1])}" x2="{fmt(s01[0])}" y2="{fmt(s01[1])}" stroke="{light}" stroke-width="0.9" opacity="{op2}"/>',
    ]


def _draw_flange_z(
    c: IsoCanvas, x0: float, x1: float, y0: float, y1: float, z_pos: float, thick: float = 7.0, pad: float = 8.0
) -> str:
    fx0, fx1 = x0 - pad, x1 + pad
    fy0, fy1 = y0 - pad, y1 + pad
    fz0, fz1 = z_pos - thick / 2.0, z_pos + thick / 2.0
    top, fl, fr = c.box_faces(fx0, fx1, fy0, fy1, fz0, fz1)
    lines = [
        f'    <polygon points="{c.poly_pts(top)}" fill="url(#flangeTop)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
        f'    <polygon points="{c.poly_pts(fl)}" fill="url(#flangeSide)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
        f'    <polygon points="{c.poly_pts(fr)}" fill="url(#flangeFront)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
    ]
    xm, ym = (fx0 + fx1) * 0.5, (fy0 + fy1) * 0.5
    for bx in (fx0 + 12.0, xm, fx1 - 12.0):
        sp = c.iso(bx, fy1, z_pos)
        lines.append(f'    <circle cx="{fmt(sp[0])}" cy="{fmt(sp[1])}" r="1.9" fill="#e2e8f0" stroke="#1e293b" stroke-width="0.8"/>')
    for by in (fy0 + 12.0, ym, fy1 - 12.0):
        sp = c.iso(fx1, by, z_pos)
        lines.append(f'    <circle cx="{fmt(sp[0])}" cy="{fmt(sp[1])}" r="1.9" fill="#cbd5e1" stroke="#1e293b" stroke-width="0.8"/>')
    return "\n".join(lines)


def _draw_flange_z_open(
    c: IsoCanvas, x0: float, x1: float, y0: float, y1: float, z_pos: float, clip_id: str, thick: float = 7.0, pad: float = 8.0
) -> str:
    """Bolted horizontal flange with an open rectangular top duct aperture looking down (-Z)."""
    fx0, fx1 = x0 - pad, x1 + pad
    fy0, fy1 = y0 - pad, y1 + pad
    fz0, fz1 = z_pos - thick / 2.0, z_pos + thick / 2.0
    top, fl, fr = c.box_faces(fx0, fx1, fy0, fy1, fz0, fz1)
    lines = [
        f'    <polygon points="{c.poly_pts(fl)}" fill="url(#flangeSide)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
        f'    <polygon points="{c.poly_pts(fr)}" fill="url(#flangeFront)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
        f'    <polygon points="{c.poly_pts(top)}" fill="url(#flangeTop)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
    ]
    ix0, ix1 = x0 + 4.0, x1 - 4.0
    iy0, iy1 = y0 + 4.0, y1 - 4.0
    inner_rect = [(ix0, iy0, fz1), (ix1, iy0, fz1), (ix1, iy1, fz1), (ix0, iy1, fz1)]
    lines.append(
        f'    <polygon points="{c.poly_pts(inner_rect)}" fill="url(#ductInterior)" stroke="#0f172a" stroke-width="1.5" stroke-linejoin="round"/>'
    )
    depth = 72.0
    inner_back_y = [(ix0, iy0, fz1), (ix1, iy0, fz1), (ix1, iy0, fz1 - depth), (ix0, iy0, fz1 - depth)]
    inner_back_x = [(ix0, iy0, fz1), (ix0, iy1, fz1), (ix0, iy1, fz1 - depth), (ix0, iy0, fz1 - depth)]
    ps1, ps2 = c.iso(ix0, iy0, fz1), c.iso(ix0, iy0, fz1 - depth)
    lines.append(f'    <g clip-path="url(#{clip_id})">')
    lines.append(f'      <polygon points="{c.poly_pts(inner_back_x)}" fill="#334155" opacity="0.85"/>')
    lines.append(f'      <polygon points="{c.poly_pts(inner_back_y)}" fill="#1e293b" opacity="0.92"/>')
    lines.append(
        f'      <line x1="{fmt(ps1[0])}" y1="{fmt(ps1[1])}" x2="{fmt(ps2[0])}" y2="{fmt(ps2[1])}" stroke="#475569" stroke-width="1.2"/>'
    )
    lines.append("    </g>")
    xm, ym = (fx0 + fx1) * 0.5, (fy0 + fy1) * 0.5
    bolts = [
        (fx0 + 5.0, fy0 + 5.0, fz1),
        (xm, fy0 + 5.0, fz1),
        (fx1 - 5.0, fy0 + 5.0, fz1),
        (fx1 - 5.0, ym, fz1),
        (fx1 - 5.0, fy1 - 5.0, fz1),
        (xm, fy1 - 5.0, fz1),
        (fx0 + 5.0, fy1 - 5.0, fz1),
        (fx0 + 5.0, ym, fz1),
    ]
    for b in bolts:
        sp = c.iso(*b)
        lines.append(
            f'    <ellipse cx="{fmt(sp[0])}" cy="{fmt(sp[1])}" rx="2.3" ry="1.4" fill="#f1f5f9" stroke="#1e293b" stroke-width="0.9"/>'
        )
    return "\n".join(lines)


def _draw_flange_y(
    c: IsoCanvas, x0: float, x1: float, y_pos: float, z0: float, z1: float, thick: float = 7.0, pad: float = 8.0
) -> str:
    fx0, fx1 = x0 - pad, x1 + pad
    fy0, fy1 = y_pos - thick / 2.0, y_pos + thick / 2.0
    fz0, fz1 = z0 - pad, z1 + pad
    top, fl, fr = c.box_faces(fx0, fx1, fy0, fy1, fz0, fz1)
    lines = [
        f'    <polygon points="{c.poly_pts(top)}" fill="url(#flangeTop)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
        f'    <polygon points="{c.poly_pts(fr)}" fill="url(#flangeFront)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
        f'    <polygon points="{c.poly_pts(fl)}" fill="url(#flangeSide)" stroke="#1e293b" stroke-width="1.4" stroke-linejoin="round"/>',
    ]
    for bx in (x0 * 0.75, 0.0, x1 * 0.75):
        sp = c.iso(bx, y_pos, fz1)
        lines.append(
            f'    <ellipse cx="{fmt(sp[0])}" cy="{fmt(sp[1])}" rx="2.3" ry="1.4" fill="#f1f5f9" stroke="#1e293b" stroke-width="0.8"/>'
        )
    for bz in (z0 * 0.72, 0.0, z1 * 0.72):
        sp = c.iso(fx1, y_pos, bz)
        lines.append(
            f'    <circle cx="{fmt(sp[0])}" cy="{fmt(sp[1])}" r="1.9" fill="#cbd5e1" stroke="#1e293b" stroke-width="0.8"/>'
        )
    return "\n".join(lines)


def _draw_flange_y_open(
    c: IsoCanvas, x0: float, x1: float, y_pos: float, z0: float, z1: float, clip_id: str, thick: float = 7.0, pad: float = 8.0
) -> str:
    fx0, fx1 = x0 - pad, x1 + pad
    fy0, fy1 = y_pos - thick / 2.0, y_pos + thick / 2.0
    fz0, fz1 = z0 - pad, z1 + pad
    top, fl, fr = c.box_faces(fx0, fx1, fy0, fy1, fz0, fz1)
    lines = [
        f'    <polygon points="{c.poly_pts(top)}" fill="url(#flangeTop)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
        f'    <polygon points="{c.poly_pts(fr)}" fill="url(#flangeFront)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
        f'    <polygon points="{c.poly_pts(fl)}" fill="url(#flangeSide)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
    ]
    ix0, ix1 = x0 + 4.0, x1 - 4.0
    iz0, iz1 = z0 + 4.0, z1 - 4.0
    inner_rect = [(ix0, fy1, iz1), (ix1, fy1, iz1), (ix1, fy1, iz0), (ix0, fy1, iz0)]
    lines.append(f'    <polygon points="{c.poly_pts(inner_rect)}" fill="url(#ductInterior)" stroke="#0f172a" stroke-width="1.5" stroke-linejoin="round"/>')
    depth = 72.0
    inner_floor = [(ix0, fy1, iz0), (ix1, fy1, iz0), (ix1, fy1 - depth, iz0), (ix0, fy1 - depth, iz0)]
    inner_back = [(ix0, fy1, iz1), (ix0, fy1, iz0), (ix0, fy1 - depth, iz0), (ix0, fy1 - depth, iz1)]
    ps1, ps2 = c.iso(ix0, fy1, iz0), c.iso(ix0, fy1 - depth, iz0)
    lines.append(f'    <g clip-path="url(#{clip_id})">')
    lines.append(f'      <polygon points="{c.poly_pts(inner_floor)}" fill="#334155" opacity="0.85"/>')
    lines.append(f'      <polygon points="{c.poly_pts(inner_back)}" fill="#1e293b" opacity="0.92"/>')
    lines.append(f'      <line x1="{fmt(ps1[0])}" y1="{fmt(ps1[1])}" x2="{fmt(ps2[0])}" y2="{fmt(ps2[1])}" stroke="#475569" stroke-width="1.2"/>')
    lines.append("    </g>")
    xm, zm = (fx0 + fx1) * 0.5, (fz0 + fz1) * 0.5
    bolts = [
        (fx0 + 5, fy1, fz1 - 5), (xm, fy1, fz1 - 5), (fx1 - 5, fy1, fz1 - 5),
        (fx1 - 5, fy1, zm), (fx1 - 5, fy1, fz0 + 5), (xm, fy1, fz0 + 5),
        (fx0 + 5, fy1, fz0 + 5), (fx0 + 5, fy1, zm),
    ]
    for b in bolts:
        sp = c.iso(*b)
        lines.append(f'    <circle cx="{fmt(sp[0])}" cy="{fmt(sp[1])}" r="2.1" fill="#e2e8f0" stroke="#1e293b" stroke-width="0.9"/>')
    return "\n".join(lines)


def build_y_splitter_vertical_svg() -> str:
    """Option 1: Straight-through (+X, down-right) + vertical drop (-Z, straight down)."""
    c = IsoCanvas()
    w = STD_DUCT_HALF
    y0, y1 = -w, w
    z0, z1 = -w, w
    x_rear, x_front = STD_DUCT_X_REAR, STD_DUCT_X_FRONT
    x_wye0 = -114.0
    dx0, dx1 = -w, w
    z_bot = -162.0
    z_knee = z0 - 40.0

    d = StandardDuctLayout(c, duct_x_rear=x_rear, cham_x0=x_wye0, cham_x1=dx1, duct_x_front=x_front, duct_y0=y0, duct_y1=y1, duct_z0=z0, duct_z1=z1)
    extra_defs = d.open_duct_clip_def()

    zg = z_bot - 12.0
    sh = [(dx0 - 14, y0 - 14, zg), (dx1 + 14, y0 - 14, zg), (dx1 + 14, y1 + 14, zg), (dx0 - 14, y1 + 14, zg)]
    shadow = f'  <polygon points="{c.poly_pts(sh)}" fill="#0f172a" opacity="0.16" filter="url(#softShadow)"/>'

    rear_arrow = (
        '  <g id="rear-airflow-indicators" class="airflow-group" fill="none" stroke-linecap="round">\n'
        + "\n".join(d.stream_arrow_svg((x_rear - 54, 0, (z0 + z1) * 0.5), (x_rear - 8, 0, (z0 + z1) * 0.5), "#38bdf8", animated=False, sw=2.6, head_size=7.0))
        + "\n  </g>"
    )
    # Upward (+Z) intake arrow entering underneath the bottom flange (arrowhead clears lowest flange corner)
    down_arrow = (
        '  <g id="down-airflow-indicators" class="airflow-group" fill="none" stroke-linecap="round">\n'
        + "\n".join(d.stream_arrow_svg(((dx0 + dx1) * 0.5, 0, -298.0), ((dx0 + dx1) * 0.5, 0, -246.0), "#38bdf8", animated=False, sw=2.8, head_size=7.5))
        + "\n  </g>"
    )

    drop = ['  <g id="vertical-drop-branch">']
    drop.append(_draw_flange_z(c, dx0, dx1, y0, y1, z_bot))
    v_fl = [(x_wye0, y1, z0), (dx1, y1, z0), (dx1, y1, z_bot + 3.5), (dx0, y1, z_bot + 3.5), (dx0, y1, z_knee)]
    v_fr = [(dx1, y0, z0), (dx1, y1, z0), (dx1, y1, z_bot + 3.5), (dx1, y0, z_bot + 3.5)]
    drop.append(f'    <polygon points="{c.poly_pts(v_fr)}" fill="url(#flangeFront)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>')
    drop.append(f'    <polygon points="{c.poly_pts(v_fl)}" fill="url(#ductSide)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>')
    pk1, pk2 = c.iso(dx0, y1, z_knee), c.iso(dx1, y1, z_knee)
    drop.append(f'    <line x1="{fmt(pk1[0])}" y1="{fmt(pk1[1])}" x2="{fmt(pk2[0])}" y2="{fmt(pk2[1])}" stroke="#64748b" stroke-width="1.1" opacity="0.75"/>')
    drop.extend(_splitter_cross_break(c, (dx0 + 2, y1, z_knee - 2), (dx1 - 2, y1, z_knee - 2), (dx1 - 2, y1, z_bot + 6), (dx0 + 2, y1, z_bot + 6), "#e2e8f0", "#64748b"))
    drop.extend(_splitter_cross_break(c, (dx1, y0 + 2, z0 - 2), (dx1, y1 - 2, z0 - 2), (dx1, y1 - 2, z_bot + 6), (dx1, y0 + 2, z_bot + 6), "#94a3b8", "#334155", 0.35, 0.35))
    drop.append("  </g>")

    trunk = ['  <g id="main-horizontal-trunk">']
    trunk.append(d.flange_svg(x_rear, 7.0, 8.0, False))
    trunk.append(d.duct_section_svg(x_rear + 3.5, x_wye0))
    trunk.append(d.flange_svg(x_wye0, 6.0, 6.0, False))
    top_j, fl_j, _ = c.box_faces(x_wye0 + 3.0, dx1, y0, y1, z0, z1)
    trunk.append(f'    <polygon points="{c.poly_pts(top_j)}" fill="url(#ductTop)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>')
    trunk.append(f'    <polygon points="{c.poly_pts(fl_j)}" fill="url(#ductSide)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>')
    pv1, pv2 = c.iso(x_wye0 + 20, y1, z0 + 20), c.iso(dx1 - 14, y1, z0 + 62)
    trunk.append(f'    <line x1="{fmt(pv1[0])}" y1="{fmt(pv1[1])}" x2="{fmt(pv2[0])}" y2="{fmt(pv2[1])}" stroke="#475569" stroke-width="1.2" stroke-dasharray="4 3" opacity="0.7"/>')
    q_x, q_z = (x_wye0 + dx1) * 0.5 + 10.0, (z0 + z1) * 0.5 - 6.0
    qc = c.iso(q_x, y1 + 1.0, q_z)
    trunk.append(f'    <g transform="translate({fmt(qc[0])},{fmt(qc[1])}) {c.mat_xz()}">')
    trunk.append('      <circle cx="0" cy="0" r="13.5" fill="#64748b" stroke="#1e293b" stroke-width="1.3"/>')
    trunk.append('      <path d="M -8,0 A 8,8 0 0 1 8,0" fill="none" stroke="#e2e8f0" stroke-width="1.3" stroke-dasharray="2 2"/>')
    trunk.append('      <circle cx="0" cy="0" r="3.8" fill="#cbd5e1" stroke="#1e293b" stroke-width="1.1"/>')
    trunk.append("    </g>")
    h1, h2 = c.iso(q_x, y1 + 3.5, q_z), c.iso(q_x + 18.0, y1 + 5.0, q_z + 10.0)
    trunk.append(f'    <line x1="{fmt(h1[0])}" y1="{fmt(h1[1])}" x2="{fmt(h2[0])}" y2="{fmt(h2[1])}" stroke="#1e293b" stroke-width="4.4" stroke-linecap="round"/>')
    trunk.append(f'    <line x1="{fmt(h1[0])}" y1="{fmt(h1[1])}" x2="{fmt(h2[0])}" y2="{fmt(h2[1])}" stroke="#ef4444" stroke-width="2.5" stroke-linecap="round"/>')
    trunk.append(d.flange_svg(dx1 + 3.0, 6.0, 6.0, False))
    trunk.append(d.duct_section_svg(dx1 + 6.0, x_front - 3.5))
    trunk.append(d.flange_svg(x_front, 7.0, 8.0, True))
    trunk.append("  </g>")

    front_arrow = (
        '  <g id="airflow-indicators" class="airflow-group" fill="none" stroke-linecap="round">\n'
        + "\n".join(d.stream_arrow_svg((x_front - 4, 0, (z0 + z1) * 0.5), (x_front + 54, 0, (z0 + z1) * 0.5), "#38bdf8", animated=False, sw=2.8, head_size=7.5))
        + "\n  </g>"
    )

    body = "\n\n".join([shadow, rear_arrow, down_arrow, "\n".join(drop), "\n".join(trunk), front_arrow])
    return wrap_svg(
        "Isometric Galvanized HVAC Y Duct Splitter (Right + Down)",
        "An isometric galvanized rectangular HVAC Y duct splitter continuing straight along the +X duct axis with a 45-degree wye vertical drop branch (+Z flow) terminating in a bolted bottom flange.",
        "",
        extra_defs,
        body,
    )


def build_y_splitter_horizontal_svg() -> str:
    """Option 2: Straight-through (+X, down-right) + horizontal 90-deg branch (+Y, down-left)."""
    c = IsoCanvas()
    w = STD_DUCT_HALF
    y0, y1 = -w, w
    z0, z1 = -w, w
    x_rear, x_front = STD_DUCT_X_REAR, STD_DUCT_X_FRONT
    x_wye0 = -114.0
    bx0, bx1 = -w, w
    y_br_end = STD_DUCT_X_FRONT

    d = StandardDuctLayout(c, duct_x_rear=x_rear, cham_x0=x_wye0, cham_x1=bx1, duct_x_front=x_front, duct_y0=y0, duct_y1=y1, duct_z0=z0, duct_z1=z1)
    iy_end = y_br_end + 3.5
    clip_y_rect = [(bx0 + 4, iy_end, z1 - 4), (bx1 - 4, iy_end, z1 - 4), (bx1 - 4, iy_end, z0 + 4), (bx0 + 4, iy_end, z0 + 4)]
    extra_defs = (
        d.open_duct_clip_def()
        + '\n    <clipPath id="openBranchYClip">\n'
        + f'      <polygon points="{c.poly_pts(clip_y_rect)}"/>\n'
        + "    </clipPath>"
    )

    zg = z0 - 16.0
    sh = [
        (x_rear - 10, y0 - 10, zg), (x_front + 12, y0 - 10, zg), (x_front + 12, y1 + 10, zg),
        (bx1 + 10, y1 + 10, zg), (bx1 + 10, y_br_end + 12, zg), (bx0 - 12, y_br_end + 12, zg),
        (bx0 - 12, y1 + 10, zg), (x_rear - 10, y1 + 10, zg),
    ]
    shadow = f'  <polygon points="{c.poly_pts(sh)}" fill="#0f172a" opacity="0.14" filter="url(#softShadow)"/>'

    rear_arrow = (
        '  <g id="rear-airflow-indicators" class="airflow-group" fill="none" stroke-linecap="round">\n'
        + "\n".join(d.stream_arrow_svg((x_rear - 54, 0, 0), (x_rear - 8, 0, 0), "#38bdf8", animated=False, sw=2.6, head_size=7.0))
        + "\n  </g>"
    )

    body_g = ['  <g id="wye-horizontal-body">']
    body_g.append(d.flange_svg(x_rear, 7.0, 8.0, False))
    body_g.append(d.duct_section_svg(x_rear + 3.5, x_wye0))
    body_g.append(d.flange_svg(x_wye0, 6.0, 6.0, False))
    body_g.append(d.duct_section_svg(bx1, x_front - 3.5))

    y_side_r = [(bx1, y1, z1), (bx1, y_br_end - 3.5, z1), (bx1, y_br_end - 3.5, z0), (bx1, y1, z0)]
    body_g.append(f'    <polygon points="{c.poly_pts(y_side_r)}" fill="url(#flangeFront)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>')
    body_g.extend(_splitter_cross_break(c, (bx1, y1 + 3, z1 - 3), (bx1, y_br_end - 6, z1 - 3), (bx1, y_br_end - 6, z0 + 3), (bx1, y1 + 3, z0 + 3), "#94a3b8", "#334155", 0.35, 0.35))

    y_knee = y1 + 42.0
    wye_cheek = [(x_wye0 + 3.0, y1, z1), (bx0, y_knee, z1), (bx0, y_knee, z0), (x_wye0 + 3.0, y1, z0)]
    body_g.append(f'    <polygon points="{c.poly_pts(wye_cheek)}" fill="url(#ductSide)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>')

    wye_top = [
        (x_wye0 + 3.0, y0, z1), (bx1, y0, z1), (bx1, y_br_end - 3.5, z1),
        (bx0, y_br_end - 3.5, z1), (bx0, y_knee, z1), (x_wye0 + 3.0, y1, z1),
    ]
    body_g.append(f'    <polygon points="{c.poly_pts(wye_top)}" fill="url(#ductTop)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>')
    body_g.extend(_splitter_cross_break(c, (bx0 + 3, y_knee + 2, z1), (bx1 - 3, y_knee + 2, z1), (bx1 - 3, y_br_end - 6, z1), (bx0 + 3, y_br_end - 6, z1)))
    p_s1, p_s2 = c.iso(bx0, y_knee, z1), c.iso(bx1, y1, z1)
    body_g.append(f'    <line x1="{fmt(p_s1[0])}" y1="{fmt(p_s1[1])}" x2="{fmt(p_s2[0])}" y2="{fmt(p_s2[1])}" stroke="#64748b" stroke-width="1.1" opacity="0.7"/>')

    qd_c = c.iso((x_wye0 + bx1) * 0.5 + 10.0, 4.0, z1 + 1.0)
    body_g.append(f'    <g transform="translate({fmt(qd_c[0])},{fmt(qd_c[1])}) {c.mat_xy()}">')
    body_g.append('      <circle cx="0" cy="0" r="14.0" fill="#64748b" stroke="#1e293b" stroke-width="1.3"/>')
    body_g.append('      <path d="M -9,0 A 9,9 0 0 1 9,0" fill="none" stroke="#e2e8f0" stroke-width="1.4" stroke-dasharray="2 2"/>')
    body_g.append('      <circle cx="0" cy="0" r="4.0" fill="#cbd5e1" stroke="#1e293b" stroke-width="1.1"/>')
    body_g.append("    </g>")
    h1, h2 = c.iso((x_wye0 + bx1) * 0.5 + 10.0, 4.0, z1 + 4.0), c.iso((x_wye0 + bx1) * 0.5 + 26.0, 14.0, z1 + 14.0)
    body_g.append(f'    <line x1="{fmt(h1[0])}" y1="{fmt(h1[1])}" x2="{fmt(h2[0])}" y2="{fmt(h2[1])}" stroke="#1e293b" stroke-width="4.4" stroke-linecap="round"/>')
    body_g.append(f'    <line x1="{fmt(h1[0])}" y1="{fmt(h1[1])}" x2="{fmt(h2[0])}" y2="{fmt(h2[1])}" stroke="#ef4444" stroke-width="2.5" stroke-linecap="round"/>')

    body_g.append(d.flange_svg(x_front, 7.0, 8.0, True))
    body_g.append(_draw_flange_y_open(c, bx0, bx1, y_br_end, z0, z1, "openBranchYClip"))
    body_g.append("  </g>")

    arrows = ['  <g id="airflow-indicators" class="airflow-group" fill="none" stroke-linecap="round">']
    arrows.extend(d.stream_arrow_svg((x_front - 4, 0, 0), (x_front + 54, 0, 0), "#38bdf8", animated=False, sw=2.8, head_size=7.5))
    arrows.extend(d.stream_arrow_svg(((bx0 + bx1) * 0.5, y_br_end - 4, 0), ((bx0 + bx1) * 0.5, y_br_end + 54, 0), "#38bdf8", animated=False, sw=2.8, head_size=7.5))
    arrows.append("  </g>")

    body = "\n\n".join([shadow, rear_arrow, "\n".join(body_g), "\n".join(arrows)])
    return wrap_svg(
        "Isometric Galvanized HVAC Dual Duct Splitter",
        "An isometric galvanized rectangular HVAC dual duct splitter continuing straight along +X with a 90-degree horizontal wye branch along +Y on the same isometric plane.",
        "",
        extra_defs,
        body,
    )


# ==============================================================================
# 5. Fan Wall (2x2 Multi-Fan Array, Animated)
# ==============================================================================
def build_fan_wall_svg() -> str:
    c = IsoCanvas()
    d = StandardDuctLayout(c)
    xa, xb, y0, y1, z0, z1 = d.inner_bounds

    style = """    .fan-spin {
      transform-box: view-box;
      transform-origin: 0px 0px;
      animation: fanWallSpin var(--fan-dur, 1.3s) linear infinite;
    }
    .airflow-line {
      stroke-dasharray: 16 26;
      animation: airFlowMove var(--flow-dur, 1.1s) linear infinite;
    }
    @keyframes fanWallSpin {
      from { transform: rotate(0deg); }
      to   { transform: rotate(360deg); }
    }
    @keyframes airFlowMove {
      from { stroke-dashoffset: 42; }
      to   { stroke-dashoffset: 0; }
    }"""

    r_in, r_out = 8.4, 21.2
    n_blades = 9
    blade_parts = []
    for i in range(n_blades):
        a0 = (i * 360.0 / n_blades) * math.pi / 180.0
        a_mid = a0 - 10.0 * math.pi / 180.0
        a_out = a0 - 24.0 * math.pi / 180.0
        th = 9.5 * math.pi / 180.0
        rm = (r_in + r_out) * 0.52
        p0 = (r_in * math.cos(a0), r_in * math.sin(a0))
        pm1 = (rm * math.cos(a_mid), rm * math.sin(a_mid))
        p1 = (r_out * math.cos(a_out), r_out * math.sin(a_out))
        p1b = (r_out * math.cos(a_out + th), r_out * math.sin(a_out + th))
        pm2 = (rm * math.cos(a_mid + th * 1.05), rm * math.sin(a_mid + th * 1.05))
        p0b = (r_in * math.cos(a0 + th * 0.9), r_in * math.sin(a0 + th * 0.9))
        blade_parts.append(
            f"M {fmt(p0[0])},{fmt(p0[1])} Q {fmt(pm1[0])},{fmt(pm1[1])} {fmt(p1[0])},{fmt(p1[1])} "
            f"L {fmt(p1b[0])},{fmt(p1b[1])} Q {fmt(pm2[0])},{fmt(pm2[1])} {fmt(p0b[0])},{fmt(p0b[1])} Z"
        )
    extra_defs = d.open_duct_clip_def() + f'\n    <path id="cellFanBlades" d="{" ".join(blade_parts)}"/>'

    # Fan Wall positioned cleanly at x in [-60, -14] so ALL 4 cells & discharge arrows are 100% unobstructed!
    wx0, wx1 = -60.0, -14.0
    fy0, fy1 = y0 + 2.0, y1 - 2.0
    fz0, fz1 = z0 + 2.0, z1 - 2.0
    mat_yz = c.mat_yz()

    interior = d.chamber_interior_base(seams=(-80.0, 56.0))
    interior.append('    <g class="airflow-group" fill="none" stroke-linecap="round">')
    for sy, sz, delay in [(-24.0, 22.0, "0s"), (24.0, -20.0, "-0.45s")]:
        interior.extend(
            d.stream_arrow_svg((xa + 6.0, sy, sz), (wx0 - 6.0, sy, sz), "#38bdf8", delay, sw=2.2, head_size=5.5, indent="      ")
        )
    interior.append("    </g>")
    sh = [(wx0 - 6.0, y0 + 2, z0), (wx1 + 16.0, y0 + 2, z0), (wx1 + 16.0, y1 - 2, z0), (wx0 - 6.0, y1 - 2, z0)]
    interior.append(f'    <polygon points="{c.poly_pts(sh)}" fill="#020617" opacity="0.40"/>')
    interior.append("  </g>")

    fw = ['  <g id="fan-wall-array">']
    fw.extend(c.draw_box(wx0, wx1, fy0, fy1, fz0, fz1, "#527ca3", "#2c4e6e", "url(#bulkheadFace)", "#0f172a", 1.5))

    m_v1, m_v2 = c.iso(wx1, 0.0, fz1), c.iso(wx1, 0.0, fz0)
    m_h1, m_h2 = c.iso(wx1, fy0, 0.0), c.iso(wx1, fy1, 0.0)
    fw.append(f'    <line x1="{fmt(m_v1[0])}" y1="{fmt(m_v1[1])}" x2="{fmt(m_v2[0])}" y2="{fmt(m_v2[1])}" stroke="#0f172a" stroke-width="3.2"/>')
    fw.append(f'    <line x1="{fmt(m_v1[0])}" y1="{fmt(m_v1[1])}" x2="{fmt(m_v2[0])}" y2="{fmt(m_v2[1])}" stroke="#6b9cc9" stroke-width="1.2"/>')
    fw.append(f'    <line x1="{fmt(m_h1[0])}" y1="{fmt(m_h1[1])}" x2="{fmt(m_h2[0])}" y2="{fmt(m_h2[1])}" stroke="#0f172a" stroke-width="3.2"/>')
    fw.append(f'    <line x1="{fmt(m_h1[0])}" y1="{fmt(m_h1[1])}" x2="{fmt(m_h2[0])}" y2="{fmt(m_h2[1])}" stroke="#6b9cc9" stroke-width="1.2"/>')

    cells = [
        (-29.0, -29.0, "0s"),
        (-29.0, +29.0, "-0.3s"),
        (+29.0, -29.0, "-0.6s"),
        (+29.0, +29.0, "-0.9s"),
    ]
    for idx, (cy, cz, delay) in enumerate(cells):
        fw.append(f'    <g id="fan-cell-{idx + 1}">')
        cell_r = 25.0
        bezel = [
            (wx1 + 0.3, cy - cell_r, cz + cell_r),
            (wx1 + 0.3, cy + cell_r, cz + cell_r),
            (wx1 + 0.3, cy + cell_r, cz - cell_r),
            (wx1 + 0.3, cy - cell_r, cz - cell_r),
        ]
        fw.append(f'      <polygon points="{c.poly_pts(bezel)}" fill="#1e293b" stroke="#0f172a" stroke-width="1.1"/>')
        p_back = c.iso(wx1 + 1.0, cy, cz)
        fw.append(
            f'      <g transform="translate({fmt(p_back[0])},{fmt(p_back[1])}) {mat_yz}">'
            f'<circle cx="0" cy="0" r="23.2" fill="#090e1a" stroke="#475569" stroke-width="2.0"/></g>'
        )
        for dx_s, fill, sw in [(3.0, "#475569", "0.7"), (6.5, "#7b93b1", "0.7"), (10.0, "#b9c9dd", "0.8"), (13.5, "#e2e8f0", "1.0")]:
            ps = c.iso(wx1 + dx_s, cy, cz)
            fw.append(
                f'      <g transform="translate({fmt(ps[0])},{fmt(ps[1])}) {mat_yz}">'
                f'<g class="fan-spin" style="animation-delay:{delay}" fill="{fill}" stroke="#1e293b" stroke-width="{sw}">'
                f'<use href="#cellFanBlades"/>'
                f'<circle cx="0" cy="0" r="8.6" fill="url(#hubPlateGrad)" stroke="#0f172a" stroke-width="1.0"/>'
                f'<circle cx="4.0" cy="0" r="1.3" fill="#e2e8f0"/>'
                f"</g></g>"
            )
        p_fr = c.iso(wx1 + 15.0, cy, cz)
        fw.append(
            f'      <g transform="translate({fmt(p_fr[0])},{fmt(p_fr[1])}) {mat_yz}">'
            f'<circle cx="0" cy="0" r="21.8" fill="none" stroke="#cbd5e1" stroke-width="2.2" opacity="0.9"/>'
            f'<circle cx="0" cy="0" r="22.8" fill="none" stroke="#1e293b" stroke-width="1.0"/>'
            f"</g>"
        )
        for by_off, bz_off in [(-21.5, 21.5), (21.5, 21.5), (21.5, -21.5), (-21.5, -21.5)]:
            pb = c.iso(wx1 + 0.6, cy + by_off, cz + bz_off)
            fw.append(f'      <circle cx="{fmt(pb[0])}" cy="{fmt(pb[1])}" r="1.2" fill="#cbd5e1" stroke="#0f172a" stroke-width="0.6"/>')
        fw.append("    </g>")
    fw.append("  </g>")

    # 4 parallel animated discharge airflow streams with all 4 arrowheads clearly visible inside cutaway!
    plenum_flow = ['  <g id="plenum-airflow" class="airflow-group" fill="none" stroke-linecap="round">']
    for cy, cz, delay in cells:
        x_end = 62.0 if cy < 0 else 74.0
        plenum_flow.extend(
            d.stream_arrow_svg((wx1 + 24.0, cy, cz), (x_end, cy, cz), "#38bdf8", delay, sw=2.4, head_size=6.2)
        )
    plenum_flow.append("  </g>")

    vfd = ['  <g id="fan-wall-vfd">']
    vfd.extend(c.draw_box(wx0 + 4.0, wx1 - 2.0, -62.0, -48.0, d.z1, d.z1 + 20.0, "#64748b", "#475569", "#334155", "#0f172a", 1.2))
    led = c.iso((wx0 + wx1) * 0.5, -47.6, d.z1 + 12.0)
    vfd.append(f'    <circle cx="{fmt(led[0])}" cy="{fmt(led[1])}" r="2.2" fill="#22c55e" stroke="#0f172a" stroke-width="0.7"/>')
    vfd.append("  </g>")

    body = "\n\n".join(
        [
            d.ground_shadow(),
            d.rear_airflow("#38bdf8"),
            d.rear_duct_svg(),
            "\n".join(interior),
            "\n".join(fw),
            "\n".join(plenum_flow),
            d.cutaway_shell_svg(),
            "\n".join(vfd),
            d.front_duct_svg(),
            d.front_airflow("#38bdf8"),
        ]
    )

    return wrap_svg(
        "Isometric AHU Cutaway with Animated 2x2 Fan Wall Array",
        "An isometric cutaway galvanized HVAC air handler chamber containing a modular 2x2 EC fan wall array with four synchronized spinning 3D backward-curved impellers and parallel discharge airflow.",
        style,
        extra_defs,
        body,
    )


# ==============================================================================
# 6 & 7. High Static Pressure Probe & Low Static Pressure Probe (Separate Blocks)
# ==============================================================================
def build_static_pressure_probe_svg(mode: str) -> str:
    """Build either 'high' (High Static Pressure Probe) or 'low' (Low Static Pressure Probe)."""
    is_high = mode == "high"
    c = IsoCanvas()
    d = StandardDuctLayout(c, cut_y_back=-36.0)
    xa, xb, y0, y1, z0, z1 = d.inner_bounds

    accent = "#ef4444" if is_high else "#2563eb"
    accent_dark = "#b91c1c" if is_high else "#1d4ed8"
    tube_col = "#ef4444" if is_high else "#3b82f6"
    badge_txt = "HI" if is_high else "LO"

    extra_defs = (
        d.open_duct_clip_def()
        + """
    <linearGradient id="staticTip" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#e2e8f0"/>
      <stop offset="50%" stop-color="#94a3b8"/>
      <stop offset="100%" stop-color="#475569"/>
    </linearGradient>
    <linearGradient id="gaugeBezel" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#64748b"/>
      <stop offset="50%" stop-color="#334155"/>
      <stop offset="100%" stop-color="#0f172a"/>
    </linearGradient>
    <radialGradient id="gaugeFace" cx="45%" cy="40%" r="60%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="80%" stop-color="#e2e8f0"/>
      <stop offset="100%" stop-color="#cbd5e1"/>
    </radialGradient>"""
    )

    py_mount = -49.0  # Directly under the intact top roof strip & aligned with exterior brass bulkhead fitting
    px = -14.0        # Centered probe penetration so probe + gauge sit harmoniously across the duct

    interior = d.chamber_interior_base(seams=(-58.0, 12.0, 74.0))
    sh_p = c.iso(px, py_mount + 16.0, z0)
    interior.append(
        f'    <g transform="translate({fmt(sh_p[0])},{fmt(sh_p[1])}) {c.mat_xy()}">'
        f'<ellipse cx="0" cy="0" rx="13" ry="8" fill="#020617" opacity="0.35"/></g>'
    )
    interior.append("  </g>")

    # Straight, unjointed vertical stainless static pressure sensor descending directly from intact duct ceiling
    # beneath the exterior brass bulkhead fitting (matching the clean vertical silhouette of temp-humidity-probe.svg)
    probe = [f'  <g id="{mode}-static-pressure-probe">']
    # Ceiling bulkhead mounting boss
    probe.extend(c.draw_cylinder_z(px, py_mount, z1 - 7.0, z1 + 1.0, 8.6, "#64748b", None, "#0f172a", 1.1))
    # Straight vertical stainless probe shaft
    probe.extend(c.draw_cylinder_z(px, py_mount, -8.0, z1 - 6.0, 5.2, "url(#steelRod)", None, "#0f172a", 1.2))
    # Prominent color-coded HI (red) / LO (blue) collar band
    probe.extend(c.draw_cylinder_z(px, py_mount, -8.5, 2.5, 5.8, accent, None, "#0f172a", 0.95))
    # Straight machined radial static pressure sensing tip
    probe.extend(c.draw_cylinder_z(px, py_mount, -32.0, -8.5, 6.2, "url(#staticTip)", None, "#0f172a", 1.2))
    pb = c.iso(px, py_mount, -32.0)
    probe.append(
        f'    <g transform="translate({fmt(pb[0])},{fmt(pb[1])}) {c.mat_xy()}">'
        f'<circle cx="0" cy="0" r="6.2" fill="#475569" stroke="#0f172a" stroke-width="1.1"/></g>'
    )
    # Precision radial static pressure sensing ports around the lower sensing tip
    for pz in (-14.0, -20.5, -27.0):
        for dx_h, dy_h in [(-3.0, 5.4), (3.0, 5.4), (5.4, -0.8)]:
            ph = c.iso(px + dx_h, py_mount + dy_h, pz)
            probe.append(f'    <circle cx="{fmt(ph[0])}" cy="{fmt(ph[1])}" r="1.35" fill="#0f172a"/>')
    probe.append("  </g>")

    # Exterior High/Low Static Pressure Gauge & Limit Switch mounted on top of the duct casing
    gx0, gx1 = 8.0, 56.0
    gxc = (gx0 + gx1) * 0.5
    ext = [f'  <g id="{mode}-static-pressure-gauge">']
    # Brass duct bulkhead compression fitting directly above probe stem
    pf = c.iso(px, py_mount, d.z1)
    ext.append(
        f'    <g transform="translate({fmt(pf[0])},{fmt(pf[1])}) {c.mat_xy()}">'
        f'<circle cx="0" cy="0" r="7.2" fill="#64748b" stroke="#0f172a" stroke-width="1.1"/></g>'
    )
    ext.extend(c.draw_cylinder_z(px, py_mount, d.z1, d.z1 + 11.0, 3.5, "#f59e0b", "#fde68a", "#0f172a", 1.0))

    # Single curved color-coded pneumatic tubing from brass bulkhead fitting into side port of gauge (drawn before box so it enters cleanly behind bezel!)
    p_t0 = c.iso(px, py_mount, d.z1 + 11.0)
    p_tc1 = c.iso(px - 2.0, py_mount + 3.0, d.z1 + 28.0)
    p_tc2 = c.iso(gx0 - 10.0, py_mount + 3.0, d.z1 + 28.0)
    p_t1 = c.iso(gx0 + 2.0, py_mount, d.z1 + 26.0)
    tube_d = f"M {fmt_pt(p_t0)} C {fmt_pt(p_tc1)} {fmt_pt(p_tc2)} {fmt_pt(p_t1)}"
    ext.append(f'    <path d="{tube_d}" fill="none" stroke="#0f172a" stroke-width="5.4" stroke-linecap="round"/>')
    ext.append(f'    <path d="{tube_d}" fill="none" stroke="{tube_col}" stroke-width="3.2" stroke-linecap="round"/>')

    # Steel mounting pedestal + Static Pressure Gauge / Switch enclosure
    ext.extend(c.draw_box(gxc - 9.0, gxc + 9.0, py_mount - 4.0, py_mount + 4.0, d.z1, d.z1 + 9.0, "#64748b", "#475569", "#334155", "#0f172a", 1.1))
    ext.extend(c.draw_box(gx0, gx1, py_mount - 9.0, py_mount + 7.0, d.z1 + 9.0, d.z1 + 52.0, "#94a3b8", "#64748b", "#475569", "#0f172a", 1.3))
    # Accent color stripe along top front edge of gauge housing
    stripe = [(gx0 + 3.0, py_mount + 7.2, d.z1 + 50.0), (gx1 - 3.0, py_mount + 7.2, d.z1 + 50.0), (gx1 - 3.0, py_mount + 7.2, d.z1 + 46.5), (gx0 + 3.0, py_mount + 7.2, d.z1 + 46.5)]
    ext.append(f'    <polygon points="{c.poly_pts(stripe)}" fill="{accent}" stroke="#0f172a" stroke-width="0.7"/>')

    # Circular Magnehelic-style pressure dial face
    gc = c.iso(gxc - 5.0, py_mount + 7.4, d.z1 + 29.0)
    ext.append(f'    <g transform="translate({fmt(gc[0])},{fmt(gc[1])}) {c.mat_xz()}">')
    ext.append('      <circle cx="0" cy="0" r="16.0" fill="url(#gaugeBezel)" stroke="#0f172a" stroke-width="1.35"/>')
    ext.append('      <circle cx="0" cy="0" r="12.2" fill="url(#gaugeFace)" stroke="#475569" stroke-width="0.9"/>')
    # Subtle full scale arc in slate
    ext.append('      <path d="M -8.6,5.0 A 10,10 0 1 1 8.6,5.0" fill="none" stroke="#94a3b8" stroke-width="1.6" stroke-linecap="round"/>')
    if is_high:
        # Prominent RED high-limit zone on right side of dial + needle pointing high
        ext.append('      <path d="M 1.5,-9.9 A 10,10 0 0 1 8.6,5.0" fill="none" stroke="#ef4444" stroke-width="2.6" stroke-linecap="round"/>')
        ext.append('      <line x1="0" y1="0" x2="7.4" y2="-3.8" stroke="#dc2626" stroke-width="1.9" stroke-linecap="round"/>')
    else:
        # Prominent BLUE low-limit zone on left side of dial + needle pointing low
        ext.append('      <path d="M -8.6,5.0 A 10,10 0 0 1 -1.5,-9.9" fill="none" stroke="#2563eb" stroke-width="2.6" stroke-linecap="round"/>')
        ext.append('      <line x1="0" y1="0" x2="-7.4" y2="-3.8" stroke="#1d4ed8" stroke-width="1.9" stroke-linecap="round"/>')
    ext.append('      <circle cx="0" cy="0" r="2.3" fill="#0f172a"/>')
    ext.append("    </g>")

    # Crisp HI / LO pill badge & directional chevron on right side of housing faceplate
    bp = c.iso(gx1 - 9.0, py_mount + 7.6, d.z1 + 21.0)
    ext.append(f'    <g transform="translate({fmt(bp[0])},{fmt(bp[1])}) {c.mat_xz()}">')
    ext.append(f'      <rect x="-7.2" y="-6.0" width="14.4" height="12.0" rx="3.2" fill="{accent}" stroke="#0f172a" stroke-width="1.0"/>')
    ext.append(
        f'      <text x="0" y="3.0" text-anchor="middle" font-family="system-ui,sans-serif" '
        f'font-size="8.2" font-weight="800" fill="#ffffff">{badge_txt}</text>'
    )
    # Up arrow for HI, down arrow for LO right above the badge!
    if is_high:
        ext.append('      <path d="M -4.2,-10.0 L 0,-15.2 L 4.2,-10.0" fill="none" stroke="#ef4444" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
    else:
        ext.append('      <path d="M -4.2,-14.8 L 0,-9.6 L 4.2,-14.8" fill="none" stroke="#38bdf8" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
    ext.append("    </g>")
    ext.append("  </g>")

    body = "\n\n".join(
        [
            d.ground_shadow(),
            d.rear_duct_svg(),
            "\n".join(interior),
            "\n".join(probe),
            d.cutaway_shell_svg(),
            "\n".join(ext),
            d.front_duct_svg(),
        ]
    )

    if is_high:
        return wrap_svg(
            "Isometric AHU Cutaway with High Static Pressure Probe",
            "An isometric cutaway galvanized HVAC duct with a red-coded stainless-steel high static pressure sensing probe descending from the top duct roof and connected via red pneumatic tubing to a top-mounted high static pressure limit gauge.",
            "",
            extra_defs,
            body,
        )
    return wrap_svg(
        "Isometric AHU Cutaway with Low Static Pressure Probe",
        "An isometric cutaway galvanized HVAC duct with a blue-coded stainless-steel low static pressure sensing probe descending from the top duct roof and connected via blue pneumatic tubing to a top-mounted low static pressure limit gauge.",
        "",
        extra_defs,
        body,
    )


# ==============================================================================
# 7. Freezestat Probe (Low-Limit Serpentine Copper Capillary Thermostat)
# ==============================================================================
def build_freezestat_probe_svg() -> str:
    c = IsoCanvas()
    d = StandardDuctLayout(c)
    xa, xb, y0, y1, z0, z1 = d.inner_bounds

    extra_defs = d.open_duct_clip_def()

    interior = d.chamber_interior_base(seams=(-58.0, 26.0, 82.0))
    sh = [(-22.0, y0 + 4, z0), (14.0, y0 + 4, z0), (14.0, y1 - 4, z0), (-22.0, y1 - 4, z0)]
    interior.append(f'    <polygon points="{c.poly_pts(sh)}" fill="#020617" opacity="0.32"/>')
    interior.append("  </g>")

    fx = -4.0
    fz_levels = [42.0, 24.0, 6.0, -12.0, -30.0, -46.0]
    fy_left, fy_right = y0 + 8.0, y1 - 8.0

    freeze = ['  <g id="freezestat-capillary-grid">']
    # Back vertical support strut runs full height (floor to ceiling behind cutaway)
    freeze.extend(c.draw_box(fx - 4.5, fx + 2.5, fy_left + 1.5, fy_left + 6.5, z0 + 1.0, z1 - 1.0, "#94a3b8", "#64748b", "#475569", "#0f172a", 1.1))
    # Front-left vertical support strut runs from floor up to top horizontal cross-bar (z = 48) -> structurally braced frame!
    freeze.extend(c.draw_box(fx - 4.5, fx + 2.5, fy_right - 6.5, fy_right - 1.5, z0 + 1.0, 48.0, "#94a3b8", "#64748b", "#475569", "#0f172a", 1.1))
    # Top horizontal brace bar connecting front strut back to the full-height rear strut (clean self-supporting frame!)
    freeze.extend(c.draw_box(fx - 4.5, fx + 2.5, fy_left + 1.5, fy_right - 1.5, 45.0, 49.5, "#cbd5e1", "#94a3b8", "#64748b", "#0f172a", 1.1))

    # Continuous serpentine copper capillary element descending from top grommet and crisscrossing across the frame
    p_entry = c.iso(fx, fy_left + 8.0, z1 + 1.0)
    p_first = c.iso(fx + 2.0, fy_left + 8.0, fz_levels[0])
    d_parts = [f"M {fmt_pt(p_entry)} L {fmt_pt(p_first)}"]

    for i, fz in enumerate(fz_levels):
        going_front = i % 2 == 0
        y_end = fy_right - 4.0 if going_front else fy_left + 4.0
        p_end = c.iso(fx + 2.0, y_end, fz)
        d_parts.append(f"L {fmt_pt(p_end)}")
        if i < len(fz_levels) - 1:
            fz_next = fz_levels[i + 1]
            y_bulge = fy_right + 2.5 if going_front else fy_left - 2.5
            p_ctrl = c.iso(fx + 2.0, y_bulge, (fz + fz_next) * 0.5)
            p_next = c.iso(fx + 2.0, y_end, fz_next)
            d_parts.append(f"Q {fmt_pt(p_ctrl)} {fmt_pt(p_next)}")

    cap_path = " ".join(d_parts)
    freeze.append(f'    <path d="{cap_path}" fill="none" stroke="#0f172a" stroke-width="5.6" stroke-linecap="round" stroke-linejoin="round"/>')
    freeze.append(f'    <path d="{cap_path}" fill="none" stroke="#d97736" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>')
    freeze.append(f'    <path d="{cap_path}" fill="none" stroke="#fed7aa" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round" opacity="0.75"/>')

    for fz in fz_levels:
        for by in (fy_left + 4.0, fy_right - 4.0):
            pc = c.iso(fx + 2.5, by, fz)
            freeze.append(f'    <circle cx="{fmt(pc[0])}" cy="{fmt(pc[1])}" r="2.6" fill="#cbd5e1" stroke="#0f172a" stroke-width="0.9"/>')
    freeze.append("  </g>")

    ext = ['  <g id="freezestat-control-box">']
    pg = c.iso(fx, -52.0, d.z1)
    ext.append(
        f'    <g transform="translate({fmt(pg[0])},{fmt(pg[1])}) {c.mat_xy()}">'
        f'<circle cx="0" cy="0" r="7.0" fill="#64748b" stroke="#0f172a" stroke-width="1.1"/></g>'
    )
    l0 = c.iso(fx, -52.0, d.z1 + 1.0)
    l1 = c.iso(fx - 4.0, -52.0, d.z1 + 18.0)
    l2 = c.iso(fx + 14.0, -52.0, d.z1 + 18.0)
    l3 = c.iso(fx + 20.0, -52.0, d.z1 + 12.0)
    coil_d = f"M {fmt_pt(l0)} C {fmt_pt(l1)} {fmt_pt(l2)} {fmt_pt(l3)}"
    ext.append(f'    <path d="{coil_d}" fill="none" stroke="#0f172a" stroke-width="5.2" stroke-linecap="round"/>')
    ext.append(f'    <path d="{coil_d}" fill="none" stroke="#d97736" stroke-width="3.0" stroke-linecap="round"/>')

    ext.extend(c.draw_box(18.0, 62.0, -62.0, -45.0, d.z1, d.z1 + 38.0, "#cbd5e1", "#94a3b8", "#64748b", "#0f172a", 1.3))
    fp = [(23.0, -44.8, d.z1 + 33.0), (57.0, -44.8, d.z1 + 33.0), (57.0, -44.8, d.z1 + 5.0), (23.0, -44.8, d.z1 + 5.0)]
    ext.append(f'    <polygon points="{c.poly_pts(fp)}" fill="#1e293b" stroke="#0f172a" stroke-width="1.0"/>')

    dc = c.iso(33.0, -44.5, d.z1 + 19.0)
    ext.append(f'    <g transform="translate({fmt(dc[0])},{fmt(dc[1])}) {c.mat_xz()}">')
    ext.append('      <circle cx="0" cy="0" r="8.8" fill="#f8fafc" stroke="#0f172a" stroke-width="1.1"/>')
    ext.append('      <path d="M -6,3 A 6.8,6.8 0 0 1 1,-6.7" fill="none" stroke="#0284c7" stroke-width="2.4" stroke-linecap="round"/>')
    ext.append('      <line x1="0" y1="0" x2="-4.5" y2="-3.5" stroke="#0f172a" stroke-width="1.6" stroke-linecap="round"/>')
    ext.append('      <circle cx="0" cy="0" r="1.8" fill="#0f172a"/>')
    ext.append("    </g>")

    rb = c.iso(49.5, -44.4, d.z1 + 13.0)
    ext.append(f'    <g transform="translate({fmt(rb[0])},{fmt(rb[1])}) {c.mat_xz()}">')
    ext.append('      <circle cx="0" cy="0" r="5.0" fill="#ef4444" stroke="#0f172a" stroke-width="1.1"/>')
    ext.append('      <circle cx="-1.0" cy="-1.0" r="1.8" fill="#fca5a5"/>')
    ext.append("    </g>")
    sf = c.iso(49.5, -44.4, d.z1 + 25.5)
    ext.append(f'    <g transform="translate({fmt(sf[0])},{fmt(sf[1])}) {c.mat_xz()}" stroke="#38bdf8" stroke-width="1.4" stroke-linecap="round">')
    ext.append('      <line x1="-4.5" y1="0" x2="4.5" y2="0"/>')
    ext.append('      <line x1="-2.3" y1="-3.9" x2="2.3" y2="3.9"/>')
    ext.append('      <line x1="-2.3" y1="3.9" x2="2.3" y2="-3.9"/>')
    ext.append("    </g>")
    ext.append("  </g>")

    body = "\n\n".join(
        [
            d.ground_shadow(),
            d.rear_duct_svg(),
            "\n".join(interior),
            "\n".join(freeze),
            d.cutaway_shell_svg(),
            "\n".join(ext),
            d.front_duct_svg(),
        ]
    )

    return wrap_svg(
        "Isometric AHU Cutaway with Freezestat Probe",
        "An isometric cutaway galvanized HVAC duct containing a serpentine copper capillary freezestat sensing element clipped across a braced duct frame and wired to a top-mounted low-limit control box with temperature dial and red manual reset button.",
        "",
        extra_defs,
        body,
    )


# ==============================================================================
# 8. Temp / Humidity Probe (Duct Temperature & RH Transmitter)
# ==============================================================================
def build_temp_humidity_probe_svg() -> str:
    c = IsoCanvas()
    # Keep intact top roof strip at y in [-64, -32] so the vertical probe descends STRAIGHT out of the transmitter housing!
    d = StandardDuctLayout(c, cut_y_back=-32.0)
    xa, xb, y0, y1, z0, z1 = d.inner_bounds

    extra_defs = (
        d.open_duct_clip_def()
        + """
    <linearGradient id="sinteredTip" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#e2e8f0"/>
      <stop offset="50%" stop-color="#94a3b8"/>
      <stop offset="100%" stop-color="#475569"/>
    </linearGradient>
    <linearGradient id="lcdScreen" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0f172a"/>
      <stop offset="100%" stop-color="#1e293b"/>
    </linearGradient>"""
    )

    py_mount = -46.0  # Probe axis aligned 1-to-1 with exterior transmitter housing directly above!

    interior = d.chamber_interior_base(seams=(-58.0, 22.0, 82.0))
    sh_p = c.iso(0.0, py_mount + 18.0, z0)
    interior.append(
        f'    <g transform="translate({fmt(sh_p[0])},{fmt(sh_p[1])}) {c.mat_xy()}">'
        f'<ellipse cx="0" cy="0" rx="14" ry="9" fill="#020617" opacity="0.35"/></g>'
    )
    interior.append("  </g>")

    # Vertical stainless-steel Temp & RH probe descending directly through the intact duct ceiling beneath the transmitter!
    probe = ['  <g id="temp-humidity-probe">']
    probe.extend(c.draw_cylinder_z(0.0, py_mount, z1 - 7.0, z1 + 1.0, 9.0, "#64748b", None, "#0f172a", 1.1))
    probe.extend(c.draw_cylinder_z(0.0, py_mount, -4.0, z1 - 6.0, 5.4, "url(#steelRod)", None, "#0f172a", 1.2))
    # Dual thermal/humidity accent bands (orange Temp + cyan RH)
    probe.extend(c.draw_cylinder_z(0.0, py_mount, 1.0, 6.5, 5.9, "#f97316", None, "#0f172a", 0.9))
    probe.extend(c.draw_cylinder_z(0.0, py_mount, -4.5, 1.0, 5.9, "#38bdf8", None, "#0f172a", 0.9))
    # Slotted sintered stainless sensing filter cap at probe tip
    probe.extend(c.draw_cylinder_z(0.0, py_mount, -30.0, -4.5, 6.4, "url(#sinteredTip)", None, "#0f172a", 1.2))
    pb = c.iso(0.0, py_mount, -30.0)
    probe.append(
        f'    <g transform="translate({fmt(pb[0])},{fmt(pb[1])}) {c.mat_xy()}">'
        f'<circle cx="0" cy="0" r="6.4" fill="#475569" stroke="#0f172a" stroke-width="1.1"/></g>'
    )
    for vz in (-9.5, -14.5, -19.5, -24.5):
        v1, v2 = c.iso(-4.4, py_mount + 4.4, vz), c.iso(4.4, py_mount + 4.4, vz)
        probe.append(f'    <line x1="{fmt(v1[0])}" y1="{fmt(v1[1])}" x2="{fmt(v2[0])}" y2="{fmt(v2[1])}" stroke="#0f172a" stroke-width="1.5" stroke-linecap="round"/>')
    probe.append("  </g>")

    # Exterior NEMA 4X Temp/RH Transmitter Enclosure mounted directly over probe penetration!
    ext = ['  <g id="temp-humidity-transmitter">']
    ext.extend(c.draw_box(-28.0, 28.0, py_mount - 11.0, py_mount + 11.0, d.z1, d.z1 + 4.5, "#94a3b8", "#64748b", "#475569", "#0f172a", 1.2))
    ext.extend(c.draw_box(-25.0, 25.0, py_mount - 9.0, py_mount + 8.0, d.z1 + 4.5, d.z1 + 48.0, "#f8fafc", "#e2e8f0", "#cbd5e1", "#0f172a", 1.4))
    ext.append(c.draw_cylinder_x(25.0, 35.0, py_mount, d.z1 + 18.0, 4.0, "#475569", "#0f172a", 1.1))

    # Generous dark backlit LCD display panel with crisp margin around "72°F" and "45%"
    lcd = [(-20.5, py_mount + 8.3, d.z1 + 42.5), (20.5, py_mount + 8.3, d.z1 + 42.5), (20.5, py_mount + 8.3, d.z1 + 10.5), (-20.5, py_mount + 8.3, d.z1 + 10.5)]
    ext.append(f'    <polygon points="{c.poly_pts(lcd)}" fill="url(#lcdScreen)" stroke="#334155" stroke-width="1.2" stroke-linejoin="round"/>')

    lc = c.iso(0.0, py_mount + 8.6, d.z1 + 26.5)
    ext.append(f'    <g transform="translate({fmt(lc[0])},{fmt(lc[1])}) {c.mat_xz()}">')
    ext.append('      <line x1="-13.5" y1="-10.5" x2="-13.5" y2="-3.5" stroke="#f97316" stroke-width="2.4" stroke-linecap="round"/>')
    ext.append('      <circle cx="-13.5" cy="-2.2" r="2.8" fill="#ef4444"/>')
    ext.append('      <text x="-6.5" y="-1.5" font-family="ui-monospace,monospace" font-size="9.5" font-weight="700" fill="#fb923c">72°F</text>')
    ext.append('      <line x1="-16" y1="2.5" x2="16" y2="2.5" stroke="#334155" stroke-width="0.9"/>')
    ext.append('      <path d="M -13.5,5.2 Q -10.8,9.2 -13.5,11.6 Q -16.2,9.2 -13.5,5.2 Z" fill="#38bdf8"/>')
    ext.append('      <text x="-6.5" y="11.8" font-family="ui-monospace,monospace" font-size="9.5" font-weight="700" fill="#38bdf8">45%</text>')
    ext.append("    </g>")
    ext.append("  </g>")

    body = "\n\n".join(
        [
            d.ground_shadow(),
            d.rear_duct_svg(),
            "\n".join(interior),
            "\n".join(probe),
            d.cutaway_shell_svg(),
            "\n".join(ext),
            d.front_duct_svg(),
        ]
    )

    return wrap_svg(
        "Isometric AHU Cutaway with Temperature and Humidity Probe",
        "An isometric cutaway galvanized HVAC duct with a stainless-steel duct temperature and relative humidity sensing probe descending directly from a top-mounted digital NEMA transmitter displaying temperature and relative humidity.",
        "",
        extra_defs,
        body,
    )


# ==============================================================================
# 9. Return Fan (Reverse-Flow Centrifugal Return Plenum Fan, Animated)
# ==============================================================================
def build_return_fan_svg() -> str:
    c = IsoCanvas()
    d = StandardDuctLayout(
        c,
        cham_x0=-140.0,
        cham_x1=140.0,
        cut_x0=-124.0,
        cut_x1=124.0,
    )
    xa, xb, y0, y1, z0, z1 = d.inner_bounds
    yc, zc = 0.0, 2.0

    # Generous shaft spacing between back-left motor and front-right return fan wheel!
    motor_x0, motor_x1 = -116.0, -70.0
    wheel_x0, wheel_x1 = -16.0, 40.0
    inlet_x = 54.0

    ret_color = "#f59e0b"

    style = """    .fan-spin {
      transform-box: view-box;
      transform-origin: 0px 0px;
      animation: returnFanSpin var(--fan-dur, 1.6s) linear infinite;
    }
    .airflow-line {
      stroke-dasharray: 16 26;
      animation: airFlowMove var(--flow-dur, 1.1s) linear infinite;
    }
    @keyframes returnFanSpin {
      from { transform: rotate(0deg); }
      to   { transform: rotate(360deg); }
    }
    @keyframes airFlowMove {
      from { stroke-dashoffset: 42; }
      to   { stroke-dashoffset: 0; }
    }"""

    r_in, r_out = 26.5, 45.5
    n_blades = 12
    blade_parts = []
    for i in range(n_blades):
        a0 = (i * 360.0 / n_blades) * math.pi / 180.0
        a_mid = a0 - 11.0 * math.pi / 180.0
        a_out = a0 - 25.0 * math.pi / 180.0
        th = 6.2 * math.pi / 180.0
        rm = (r_in + r_out) * 0.52
        p0 = (r_in * math.cos(a0), r_in * math.sin(a0))
        pm1 = (rm * math.cos(a_mid), rm * math.sin(a_mid))
        p1 = (r_out * math.cos(a_out), r_out * math.sin(a_out))
        p1b = (r_out * math.cos(a_out + th), r_out * math.sin(a_out + th))
        pm2 = (rm * math.cos(a_mid + th * 1.1), rm * math.sin(a_mid + th * 1.1))
        p0b = (r_in * math.cos(a0 + th * 0.9), r_in * math.sin(a0 + th * 0.9))
        blade_parts.append(
            f"M {fmt(p0[0])},{fmt(p0[1])} Q {fmt(pm1[0])},{fmt(pm1[1])} {fmt(p1[0])},{fmt(p1[1])} "
            f"L {fmt(p1b[0])},{fmt(p1b[1])} Q {fmt(pm2[0])},{fmt(pm2[1])} {fmt(p0b[0])},{fmt(p0b[1])} Z"
        )

    extra_defs = (
        d.open_duct_clip_def()
        + f'\n    <path id="returnBladeGeom" d="{" ".join(blade_parts)}"/>\n'
        + """    <linearGradient id="returnFlowGrad" x1="100%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#fde68a" stop-opacity="0.45"/>
      <stop offset="55%" stop-color="#f59e0b" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#d97706" stop-opacity="0.95"/>
    </linearGradient>
    <linearGradient id="returnMotorBody" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#94a3b8"/>
      <stop offset="35%" stop-color="#64748b"/>
      <stop offset="75%" stop-color="#475569"/>
      <stop offset="100%" stop-color="#1e293b"/>
    </linearGradient>"""
    )

    mat_yz = c.mat_yz()

    interior = d.chamber_interior_base(seams=(-45.0, 20.0, 85.0))
    mot_sh = [(motor_x0 - 6, -30, z0), (motor_x1 + 6, -30, z0), (motor_x1 + 6, 30, z0), (motor_x0 - 6, 30, z0)]
    fan_sh = [(wheel_x0 - 4, -44, z0), (wheel_x1 + 14, -44, z0), (wheel_x1 + 14, 44, z0), (wheel_x0 - 4, 44, z0)]
    interior.append(f'    <polygon points="{c.poly_pts(mot_sh)}" fill="#020617" opacity="0.36"/>')
    interior.append(f'    <polygon points="{c.poly_pts(fan_sh)}" fill="#020617" opacity="0.40"/>')
    interior.append("  </g>")

    motor = ['  <g id="return-motor-and-shaft">']
    motor.extend(c.draw_box(motor_x0 - 6.0, motor_x1 + 6.0, -28.0, 28.0, z0, z0 + 5.0, "#475569", "#334155", "#1e293b", "#0f172a", 1.2))
    for yb0, yb1 in [(-20.0, -9.0), (9.0, 20.0)]:
        motor.extend(c.draw_box(motor_x0 + 4.0, motor_x1 - 4.0, yb0, yb1, z0 + 5.0, zc - 15.0, "#52647a", "#3b4c61", "#273549", "#0f172a", 1.2))

    rm = 19.0
    motor.append(c.draw_cylinder_x(motor_x0, motor_x1, yc, zc, rm, "url(#returnMotorBody)", "#0f172a", 1.5, steps=22))
    for deg in (-25, 0, 25, 50, 75, 100, 120):
        ang = deg * math.pi / 180.0
        my, mz = yc + rm * math.cos(ang), zc + rm * math.sin(ang)
        p1, p2 = c.iso(motor_x0 + 6.0, my, mz), c.iso(motor_x1 - 6.0, my, mz)
        sc = "#cbd5e1" if (40 <= deg <= 105) else "#0f172a"
        motor.append(f'    <line x1="{fmt(p1[0])}" y1="{fmt(p1[1])}" x2="{fmt(p2[0])}" y2="{fmt(p2[1])}" stroke="{sc}" stroke-width="1.5" opacity="0.68" stroke-linecap="round"/>')

    p_mfront = c.iso(motor_x1, yc, zc)
    motor.append(
        f'    <g transform="translate({fmt(p_mfront[0])},{fmt(p_mfront[1])}) {mat_yz}">'
        f'<circle cx="0" cy="0" r="{fmt(rm)}" fill="#334155" stroke="#0f172a" stroke-width="1.5"/>'
        f'<circle cx="0" cy="0" r="11.0" fill="#475569" stroke="#0f172a" stroke-width="1.1"/></g>'
    )
    motor.extend(c.draw_box(motor_x0 + 12.0, motor_x0 + 34.0, -9.5, 9.5, zc + rm - 3.0, zc + rm + 11.0, "#64748b", "#475569", "#334155", "#0f172a", 1.2))
    jb_tag = [(motor_x0 + 16.0, 9.7, zc + rm + 6.5), (motor_x0 + 30.0, 9.7, zc + rm + 6.5), (motor_x0 + 30.0, 9.7, zc + rm + 2.0), (motor_x0 + 16.0, 9.7, zc + rm + 2.0)]
    motor.append(f'    <polygon points="{c.poly_pts(jb_tag)}" fill="#f59e0b" stroke="#0f172a" stroke-width="0.7"/>')

    # Long, clearly visible spinning steel drive shaft + coupling collar
    motor.append(c.draw_cylinder_x(motor_x1, wheel_x0 + 16.0, yc, zc, 5.6, "url(#shaftGrad)", "#0f172a", 1.2, steps=16))
    p_cpl = c.iso(motor_x1 + 14.0, yc, zc)
    motor.append(f'    <g transform="translate({fmt(p_cpl[0])},{fmt(p_cpl[1])}) {mat_yz}">')
    motor.append('      <circle cx="0" cy="0" r="8.2" fill="#64748b" stroke="#0f172a" stroke-width="1.1"/>')
    motor.append('      <g class="fan-spin">')
    motor.append('        <rect x="2.2" y="-1.8" width="4.6" height="3.6" rx="0.6" fill="#0f172a"/>')
    motor.append('        <circle cx="-4.2" cy="0" r="1.5" fill="#fde68a"/>')
    motor.append("      </g>")
    motor.append("    </g>")
    motor.append("  </g>")

    wheel = ['  <g id="return-fan-wheel">']
    p_back = c.iso(wheel_x0, yc, zc)
    wheel.append(f'    <g transform="translate({fmt(p_back[0])},{fmt(p_back[1])}) {mat_yz}">')
    wheel.append('      <g class="fan-spin">')
    wheel.append(f'        <circle cx="0" cy="0" r="{fmt(r_out + 1.0)}" fill="url(#hubPlateGrad)" stroke="#0f172a" stroke-width="1.6"/>')
    wheel.append('        <circle cx="0" cy="0" r="14.5" fill="#64748b" stroke="#0f172a" stroke-width="1.2"/>')
    for k in range(6):
        ang = k * 60.0 * math.pi / 180.0
        wheel.append(f'        <circle cx="{fmt(20*math.cos(ang))}" cy="{fmt(20*math.sin(ang))}" r="1.8" fill="#cbd5e1" stroke="#0f172a" stroke-width="0.7"/>')
    wheel.append("      </g>")
    wheel.append("    </g>")

    blade_slices = [
        (wheel_x0 + 3.5 * i, col, sw)
        for i, (col, sw) in enumerate([
            ("#3b4b61", "0.7"), ("#44566e", "0.7"), ("#4e627c", "0.7"), ("#586e8a", "0.7"),
            ("#637a97", "0.7"), ("#6f87a5", "0.7"), ("#7c94b2", "0.7"), ("#89a1be", "0.7"),
            ("#97aeca", "0.7"), ("#a5bbd5", "0.7"), ("#b3c6de", "0.7"), ("#c2d2e6", "0.8"),
            ("#d0ddee", "0.8"), ("#dee8f5", "0.9"), ("#ebf2fa", "1.0"), ("#f8fafc", "1.1"),
        ])
    ]
    for sx, fill, sw in blade_slices:
        ps = c.iso(sx, yc, zc)
        wheel.append(
            f'    <g transform="translate({fmt(ps[0])},{fmt(ps[1])}) {mat_yz}">'
            f'<g class="fan-spin" fill="{fill}" stroke="#1e293b" stroke-width="{sw}">'
            f'<use href="#returnBladeGeom"/></g></g>'
        )

    p_front = c.iso(wheel_x1 + 1.0, yc, zc)
    wheel.append(f'    <g transform="translate({fmt(p_front[0])},{fmt(p_front[1])}) {mat_yz}">')
    wheel.append('      <g class="fan-spin">')
    wheel.append(f'        <circle cx="0" cy="0" r="{fmt((r_in + r_out)*0.5)}" fill="none" stroke="#cbd5e1" stroke-width="{fmt(r_out - r_in - 2.0)}" opacity="0.92"/>')
    wheel.append(f'        <circle cx="0" cy="0" r="{fmt(r_out + 0.4)}" fill="none" stroke="#1e293b" stroke-width="1.4"/>')
    wheel.append(f'        <circle cx="0" cy="0" r="{fmt(r_in + 1.0)}" fill="none" stroke="#f8fafc" stroke-width="1.8" opacity="0.92"/>')
    wheel.append('        <path d="M 37.0,0 A 37.0,37.0 0 0 1 11.4,35.2" fill="none" stroke="#fde68a" stroke-width="2.3" stroke-linecap="round" opacity="0.65"/>')
    wheel.append('        <path d="M -18.5,32.0 A 37.0,37.0 0 0 1 -35.7,-9.6" fill="none" stroke="#fde68a" stroke-width="2.2" stroke-linecap="round" opacity="0.55"/>')
    wheel.append('        <path d="M -11.4,-35.2 A 37.0,37.0 0 0 1 30.0,-21.7" fill="none" stroke="#fcd34d" stroke-width="2.2" stroke-linecap="round" opacity="0.58"/>')
    for k in range(6):
        ang = (k * 60.0 + 15.0) * math.pi / 180.0
        wheel.append(f'        <circle cx="{fmt(37.5*math.cos(ang))}" cy="{fmt(37.5*math.sin(ang))}" r="1.4" fill="#334155"/>')
    wheel.append("      </g>")
    wheel.append("    </g>")

    # Floor mounting cradles supporting the stationary inlet venturi ring
    wheel.extend(c.draw_box(inlet_x - 6.0, inlet_x + 6.0, -34.0, -18.0, z0, z0 + 30.0, "#64748b", "#475569", "#334155", "#0f172a", 1.1))
    wheel.extend(c.draw_box(inlet_x - 6.0, inlet_x + 6.0, 18.0, 34.0, z0, z0 + 30.0, "#64748b", "#475569", "#334155", "#0f172a", 1.1))
    for rx, r_ring, col, sw in [(inlet_x - 5.0, 34.0, "#35618a", 6.5), (inlet_x, 36.5, "#4e7fae", 5.5), (inlet_x + 4.0, 38.5, "#6b9cc9", 3.5)]:
        pr = c.iso(rx, yc, zc)
        wheel.append(
            f'    <g transform="translate({fmt(pr[0])},{fmt(pr[1])}) {mat_yz}">'
            f'<circle cx="0" cy="0" r="{fmt(r_ring)}" fill="none" stroke="#0f172a" stroke-width="{sw + 2.2:.1f}"/>'
            f'<circle cx="0" cy="0" r="{fmt(r_ring)}" fill="none" stroke="{col}" stroke-width="{sw:.1f}"/>'
            f"</g>"
        )
    wheel.append("  </g>")

    # Internal Return Airflow (Warm Amber): suction into eye from front-right + radial discharge sweeping back-left past motor!
    plenum_flow = ['  <g id="plenum-airflow" class="airflow-group" fill="none" stroke-linecap="round">']
    plenum_flow.extend(d.stream_arrow_svg((96.0, -4.0, 10.0), (inlet_x + 2.0, -2.0, 4.0), ret_color, "0s", sw=2.6, head_size=6.5))
    ret_curves = [
        ((12.0, -8.0, 46.0), (-46.0, -14.0, 56.0), (-122.0, -14.0, 40.0), "0s"),
        ((16.0, 44.0, 22.0), (-42.0, 52.0, 20.0), (-122.0, 38.0, 14.0), "-0.35s"),
        ((14.0, 42.0, -24.0), (-44.0, 50.0, -28.0), (-120.0, 36.0, -24.0), "-0.7s"),
    ]
    for p0, pc, p1, delay in ret_curves:
        s0, sc, s1 = c.iso(*p0), c.iso(*pc), c.iso(*p1)
        path_d = f"M {fmt_pt(s0)} Q {fmt_pt(sc)} {fmt_pt(s1)}"
        plenum_flow.append(f'    <path d="{path_d}" stroke="{ret_color}" stroke-width="2.2" opacity="0.24"/>')
        plenum_flow.append(f'    <path d="{path_d}" class="airflow-line" style="animation-delay:{delay}" stroke="url(#returnFlowGrad)" stroke-width="2.6"/>')
        dx, dy = s1[0] - sc[0], s1[1] - sc[1]
        ln = math.hypot(dx, dy) or 1.0
        tx, ty = dx / ln, dy / ln
        tnx, tny = -ty, tx
        w1 = (s1[0] - tx * 6.5 + tnx * 3.3, s1[1] - ty * 6.5 + tny * 3.3)
        w2 = (s1[0] - tx * 6.5 - tnx * 3.3, s1[1] - ty * 6.5 - tny * 3.3)
        plenum_flow.append(f'    <path d="M {fmt_pt(w1)} L {fmt_pt(s1)} L {fmt_pt(w2)}" stroke="{ret_color}" stroke-width="2.0" stroke-linejoin="round" opacity="0.86"/>')
    plenum_flow.append("  </g>")

    body = "\n\n".join(
        [
            d.ground_shadow(),
            d.rear_airflow(ret_color, reverse=True),
            d.rear_duct_svg(),
            "\n".join(interior),
            "\n".join(motor),
            "\n".join(wheel),
            "\n".join(plenum_flow),
            d.cutaway_shell_svg(rivets=(-84.0, -28.0, 28.0, 84.0)),
            d.front_duct_svg(),
            d.front_airflow(ret_color, reverse=True),
        ]
    )

    return wrap_svg(
        "Isometric AHU Cutaway with Animated Return Fan",
        "An isometric cutaway galvanized HVAC return air duct exposing a reverse-flow backward-inclined centrifugal return plenum fan with an open inlet venturi ring, pedestal-mounted coaxial drive motor, and warm-amber return airflow.",
        style,
        extra_defs,
        body,
    )


# ==============================================================================
# 10. Blank Straight Ductwork Section
# ==============================================================================
def build_blank_duct_svg() -> str:
    """Clean, solid straight galvanized rectangular HVAC duct section with no cutaway or internals."""
    c = IsoCanvas()
    d = StandardDuctLayout(c)
    extra_defs = d.open_duct_clip_def()

    # Solid center straight galvanized duct span divided into two balanced cross-broken sheet-metal panels
    x_mid = (d.cham_x0 + d.cham_x1) * 0.5
    center = [
        '  <g id="center-duct">',
        d.duct_section_svg(d.cham_x0 + 3.5, x_mid),
        d.duct_section_svg(x_mid, d.cham_x1 - 3.5),
        "  </g>",
    ]

    body = "\n\n".join(
        [
            d.ground_shadow(),
            d.rear_duct_svg(),
            "\n".join(center),
            d.front_duct_svg(),
        ]
    )

    return wrap_svg(
        "Isometric Galvanized HVAC Blank Ductwork Section",
        "An isometric vector illustration of a straight, enclosed galvanized rectangular HVAC duct section with bolted flanges, cross-break sheet-metal creases, and an open flanged front end.",
        "",
        extra_defs,
        body,
    )


# ==============================================================================
# 10b. Blank Straight Ductwork Section (+/-Y Axis)
# ==============================================================================
def build_y_blank_duct_svg() -> str:
    """Clean, solid straight galvanized rectangular HVAC duct section running along the +/-Y isometric axis."""
    c = IsoCanvas()
    w = STD_DUCT_HALF
    x0, x1 = -w, w
    z0, z1 = -w, w
    y_rear, y_front = STD_DUCT_X_REAR, STD_DUCT_X_FRONT
    y_fl_rear, y_fl_front = -126.0, 126.0

    iy_end = y_front + 3.5
    clip_y = [(x0 + 4.0, iy_end, z1 - 4.0), (x1 - 4.0, iy_end, z1 - 4.0), (x1 - 4.0, iy_end, z0 + 4.0), (x0 + 4.0, iy_end, z0 + 4.0)]
    extra_defs = (
        '    <clipPath id="openDuctYClip">\n'
        f'      <polygon points="{c.poly_pts(clip_y)}"/>\n'
        "    </clipPath>"
    )

    zg = z0 - 16.0
    sh = [
        (x0 - 12.0, y_rear - 10.0, zg),
        (x1 + 14.0, y_rear - 10.0, zg),
        (x1 + 14.0, y_front + 14.0, zg),
        (x0 - 12.0, y_front + 14.0, zg),
    ]
    shadow = f'  <polygon points="{c.poly_pts(sh)}" fill="#0f172a" opacity="0.14" filter="url(#softShadow)"/>'

    def y_span_svg(ya: float, yb: float) -> str:
        top, _, fr = c.box_faces(x0, x1, ya, yb, z0, z1)
        ym = (ya + yb) * 0.5
        lines = [
            f'    <polygon points="{c.poly_pts(top)}" fill="url(#ductTop)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
            f'    <polygon points="{c.poly_pts(fr)}" fill="url(#flangeFront)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
        ]
        # Top cross-break highlights & creases (z = z1)
        tc = c.iso(0.0, ym, z1)
        t00, t10 = c.iso(x0 + 2.0, ya + 2.0, z1), c.iso(x1 - 2.0, ya + 2.0, z1)
        t11, t01 = c.iso(x1 - 2.0, yb - 2.0, z1), c.iso(x0 + 2.0, yb - 2.0, z1)
        lines.extend(
            [
                f'    <polygon points="{fmt_pt(t00)} {fmt_pt(t10)} {fmt_pt(tc)}" fill="#ffffff" opacity="0.22"/>',
                f'    <polygon points="{fmt_pt(t01)} {fmt_pt(t11)} {fmt_pt(tc)}" fill="#475569" opacity="0.09"/>',
                f'    <line x1="{fmt(t00[0])}" y1="{fmt(t00[1])}" x2="{fmt(t11[0])}" y2="{fmt(t11[1])}" stroke="#94a3b8" stroke-width="0.9" opacity="0.55"/>',
                f'    <line x1="{fmt(t10[0])}" y1="{fmt(t10[1])}" x2="{fmt(t01[0])}" y2="{fmt(t01[1])}" stroke="#f8fafc" stroke-width="0.9" opacity="0.65"/>',
            ]
        )
        # Shaded right-side cross-break highlights & creases (x = x1)
        rc = c.iso(x1, ym, 0.0)
        r00, r10 = c.iso(x1, ya + 2.0, z1 - 2.0), c.iso(x1, yb - 2.0, z1 - 2.0)
        r11, r01 = c.iso(x1, yb - 2.0, z0 + 2.0), c.iso(x1, ya + 2.0, z0 + 2.0)
        lines.extend(
            [
                f'    <polygon points="{fmt_pt(r00)} {fmt_pt(r10)} {fmt_pt(rc)}" fill="#ffffff" opacity="0.07"/>',
                f'    <polygon points="{fmt_pt(r01)} {fmt_pt(r11)} {fmt_pt(rc)}" fill="#0f172a" opacity="0.10"/>',
                f'    <line x1="{fmt(r00[0])}" y1="{fmt(r00[1])}" x2="{fmt(r11[0])}" y2="{fmt(r11[1])}" stroke="#334155" stroke-width="0.9" opacity="0.45"/>',
                f'    <line x1="{fmt(r10[0])}" y1="{fmt(r10[1])}" x2="{fmt(r01[0])}" y2="{fmt(r01[1])}" stroke="#94a3b8" stroke-width="0.9" opacity="0.4"/>',
            ]
        )
        return "\n".join(lines)

    # Painter's order from back-right (-Y) to front-left (+Y)
    rear_duct = "\n".join(
        [
            '  <g id="rear-duct">',
            _draw_flange_y(c, x0, x1, y_rear, z0, z1),
            y_span_svg(y_rear + 3.5, y_fl_rear - 3.5),
            _draw_flange_y(c, x0, x1, y_fl_rear, z0, z1),
            "  </g>",
        ]
    )
    center_duct = "\n".join(
        [
            '  <g id="center-duct">',
            y_span_svg(y_fl_rear + 3.5, 0.0),
            y_span_svg(0.0, y_fl_front - 3.5),
            "  </g>",
        ]
    )
    front_duct = "\n".join(
        [
            '  <g id="front-duct">',
            _draw_flange_y(c, x0, x1, y_fl_front, z0, z1),
            y_span_svg(y_fl_front + 3.5, y_front - 3.5),
            _draw_flange_y_open(c, x0, x1, y_front, z0, z1, "openDuctYClip"),
            "  </g>",
        ]
    )

    body = "\n\n".join([shadow, rear_duct, center_duct, front_duct])
    return wrap_svg(
        "Isometric Galvanized HVAC Blank Ductwork Section (+/-Y)",
        "An isometric vector illustration of a straight, enclosed galvanized rectangular HVAC duct section running along the +/-Y axis with bolted flanges, cross-break sheet-metal creases, and an open flanged front-left end.",
        "",
        extra_defs,
        body,
    )


# ==============================================================================
# 10c. 90-Degree Horizontal Duct Bend (+Y to +X)
# ==============================================================================
def build_duct_bend_yx_svg() -> str:
    """Smooth 90-degree horizontal galvanized HVAC duct elbow turning from +Y (rear -Y inlet) to +X (open +X outlet)."""
    c = IsoCanvas()
    w = STD_DUCT_HALF
    x0, x1 = -w, w
    y0, y1 = -w, w
    z0, z1 = -w, w
    y_rear = STD_DUCT_X_REAR
    x_front = STD_DUCT_X_FRONT
    y_junc = -126.0
    x_junc = 126.0

    # Inner junction flanges have thickness 6.0 (+/-3.0), so the 90-deg radiused elbow
    # connects tangentially from y = -123.0 to x = +123.0 with exact constant 128u duct width.
    cx, cy = 123.0, -123.0
    r_in = 123.0 - w    # 59.0
    r_out = 123.0 + w   # 187.0

    d = StandardDuctLayout(
        c,
        duct_x_rear=STD_DUCT_X_REAR,
        cham_x0=x0,
        cham_x1=x_junc,
        duct_x_front=x_front,
        duct_y0=y0,
        duct_y1=y1,
        duct_z0=z0,
        duct_z1=z1,
    )

    extra_defs = (
        d.open_duct_clip_def()
        + """
    <linearGradient id="bendOuterWall" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#cbd5e1"/>
      <stop offset="48%" stop-color="#94a3b8"/>
      <stop offset="100%" stop-color="#7c8ea3"/>
    </linearGradient>
    <linearGradient id="bendInnerWall" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#64748b"/>
      <stop offset="55%" stop-color="#4e6178"/>
      <stop offset="100%" stop-color="#3b4c61"/>
    </linearGradient>"""
    )

    def arc_pt(radius: float, deg: float, z: float) -> tuple[float, float, float]:
        rad = math.radians(deg)
        return (cx - radius * math.cos(rad), cy + radius * math.sin(rad), z)

    # Soft isometric ground shadow tracing rear -Y stub + curved 90-deg sweep + front +X stub
    zg = z0 - 16.0
    sh_pts: list[tuple[float, float, float]] = [
        (x0 - 12.0, y_rear - 10.0, zg),
        (x1 + 12.0, y_rear - 10.0, zg),
        (x1 + 12.0, cy, zg),
    ]
    for i in range(1, 9):
        sh_pts.append(arc_pt(max(12.0, r_in - 12.0), i * 90.0 / 8.0, zg))
    sh_pts.extend(
        [
            (x_front + 14.0, y0 - 12.0, zg),
            (x_front + 14.0, y1 + 12.0, zg),
            (cx, y1 + 12.0, zg),
        ]
    )
    for i in range(1, 13):
        sh_pts.append(arc_pt(r_out + 12.0, 90.0 - i * 90.0 / 12.0, zg))
    shadow = f'  <polygon points="{c.poly_pts(sh_pts)}" fill="#0f172a" opacity="0.14" filter="url(#softShadow)"/>'

    # Rear +Y intake arrow entering back-right (-Y) flange
    rear_arrow = (
        '  <g id="rear-airflow-indicators" class="airflow-group" fill="none" stroke-linecap="round">\n'
        + "\n".join(d.stream_arrow_svg((0.0, y_rear - 54.0, 0.0), (0.0, y_rear - 8.0, 0.0), "#38bdf8", animated=False, sw=2.6, head_size=7.0))
        + "\n  </g>"
    )

    # 1. Rear straight +Y stub (y in [-190, -126])
    ya, yb = y_rear + 3.5, y_junc - 3.0
    top_y, _, fr_y = c.box_faces(x0, x1, ya, yb, z0, z1)
    ym = (ya + yb) * 0.5
    tc = c.iso(0.0, ym, z1)
    t00, t10 = c.iso(x0 + 2.0, ya + 2.0, z1), c.iso(x1 - 2.0, ya + 2.0, z1)
    t11, t01 = c.iso(x1 - 2.0, yb - 2.0, z1), c.iso(x0 + 2.0, yb - 2.0, z1)
    rc = c.iso(x1, ym, 0.0)
    r00, r10 = c.iso(x1, ya + 2.0, z1 - 2.0), c.iso(x1, yb - 2.0, z1 - 2.0)
    r11, r01 = c.iso(x1, yb - 2.0, z0 + 2.0), c.iso(x1, ya + 2.0, z0 + 2.0)
    rear_duct = "\n".join(
        [
            '  <g id="rear-duct">',
            _draw_flange_y(c, x0, x1, y_rear, z0, z1, 7.0, 8.0),
            f'    <polygon points="{c.poly_pts(top_y)}" fill="url(#ductTop)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
            f'    <polygon points="{c.poly_pts(fr_y)}" fill="url(#flangeFront)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
            f'    <polygon points="{fmt_pt(t00)} {fmt_pt(t10)} {fmt_pt(tc)}" fill="#ffffff" opacity="0.22"/>',
            f'    <polygon points="{fmt_pt(t01)} {fmt_pt(t11)} {fmt_pt(tc)}" fill="#475569" opacity="0.09"/>',
            f'    <line x1="{fmt(t00[0])}" y1="{fmt(t00[1])}" x2="{fmt(t11[0])}" y2="{fmt(t11[1])}" stroke="#94a3b8" stroke-width="0.9" opacity="0.55"/>',
            f'    <line x1="{fmt(t10[0])}" y1="{fmt(t10[1])}" x2="{fmt(t01[0])}" y2="{fmt(t01[1])}" stroke="#f8fafc" stroke-width="0.9" opacity="0.65"/>',
            f'    <polygon points="{fmt_pt(r00)} {fmt_pt(r10)} {fmt_pt(rc)}" fill="#ffffff" opacity="0.07"/>',
            f'    <polygon points="{fmt_pt(r01)} {fmt_pt(r11)} {fmt_pt(rc)}" fill="#0f172a" opacity="0.10"/>',
            f'    <line x1="{fmt(r00[0])}" y1="{fmt(r00[1])}" x2="{fmt(r11[0])}" y2="{fmt(r11[1])}" stroke="#334155" stroke-width="0.9" opacity="0.45"/>',
            f'    <line x1="{fmt(r10[0])}" y1="{fmt(r10[1])}" x2="{fmt(r01[0])}" y2="{fmt(r01[1])}" stroke="#94a3b8" stroke-width="0.9" opacity="0.4"/>',
            _draw_flange_y(c, x0, x1, y_junc, z0, z1, 6.0, 6.0),
            "  </g>",
        ]
    )

    # 2. Curved 90-degree galvanized elbow body (3-gore smooth radiused sweep)
    elbow = ['  <g id="elbow-body">']

    # Visible concave inner throat wall on shaded right side (phi in [0deg, 45deg])
    n_in = 12
    in_top = [arc_pt(r_in, i * 45.0 / n_in, z1) for i in range(n_in + 1)]
    in_bot = [arc_pt(r_in, i * 45.0 / n_in, z0) for i in range(n_in, -1, -1)]
    elbow.append(
        f'    <polygon points="{c.poly_pts(in_top + in_bot)}" fill="url(#bendInnerWall)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>'
    )
    pi1, pi2 = c.iso(*arc_pt(r_in, 30.0, z1)), c.iso(*arc_pt(r_in, 30.0, z0))
    elbow.append(f'    <line x1="{fmt(pi1[0])}" y1="{fmt(pi1[1])}" x2="{fmt(pi2[0])}" y2="{fmt(pi2[1])}" stroke="#1e293b" stroke-width="1.1" opacity="0.68"/>')

    # Visible convex outer heel wall on sunlit front-left side (phi in [45deg, 90deg])
    n_out = 16
    out_top = [arc_pt(r_out, 45.0 + i * 45.0 / n_out, z1) for i in range(n_out + 1)]
    out_bot = [arc_pt(r_out, 45.0 + i * 45.0 / n_out, z0) for i in range(n_out, -1, -1)]
    elbow.append(
        f'    <polygon points="{c.poly_pts(out_top + out_bot)}" fill="url(#bendOuterWall)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>'
    )
    po_sh1, po_sh2 = c.iso(*arc_pt(r_out, 50.0, z1 - 2.0)), c.iso(*arc_pt(r_out, 50.0, z0 + 2.0))
    elbow.append(f'    <line x1="{fmt(po_sh1[0])}" y1="{fmt(po_sh1[1])}" x2="{fmt(po_sh2[0])}" y2="{fmt(po_sh2[1])}" stroke="#f8fafc" stroke-width="1.3" opacity="0.45"/>')
    po1, po2 = c.iso(*arc_pt(r_out, 60.0, z1)), c.iso(*arc_pt(r_out, 60.0, z0))
    elbow.append(f'    <line x1="{fmt(po1[0])}" y1="{fmt(po1[1])}" x2="{fmt(po2[0])}" y2="{fmt(po2[1])}" stroke="#475569" stroke-width="1.1" opacity="0.68"/>')
    po1h, po2h = c.iso(*arc_pt(r_out, 61.2, z1 - 1.0)), c.iso(*arc_pt(r_out, 61.2, z0 + 1.0))
    elbow.append(f'    <line x1="{fmt(po1h[0])}" y1="{fmt(po1h[1])}" x2="{fmt(po2h[0])}" y2="{fmt(po2h[1])}" stroke="#f8fafc" stroke-width="0.95" opacity="0.55"/>')

    # Curved top galvanized deck (phi in [0deg, 90deg])
    n_top = 24
    top_outer = [arc_pt(r_out, i * 90.0 / n_top, z1) for i in range(n_top + 1)]
    top_inner = [arc_pt(r_in, i * 90.0 / n_top, z1) for i in range(n_top, -1, -1)]
    elbow.append(
        f'    <polygon points="{c.poly_pts(top_outer + top_inner)}" fill="url(#ductTop)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>'
    )
    # Subtle facet shading & 3-gore radial sheet-metal seams at 30 deg and 60 deg
    for a0, a1 in [(0.0, 30.0), (30.0, 60.0), (60.0, 90.0)]:
        am = (a0 + a1) * 0.5
        rm = (r_in + r_out) * 0.5
        p_c = c.iso(*arc_pt(rm, am, z1))
        p_a = c.iso(*arc_pt(r_out - 3.0, a0 + 2.0, z1))
        p_b = c.iso(*arc_pt(r_out - 3.0, a1 - 2.0, z1))
        p_d = c.iso(*arc_pt(r_in + 3.0, a0 + 2.0, z1))
        p_e = c.iso(*arc_pt(r_in + 3.0, a1 - 2.0, z1))
        elbow.append(f'    <polygon points="{fmt_pt(p_a)} {fmt_pt(p_b)} {fmt_pt(p_c)}" fill="#ffffff" opacity="0.18"/>')
        elbow.append(f'    <polygon points="{fmt_pt(p_d)} {fmt_pt(p_e)} {fmt_pt(p_c)}" fill="#475569" opacity="0.07"/>')
    for seam_deg in (30.0, 60.0):
        s_in, s_out = c.iso(*arc_pt(r_in + 1.0, seam_deg, z1)), c.iso(*arc_pt(r_out - 1.0, seam_deg, z1))
        s_inh, s_outh = c.iso(*arc_pt(r_in + 1.0, seam_deg + 1.0, z1)), c.iso(*arc_pt(r_out - 1.0, seam_deg + 1.0, z1))
        elbow.append(f'    <line x1="{fmt(s_in[0])}" y1="{fmt(s_in[1])}" x2="{fmt(s_out[0])}" y2="{fmt(s_out[1])}" stroke="#64748b" stroke-width="1.15" opacity="0.72"/>')
        elbow.append(f'    <line x1="{fmt(s_inh[0])}" y1="{fmt(s_inh[1])}" x2="{fmt(s_outh[0])}" y2="{fmt(s_outh[1])}" stroke="#f8fafc" stroke-width="1.0" opacity="0.72"/>')
    # Crisp outer rim specular highlight along top arc
    spec_arc = [arc_pt(r_out - 1.5, i * 90.0 / 18.0, z1) for i in range(19)]
    elbow.append(f'    <path d="{c.path_pts(spec_arc, False)}" fill="none" stroke="#f8fafc" stroke-width="1.2" opacity="0.65"/>')
    elbow.append("  </g>")

    # 3. Front straight +X stub (x in [+126, +190]) + open +X flanged outlet
    front_duct = "\n".join(
        [
            '  <g id="front-duct">',
            d.flange_svg(x_junc, 6.0, 6.0, False),
            d.duct_section_svg(x_junc + 3.0, x_front - 3.5),
            d.flange_svg(x_front, 7.0, 8.0, True),
            "  </g>",
        ]
    )

    # Front +X outlet arrow exiting open front-right flange
    front_arrow = (
        '  <g id="airflow-indicators" class="airflow-group" fill="none" stroke-linecap="round">\n'
        + "\n".join(d.stream_arrow_svg((x_front - 4.0, 0.0, 0.0), (x_front + 54.0, 0.0, 0.0), "#38bdf8", animated=False, sw=2.8, head_size=7.5))
        + "\n  </g>"
    )

    body = "\n\n".join([shadow, rear_arrow, rear_duct, "\n".join(elbow), front_duct, front_arrow])
    return wrap_svg(
        "Isometric Galvanized HVAC 90-Degree Duct Bend (+Y to +X)",
        "An isometric galvanized rectangular HVAC 90-degree radiused duct elbow turning horizontally from the +Y axis to the +X axis with bolted flanges, sheet-metal gore seams, and an open front-right flanged end.",
        "",
        extra_defs,
        body,
    )


# ==============================================================================
# 11. Vertical Blank Ductwork Section
# ==============================================================================
def build_vertical_blank_duct_svg() -> str:
    """Clean, solid straight vertical galvanized rectangular HVAC duct section matching all vertical branch flanges."""
    c = IsoCanvas()
    w = STD_DUCT_HALF
    x0, x1 = -w, w
    y0, y1 = -w, w
    z_bot, z_top = -162.0, 162.0
    z_fl_lo, z_fl_hi = -98.0, 98.0

    fz1_top = z_top + 3.5
    clip_top = [(x0 + 4.0, y0 + 4.0, fz1_top), (x1 - 4.0, y0 + 4.0, fz1_top), (x1 - 4.0, y1 - 4.0, fz1_top), (x0 + 4.0, y1 - 4.0, fz1_top)]
    extra_defs = (
        '    <clipPath id="openTopZClip">\n'
        f'      <polygon points="{c.poly_pts(clip_top)}"/>\n'
        "    </clipPath>"
    )

    zg = z_bot - 14.0
    sh = [(x0 - 16.0, y0 - 16.0, zg), (x1 + 16.0, y0 - 16.0, zg), (x1 + 16.0, y1 + 16.0, zg), (x0 - 16.0, y1 + 16.0, zg)]
    shadow = f'  <polygon points="{c.poly_pts(sh)}" fill="#0f172a" opacity="0.16" filter="url(#softShadow)"/>'

    def vert_span_svg(za: float, zb: float) -> str:
        _, fl, fr = c.box_faces(x0, x1, y0, y1, za, zb)
        zm = (za + zb) * 0.5
        lines = [
            f'    <polygon points="{c.poly_pts(fl)}" fill="url(#ductSide)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
            f'    <polygon points="{c.poly_pts(fr)}" fill="url(#flangeFront)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
        ]
        # Cross-break highlights & creases on front-left wall (y = y1)
        sc = c.iso(0.0, y1, zm)
        s00, s10 = c.iso(x0 + 2.0, y1, zb - 2.0), c.iso(x1 - 2.0, y1, zb - 2.0)
        s11, s01 = c.iso(x1 - 2.0, y1, za + 2.0), c.iso(x0 + 2.0, y1, za + 2.0)
        lines.extend(
            [
                f'    <polygon points="{fmt_pt(s00)} {fmt_pt(s10)} {fmt_pt(sc)}" fill="#ffffff" opacity="0.14"/>',
                f'    <polygon points="{fmt_pt(s01)} {fmt_pt(s11)} {fmt_pt(sc)}" fill="#0f172a" opacity="0.10"/>',
                f'    <line x1="{fmt(s00[0])}" y1="{fmt(s00[1])}" x2="{fmt(s11[0])}" y2="{fmt(s11[1])}" stroke="#64748b" stroke-width="0.9" opacity="0.5"/>',
                f'    <line x1="{fmt(s10[0])}" y1="{fmt(s10[1])}" x2="{fmt(s01[0])}" y2="{fmt(s01[1])}" stroke="#e2e8f0" stroke-width="0.9" opacity="0.5"/>',
            ]
        )
        # Cross-break creases on shaded front-right wall (x = x1)
        rc = c.iso(x1, 0.0, zm)
        r00, r10 = c.iso(x1, y0 + 2.0, zb - 2.0), c.iso(x1, y1 - 2.0, zb - 2.0)
        r11, r01 = c.iso(x1, y1 - 2.0, za + 2.0), c.iso(x1, y0 + 2.0, za + 2.0)
        lines.extend(
            [
                f'    <polygon points="{fmt_pt(r00)} {fmt_pt(r10)} {fmt_pt(rc)}" fill="#ffffff" opacity="0.07"/>',
                f'    <polygon points="{fmt_pt(r01)} {fmt_pt(r11)} {fmt_pt(rc)}" fill="#0f172a" opacity="0.10"/>',
                f'    <line x1="{fmt(r00[0])}" y1="{fmt(r00[1])}" x2="{fmt(r11[0])}" y2="{fmt(r11[1])}" stroke="#334155" stroke-width="0.9" opacity="0.45"/>',
                f'    <line x1="{fmt(r10[0])}" y1="{fmt(r10[1])}" x2="{fmt(r01[0])}" y2="{fmt(r01[1])}" stroke="#94a3b8" stroke-width="0.9" opacity="0.4"/>',
            ]
        )
        return "\n".join(lines)

    # Painter's order from bottom (-Z) to top (+Z)
    duct = [
        '  <g id="vertical-duct">',
        _draw_flange_z(c, x0, x1, y0, y1, z_bot),
        vert_span_svg(z_bot + 3.5, z_fl_lo - 3.5),
        _draw_flange_z(c, x0, x1, y0, y1, z_fl_lo),
        vert_span_svg(z_fl_lo + 3.5, 0.0),
        vert_span_svg(0.0, z_fl_hi - 3.5),
        _draw_flange_z(c, x0, x1, y0, y1, z_fl_hi),
        vert_span_svg(z_fl_hi + 3.5, z_top - 3.5),
        _draw_flange_z_open(c, x0, x1, y0, y1, z_top, "openTopZClip"),
        "  </g>",
    ]

    body = "\n\n".join([shadow, "\n".join(duct)])
    return wrap_svg(
        "Isometric Galvanized HVAC Vertical Blank Ductwork Section",
        "An isometric vector illustration of a vertical enclosed galvanized rectangular HVAC duct riser with bolted horizontal flanges, cross-break sheet-metal creases, and an open top flanged end.",
        "",
        extra_defs,
        body,
    )


# ==============================================================================
# 12. Y Duct Splitter (Right + UP: Straight -X with 45-deg Wye Vertical Rise +Z)
# ==============================================================================
def build_y_splitter_up_svg() -> str:
    """Straight-through (-X, up-left) + 45-degree wye vertical rise (+Z, straight up) with open top flange."""
    c = IsoCanvas()
    w = STD_DUCT_HALF
    y0, y1 = -w, w
    z0, z1 = -w, w
    x_rear, x_front = STD_DUCT_X_REAR, STD_DUCT_X_FRONT
    dx0, dx1 = -w, w
    x_wye1 = 114.0
    z_top = 162.0
    z_knee = z1 + 54.0

    d = StandardDuctLayout(c, duct_x_rear=x_rear, cham_x0=dx0, cham_x1=x_wye1, duct_x_front=x_front, duct_y0=y0, duct_y1=y1, duct_z0=z0, duct_z1=z1)
    fz1_top = z_top + 3.5
    clip_top = [(dx0 + 4.0, y0 + 4.0, fz1_top), (dx1 - 4.0, y0 + 4.0, fz1_top), (dx1 - 4.0, y1 - 4.0, fz1_top), (dx0 + 4.0, y1 - 4.0, fz1_top)]
    extra_defs = (
        d.open_duct_clip_def()
        + '\n    <clipPath id="openTopZClip">\n'
        + f'      <polygon points="{c.poly_pts(clip_top)}"/>\n'
        + "    </clipPath>"
    )

    zg = z0 - 16.0
    sh = [(x_rear - 10, y0 - 12, zg), (x_front + 14, y0 - 12, zg), (x_front + 14, y1 + 14, zg), (x_rear - 10, y1 + 14, zg)]
    shadow = f'  <polygon points="{c.poly_pts(sh)}" fill="#0f172a" opacity="0.14" filter="url(#softShadow)"/>'

    # Rear straight-through outlet arrow exiting back-left along -X
    rear_arrow = (
        '  <g id="rear-airflow-indicators" class="airflow-group" fill="none" stroke-linecap="round">\n'
        + "\n".join(d.stream_arrow_svg((x_rear - 8, 0, 0), (x_rear - 54, 0, 0), "#38bdf8", animated=False, sw=2.6, head_size=7.0))
        + "\n  </g>"
    )

    # Rear straight duct (-X outlet) + main junction horizontal trunk (dx0 .. x_wye1 - 3)
    trunk_back = [
        '  <g id="main-trunk-rear">',
        d.flange_svg(x_rear, 7.0, 8.0, False),
        d.duct_section_svg(x_rear + 3.5, dx0 - 6.0),
        d.flange_svg(dx0 - 3.0, 6.0, 6.0, False),
    ]
    top_j, fl_j, _ = c.box_faces(dx0, x_wye1 - 3.0, y0, y1, z0, z1)
    trunk_back.append(f'    <polygon points="{c.poly_pts(top_j)}" fill="url(#ductTop)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>')
    trunk_back.append(f'    <polygon points="{c.poly_pts(fl_j)}" fill="url(#ductSide)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>')
    # Internal splitter vane indicator (dashed, scooping -X airflow upward into +Z) & manual balancing damper quadrant
    pv1, pv2 = c.iso(x_wye1 - 20, y1, z1 - 20), c.iso(dx0 + 14, y1, z1 - 62)
    trunk_back.append(f'    <line x1="{fmt(pv1[0])}" y1="{fmt(pv1[1])}" x2="{fmt(pv2[0])}" y2="{fmt(pv2[1])}" stroke="#475569" stroke-width="1.2" stroke-dasharray="4 3" opacity="0.7"/>')
    q_x, q_z = (dx0 + x_wye1) * 0.5 - 10.0, 6.0
    qc = c.iso(q_x, y1 + 1.0, q_z)
    trunk_back.append(f'    <g transform="translate({fmt(qc[0])},{fmt(qc[1])}) {c.mat_xz()}">')
    trunk_back.append('      <circle cx="0" cy="0" r="13.5" fill="#64748b" stroke="#1e293b" stroke-width="1.3"/>')
    trunk_back.append('      <path d="M -8,0 A 8,8 0 0 1 8,0" fill="none" stroke="#e2e8f0" stroke-width="1.3" stroke-dasharray="2 2"/>')
    trunk_back.append('      <circle cx="0" cy="0" r="3.8" fill="#cbd5e1" stroke="#1e293b" stroke-width="1.1"/>')
    trunk_back.append("    </g>")
    h1, h2 = c.iso(q_x, y1 + 3.5, q_z), c.iso(q_x - 18.0, y1 + 5.0, q_z + 10.0)
    trunk_back.append(f'    <line x1="{fmt(h1[0])}" y1="{fmt(h1[1])}" x2="{fmt(h2[0])}" y2="{fmt(h2[1])}" stroke="#1e293b" stroke-width="4.4" stroke-linecap="round"/>')
    trunk_back.append(f'    <line x1="{fmt(h1[0])}" y1="{fmt(h1[1])}" x2="{fmt(h2[0])}" y2="{fmt(h2[1])}" stroke="#ef4444" stroke-width="2.5" stroke-linecap="round"/>')
    trunk_back.append("  </g>")

    # Rising +Z 45-degree wye vertical branch beveled on the +X incoming side!
    rise = ['  <g id="vertical-rise-branch">']
    v_fl = [(dx0, y1, z1), (dx0, y1, z_top - 3.5), (dx1, y1, z_top - 3.5), (dx1, y1, z_knee), (x_wye1 - 3.0, y1, z1)]
    v_fr_upper = [(dx1, y0, z_top - 3.5), (dx1, y1, z_top - 3.5), (dx1, y1, z_knee), (dx1, y0, z_knee)]
    wye_ramp = [(dx1, y0, z_knee), (dx1, y1, z_knee), (x_wye1 - 3.0, y1, z1), (x_wye1 - 3.0, y0, z1)]
    rise.append(f'    <polygon points="{c.poly_pts(v_fl)}" fill="url(#ductSide)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>')
    rise.append(f'    <polygon points="{c.poly_pts(v_fr_upper)}" fill="url(#flangeFront)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>')
    rise.append(f'    <polygon points="{c.poly_pts(wye_ramp)}" fill="url(#flangeTop)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>')
    pk1, pk2 = c.iso(dx0, y1, z_knee), c.iso(dx1, y1, z_knee)
    rise.append(f'    <line x1="{fmt(pk1[0])}" y1="{fmt(pk1[1])}" x2="{fmt(pk2[0])}" y2="{fmt(pk2[1])}" stroke="#64748b" stroke-width="1.1" opacity="0.75"/>')
    rise.extend(_splitter_cross_break(c, (dx0 + 2, y1, z_knee - 2), (dx1 - 2, y1, z_knee - 2), (dx1 - 2, y1, z1 + 3), (dx0 + 2, y1, z1 + 3), "#e2e8f0", "#64748b"))
    rise.extend(_splitter_cross_break(c, (dx1 + 3, y0 + 3, z_knee - 3), (dx1 + 3, y1 - 3, z_knee - 3), (x_wye1 - 6, y1 - 3, z1 + 3), (x_wye1 - 6, y0 + 3, z1 + 3), "#f8fafc", "#64748b", 0.45, 0.55))
    rise.append(_draw_flange_z_open(c, dx0, dx1, y0, y1, z_top, "openTopZClip"))
    rise.append("  </g>")

    # Front +X inlet duct drawn AFTER rising branch for exact 3D painter's order
    trunk_front = [
        '  <g id="main-trunk-front">',
        d.flange_svg(x_wye1, 6.0, 6.0, False),
        d.duct_section_svg(x_wye1 + 3.0, x_front - 3.5),
        d.flange_svg(x_front, 7.0, 8.0, True),
        "  </g>",
    ]

    # Front inlet arrow entering along -X + top outlet arrow exiting upward along +Z
    arrows = ['  <g id="airflow-indicators" class="airflow-group" fill="none" stroke-linecap="round">']
    arrows.extend(d.stream_arrow_svg((x_front + 54, 0, 0), (x_front - 4, 0, 0), "#38bdf8", animated=False, sw=2.8, head_size=7.5))
    arrows.extend(d.stream_arrow_svg((0, 0, z_top - 4.0), (0, 0, 252.0), "#38bdf8", animated=False, sw=2.8, head_size=7.5))
    arrows.append("  </g>")

    body = "\n\n".join([shadow, rear_arrow, "\n".join(trunk_back), "\n".join(rise), "\n".join(trunk_front), "\n".join(arrows)])
    return wrap_svg(
        "Isometric Galvanized HVAC Return Duct Splitter",
        "An isometric galvanized rectangular HVAC return duct splitter flowing straight along the -X duct axis with a 45-degree wye vertical rise branch (+Z flow) and an open bolted top flange.",
        "",
        extra_defs,
        body,
    )


# ==============================================================================
# 13. Air Velocity Sensor (Airflow Measuring Station / Thermal Dispersion Array)
# ==============================================================================
def build_air_velocity_sensor_svg() -> str:
    """Isometric AHU cutaway with dual-strut airfoil airflow measuring station & digital FPM transmitter."""
    c = IsoCanvas()
    d = StandardDuctLayout(c, cut_y_back=-32.0)
    xa, xb, y0, y1, z0, z1 = d.inner_bounds

    extra_defs = (
        d.open_duct_clip_def()
        + """
    <linearGradient id="velStrutGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#e0f2fe"/>
      <stop offset="45%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="#0369a1"/>
    </linearGradient>
    <linearGradient id="lcdScreen" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0f172a"/>
      <stop offset="100%" stop-color="#1e293b"/>
    </linearGradient>"""
    )

    sx = -8.0
    py_mount = -46.0

    interior = d.chamber_interior_base(seams=(-58.0, 22.0, 82.0))
    # Static upstream airflow lines approaching the velocity sensor array
    interior.append('    <g class="airflow-group" fill="none" stroke-linecap="round">')
    for sy, sz in [(-24.0, 24.0), (0.0, 0.0), (24.0, -24.0)]:
        interior.extend(
            d.stream_arrow_svg((xa + 6.0, sy, sz), (sx - 18.0, sy, sz), "#38bdf8", animated=False, sw=2.2, head_size=5.6, indent="      ")
        )
    interior.append("    </g>")
    sh = [(sx - 12.0, y0 + 8, z0), (sx + 12.0, y0 + 8, z0), (sx + 12.0, y1 - 8, z0), (sx - 12.0, y1 - 8, z0)]
    interior.append(f'    <polygon points="{c.poly_pts(sh)}" fill="#020617" opacity="0.34"/>')
    interior.append("  </g>")

    # Dual vertical airfoil velocity-sensing probe struts spanning duct height + top manifold header
    sensor = ['  <g id="air-velocity-sensor-array">']
    # Stainless upper conduit stem rising directly through intact roof beneath exterior transmitter
    sensor.extend(c.draw_cylinder_z(sx, py_mount, z1 - 14.0, z1 + 1.0, 5.0, "url(#steelRod)", None, "#0f172a", 1.15))
    # Horizontal stainless collector manifold bar across top connecting both airfoil struts to the roof stem
    sensor.extend(c.draw_box(sx - 4.0, sx + 4.0, py_mount - 3.0, 32.0, z1 - 16.0, z1 - 10.0, "#cbd5e1", "#94a3b8", "#64748b", "#0f172a", 1.1))
    # Horizontal lower stabilizer tie-bar connecting both struts near floor
    sensor.extend(c.draw_box(sx - 3.5, sx + 3.5, -34.0, 32.0, z0 + 6.0, z0 + 11.0, "#94a3b8", "#64748b", "#475569", "#0f172a", 1.0))

    # Two anodized aerodynamic sensing struts (back strut first, front strut second for painter's order!)
    for sy_strut in (-26.0, 24.0):
        sensor.extend(
            c.draw_box(sx - 7.5, sx + 5.5, sy_strut - 4.0, sy_strut + 4.0, z0 + 3.0, z1 - 14.0, "#94a3b8", "url(#velStrutGrad)", "#0284c7", "#0f172a", 1.2)
        )
        # 3 precision upstream thermal-dispersion / Pitot velocity sensing nodes per strut!
        for nz in (26.0, 0.0, -26.0):
            # Upstream sensing barrel projecting slightly into approaching airstream (-X)
            sensor.append(c.draw_cylinder_x(sx - 14.5, sx - 6.5, sy_strut, nz, 3.0, "url(#shaftGrad)", "#0f172a", 1.0, steps=12))
            pn = c.iso(sx - 14.5, sy_strut, nz)
            sensor.append(f'    <circle cx="{fmt(pn[0])}" cy="{fmt(pn[1])}" r="2.7" fill="#38bdf8" stroke="#0f172a" stroke-width="0.9"/>')
            # Front-left status/calibration port ring on strut face
            pp = c.iso(sx - 1.0, sy_strut + 4.3, nz)
            sensor.append(f'    <circle cx="{fmt(pp[0])}" cy="{fmt(pp[1])}" r="2.2" fill="#e0f2fe" stroke="#0f172a" stroke-width="0.8"/>')
    sensor.append("  </g>")

    # Exterior NEMA 4X Digital Air Velocity Transmitter mounted directly above roof penetration
    ext = ['  <g id="air-velocity-transmitter">']
    ext.extend(c.draw_box(sx - 28.0, sx + 28.0, py_mount - 11.0, py_mount + 11.0, d.z1, d.z1 + 4.5, "#94a3b8", "#64748b", "#475569", "#0f172a", 1.2))
    ext.extend(c.draw_box(sx - 25.0, sx + 25.0, py_mount - 9.0, py_mount + 8.0, d.z1 + 4.5, d.z1 + 48.0, "#e2e8f0", "#cbd5e1", "#94a3b8", "#0f172a", 1.4))
    # Cyan top accent bar on housing
    stripe = [
        (sx - 22.0, py_mount + 8.2, d.z1 + 46.0),
        (sx + 22.0, py_mount + 8.2, d.z1 + 46.0),
        (sx + 22.0, py_mount + 8.2, d.z1 + 43.0),
        (sx - 22.0, py_mount + 8.2, d.z1 + 43.0),
    ]
    ext.append(f'    <polygon points="{c.poly_pts(stripe)}" fill="#0ea5e9" stroke="#0f172a" stroke-width="0.7"/>')
    # Side conduit gland
    ext.append(c.draw_cylinder_x(sx + 25.0, sx + 35.0, py_mount, d.z1 + 18.0, 4.0, "#475569", "#0f172a", 1.1))
    # Backlit digital LCD screen displaying "1250 FPM"
    lcd = [
        (sx - 20.5, py_mount + 8.3, d.z1 + 40.5),
        (sx + 20.5, py_mount + 8.3, d.z1 + 40.5),
        (sx + 20.5, py_mount + 8.3, d.z1 + 10.5),
        (sx - 20.5, py_mount + 8.3, d.z1 + 10.5),
    ]
    ext.append(f'    <polygon points="{c.poly_pts(lcd)}" fill="url(#lcdScreen)" stroke="#334155" stroke-width="1.2" stroke-linejoin="round"/>')
    lc = c.iso(sx, py_mount + 8.6, d.z1 + 25.5)
    ext.append(f'    <g transform="translate({fmt(lc[0])},{fmt(lc[1])}) {c.mat_xz()}">')
    ext.append('      <text x="0" y="-1.5" text-anchor="middle" font-family="ui-monospace,monospace" font-size="11.0" font-weight="800" fill="#38bdf8">1250</text>')
    ext.append('      <line x1="-16" y1="2.5" x2="16" y2="2.5" stroke="#334155" stroke-width="0.9"/>')
    # Stylized airflow wave icon + FPM unit label
    ext.append('      <path d="M -15,8.0 Q -12,5.5 -9,8.0 T -3,8.0" fill="none" stroke="#22c55e" stroke-width="1.6" stroke-linecap="round"/>')
    ext.append('      <text x="8.0" y="11.2" text-anchor="middle" font-family="ui-monospace,monospace" font-size="8.2" font-weight="700" fill="#22c55e">FPM</text>')
    ext.append("    </g>")
    ext.append("  </g>")

    body = "\n\n".join(
        [
            d.ground_shadow(),
            d.rear_duct_svg(),
            "\n".join(interior),
            "\n".join(sensor),
            d.cutaway_shell_svg(),
            "\n".join(ext),
            d.front_duct_svg(),
        ]
    )

    return wrap_svg(
        "Isometric AHU Cutaway with Air Velocity Sensor",
        "An isometric cutaway galvanized HVAC duct containing a dual-strut aerodynamic airflow measuring station with thermal-dispersion velocity sensing nodes connected to a top-mounted digital FPM air velocity transmitter.",
        "",
        extra_defs,
        body,
    )


# ==============================================================================
# 14. Filters (Deep-Pleated MERV Filter Bank with Differential Pressure Gauge)
# ==============================================================================
def build_filter_bank_svg() -> str:
    """Isometric AHU cutaway with modular deep-pleated MERV air filter rack and top filter ΔP gauge."""
    c = IsoCanvas()
    d = StandardDuctLayout(c)
    xa, xb, y0, y1, z0, z1 = d.inner_bounds

    extra_defs = (
        d.open_duct_clip_def()
        + """
    <linearGradient id="filterPleatLight" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="100%" stop-color="#e2e8f0"/>
    </linearGradient>
    <linearGradient id="filterPleatShade" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#cbd5e1"/>
      <stop offset="100%" stop-color="#94a3b8"/>
    </linearGradient>
    <linearGradient id="gaugeBezel" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#64748b"/>
      <stop offset="50%" stop-color="#334155"/>
      <stop offset="100%" stop-color="#0f172a"/>
    </linearGradient>
    <radialGradient id="gaugeFace" cx="45%" cy="40%" r="60%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="80%" stop-color="#e2e8f0"/>
      <stop offset="100%" stop-color="#cbd5e1"/>
    </radialGradient>"""
    )

    fx0, fx1 = -26.0, 14.0
    fy0, fy1 = y0 + 2.0, y1 - 2.0
    fz0, fz1 = z0 + 2.0, z1 - 2.0

    interior = d.chamber_interior_base(seams=(-66.0, 56.0))
    interior.append('    <g class="airflow-group" fill="none" stroke-linecap="round">')
    for sy, sz in [(-20.0, 22.0), (0.0, 0.0), (20.0, -22.0)]:
        interior.extend(
            d.stream_arrow_svg((xa + 6.0, sy, sz), (fx0 - 6.0, sy, sz), "#94a3b8", animated=False, sw=2.3, head_size=5.6, indent="      ")
        )
    interior.append("    </g>")
    sh = [(fx0 - 6.0, cy_s, z0) for cy_s in (fy0,)] + [(fx1 + 12.0, fy0, z0), (fx1 + 12.0, fy1, z0), (fx0 - 6.0, fy1, z0)]
    interior.append(f'    <polygon points="{c.poly_pts(sh)}" fill="#020617" opacity="0.40"/>')
    interior.append("  </g>")

    # Filter holding frame & deep-pleated 2-tier MERV filter cartridges
    filt = ['  <g id="filter-bank-assembly">']
    # Outer galvanized holding rack casing
    filt.extend(c.draw_box(fx0, fx1, fy0, fy1, fz0, fz1, "#cbd5e1", "#94a3b8", "#475569", "#0f172a", 1.4))

    # Recessed dark filter bay aperture on front-right face (x = fx1)
    bay_y0, bay_y1 = fy0 + 5.0, fy1 - 5.0
    bay_z0, bay_z1 = fz0 + 5.0, fz1 - 5.0
    bay_rect = [(fx1, bay_y0, bay_z1), (fx1, bay_y1, bay_z1), (fx1, bay_y1, bay_z0), (fx1, bay_y0, bay_z0)]
    filt.append(f'    <polygon points="{c.poly_pts(bay_rect)}" fill="#1e293b" stroke="#0f172a" stroke-width="1.2"/>')

    # Crisp accordion-pleated MERV-13 filter media inside upper & lower modular filter cells!
    n_pleats = 10
    dy_pleat = (bay_y1 - bay_y0) / n_pleats
    pleat_depth = 10.0  # Deep V-fold pocket depth along -X
    tiers = [(bay_z0 + 2.0, -3.0), (3.0, bay_z1 - 2.0)]
    for tz0, tz1 in tiers:
        for i in range(n_pleats):
            ya = bay_y0 + i * dy_pleat
            ym = ya + dy_pleat * 0.5
            yb = ya + dy_pleat
            # Shaded slope (ya -> ym going deeper to fx1 - pleat_depth)
            p_shade = [(fx1 - 1.0, ya, tz1), (fx1 - pleat_depth, ym, tz1), (fx1 - pleat_depth, ym, tz0), (fx1 - 1.0, ya, tz0)]
            # Bright sunlit slope (ym -> yb coming back out to fx1 - 1.0)
            p_light = [(fx1 - pleat_depth, ym, tz1), (fx1 - 1.0, yb, tz1), (fx1 - 1.0, yb, tz0), (fx1 - pleat_depth, ym, tz0)]
            filt.append(f'    <polygon points="{c.poly_pts(p_shade)}" fill="url(#filterPleatShade)" stroke="#475569" stroke-width="0.7" stroke-linejoin="round"/>')
            filt.append(f'    <polygon points="{c.poly_pts(p_light)}" fill="url(#filterPleatLight)" stroke="#64748b" stroke-width="0.7" stroke-linejoin="round"/>')
        # Subtle galvanized horizontal wire support bars across pleated media face
        for frac in (0.28, 0.52, 0.76):
            wz = tz0 + (tz1 - tz0) * frac
            w1, w2 = c.iso(fx1 - 0.5, bay_y0 + 1.0, wz), c.iso(fx1 - 0.5, bay_y1 - 1.0, wz)
            filt.append(f'    <line x1="{fmt(w1[0])}" y1="{fmt(w1[1])}" x2="{fmt(w2[0])}" y2="{fmt(w2[1])}" stroke="#64748b" stroke-width="1.0" opacity="0.55"/>')

    # Horizontal galvanized center holding mullion & spring retaining clips between upper/lower filter cartridges
    mull = [(fx1 + 0.3, bay_y0 - 1.0, 3.0), (fx1 + 0.3, bay_y1 + 1.0, 3.0), (fx1 + 0.3, bay_y1 + 1.0, -3.0), (fx1 + 0.3, bay_y0 - 1.0, -3.0)]
    filt.append(f'    <polygon points="{c.poly_pts(mull)}" fill="#94a3b8" stroke="#0f172a" stroke-width="1.2" stroke-linejoin="round"/>')
    # Vertical center divider & cartridge retainer clips
    vdiv = [(fx1 + 0.4, -2.5, bay_z1 + 1.0), (fx1 + 0.4, 2.5, bay_z1 + 1.0), (fx1 + 0.4, 2.5, bay_z0 - 1.0), (fx1 + 0.4, -2.5, bay_z0 - 1.0)]
    filt.append(f'    <polygon points="{c.poly_pts(vdiv)}" fill="#cbd5e1" stroke="#0f172a" stroke-width="1.1" stroke-linejoin="round"/>')
    for cy_clip, cz_clip in [(-32.0, 0.0), (32.0, 0.0), (0.0, 28.0), (0.0, -28.0)]:
        pc = c.iso(fx1 + 0.8, cy_clip, cz_clip)
        filt.append(f'    <circle cx="{fmt(pc[0])}" cy="{fmt(pc[1])}" r="2.2" fill="#f8fafc" stroke="#0f172a" stroke-width="0.9"/>')

    # Front-left side-access filter pull tracks & cartridge grip handles (y = fy1)
    for cz_h in (-28.0, 28.0):
        slot = [(fx0 + 7.0, fy1 + 0.3, cz_h + 15.0), (fx1 - 7.0, fy1 + 0.3, cz_h + 15.0), (fx1 - 7.0, fy1 + 0.3, cz_h - 15.0), (fx0 + 7.0, fy1 + 0.3, cz_h - 15.0)]
        filt.append(f'    <polygon points="{c.poly_pts(slot)}" fill="#cbd5e1" stroke="#1e293b" stroke-width="1.1" stroke-linejoin="round"/>')
        h_top = c.iso((fx0 + fx1) * 0.5, fy1 + 2.2, cz_h + 7.0)
        h_bot = c.iso((fx0 + fx1) * 0.5, fy1 + 2.2, cz_h - 7.0)
        filt.append(f'    <line x1="{fmt(h_top[0])}" y1="{fmt(h_top[1])}" x2="{fmt(h_bot[0])}" y2="{fmt(h_bot[1])}" stroke="#0f172a" stroke-width="4.2" stroke-linecap="round"/>')
        filt.append(f'    <line x1="{fmt(h_top[0])}" y1="{fmt(h_top[1])}" x2="{fmt(h_bot[0])}" y2="{fmt(h_bot[1])}" stroke="#f59e0b" stroke-width="2.1" stroke-linecap="round"/>')
    filt.append("  </g>")

    # Clean filtered downstream airflow arrows
    plenum_flow = ['  <g id="plenum-airflow" class="airflow-group" fill="none" stroke-linecap="round">']
    for sy, sz, x_end in [(-20.0, 22.0, 72.0), (0.0, 0.0, 76.0), (20.0, -22.0, 80.0)]:
        plenum_flow.extend(
            d.stream_arrow_svg((fx1 + 8.0, sy, sz), (x_end, sy, sz), "#38bdf8", animated=False, sw=2.5, head_size=6.2)
        )
    plenum_flow.append("  </g>")

    # Top-mounted Filter Differential Pressure (ΔP) Gauge straddling upstream & downstream taps
    gy = -52.0
    gx0, gx1 = -24.0, 16.0
    gxc = (gx0 + gx1) * 0.5
    ext = ['  <g id="filter-dp-gauge">']
    for tx, tcol, side_x in [(fx0 - 16.0, "#ef4444", gx0 + 2.0), (fx1 + 16.0, "#3b82f6", gx1 - 2.0)]:
        pt_b = c.iso(tx, gy, d.z1)
        ext.append(
            f'    <g transform="translate({fmt(pt_b[0])},{fmt(pt_b[1])}) {c.mat_xy()}">'
            f'<circle cx="0" cy="0" r="5.5" fill="#64748b" stroke="#0f172a" stroke-width="1.0"/></g>'
        )
        p0 = c.iso(tx, gy, d.z1 + 3.0)
        pc1 = c.iso(tx, gy + 2.0, d.z1 + 22.0)
        pc2 = c.iso(side_x, gy + 2.0, d.z1 + 22.0)
        p1 = c.iso(side_x, gy, d.z1 + 20.0)
        td = f"M {fmt_pt(p0)} C {fmt_pt(pc1)} {fmt_pt(pc2)} {fmt_pt(p1)}"
        ext.append(f'    <path d="{td}" fill="none" stroke="#0f172a" stroke-width="4.4" stroke-linecap="round"/>')
        ext.append(f'    <path d="{td}" fill="none" stroke="{tcol}" stroke-width="2.4" stroke-linecap="round"/>')
    ext.extend(c.draw_box(gxc - 8.0, gxc + 8.0, gy - 4.0, gy + 4.0, d.z1, d.z1 + 8.0, "#64748b", "#475569", "#334155", "#0f172a", 1.1))
    ext.extend(c.draw_box(gx0, gx1, gy - 8.0, gy + 7.0, d.z1 + 8.0, d.z1 + 46.0, "#94a3b8", "#64748b", "#475569", "#0f172a", 1.3))
    gc = c.iso(gxc, gy + 7.4, d.z1 + 27.0)
    ext.append(f'    <g transform="translate({fmt(gc[0])},{fmt(gc[1])}) {c.mat_xz()}">')
    ext.append('      <circle cx="0" cy="0" r="14.8" fill="url(#gaugeBezel)" stroke="#0f172a" stroke-width="1.3"/>')
    ext.append('      <circle cx="0" cy="0" r="11.2" fill="url(#gaugeFace)" stroke="#475569" stroke-width="0.9"/>')
    # Green (clean) -> Amber -> Red (dirty filter) scale arc!
    ext.append('      <path d="M -7.8,4.6 A 9.1,9.1 0 0 1 -2.5,-8.7" fill="none" stroke="#22c55e" stroke-width="2.4" stroke-linecap="round"/>')
    ext.append('      <path d="M -2.5,-8.7 A 9.1,9.1 0 0 1 5.0,-7.6" fill="none" stroke="#f59e0b" stroke-width="2.4" stroke-linecap="round"/>')
    ext.append('      <path d="M 5.0,-7.6 A 9.1,9.1 0 0 1 7.8,4.6" fill="none" stroke="#ef4444" stroke-width="2.4" stroke-linecap="round"/>')
    ext.append('      <line x1="0" y1="0" x2="-4.6" y2="-5.4" stroke="#0f172a" stroke-width="1.8" stroke-linecap="round"/>')
    ext.append('      <circle cx="0" cy="0" r="2.1" fill="#0f172a"/>')
    ext.append("    </g>")
    ext.append("  </g>")

    body = "\n\n".join(
        [
            d.ground_shadow(),
            d.rear_duct_svg(),
            "\n".join(interior),
            "\n".join(filt),
            "\n".join(plenum_flow),
            d.cutaway_shell_svg(),
            "\n".join(ext),
            d.front_duct_svg(),
        ]
    )

    return wrap_svg(
        "Isometric AHU Cutaway with Pleated Filter Bank",
        "An isometric cutaway galvanized HVAC duct containing a modular deep-pleated MERV air filter rack with side-access pull handles and a top-mounted differential pressure dirty-filter gauge.",
        "",
        extra_defs,
        body,
    )


# ==============================================================================
# 15. Vertical Louvered Damper (Animated True-90deg Horizontal Blade Modulation)
# ==============================================================================
def build_vertical_louvered_damper_svg() -> str:
    """Vertical isometric cutaway galvanized duct with animated 4-blade louvered damper, external linkage, and side actuator."""
    c = IsoCanvas()
    d = StandardDuctLayout(c)
    s = c.scale
    w = STD_DUCT_HALF
    x0, x1 = -w, w
    y0, y1 = -w, w
    z_bot, z_top = -162.0, 162.0
    z_ch0, z_ch1 = -104.0, 104.0
    cut_z0, cut_z1 = -86.0, 86.0
    cut_x, cut_y = -44.0, -44.0
    t = 3.2

    # True 90-degree 3D isometric louver rotation around +Y pivot axles inside vertical duct:
    # OPEN   = -90.0deg (truly vertical blades aligned with +Z airflow, shaded front faces visible)
    # MID    = -45.0deg (clean edge-on transition across the isometric sightline)
    # CLOSED =   0.0deg (truly horizontal blades sealing wall-to-wall, sunlit top faces visible)
    th_open = -90.0
    th_closed = 0.0

    ix0, ix1 = x0 + t, x1 - t
    iy0, iy1 = y0 + t, y1 - t
    za, zb = z_ch0 + 3.5, z_ch1 - 3.5

    fx0, fx1 = ix0 + 1.5, ix1 - 1.5
    fy0, fy1 = iy0 + 1.5, iy1 - 1.5
    dz0, dz1 = -15.0, 15.0
    frame_t = 5.5
    blade_len = (fy1 - frame_t) - (fy0 + frame_t)
    blade_xs = [-40.35, -13.45, 13.45, 40.35]
    blade_chord = 27.0
    r_crank = 9.5

    top_kf, front_kf, edge_kf, crank_kf, link_kf = _build_louver_90_keyframes(
        s, th_open, th_closed, blade_chord, r_crank
    )
    style = _louver_90_style(top_kf, front_kf, edge_kf, crank_kf, link_kf, cls_prefix="v", kf_prefix="v")

    fz1_top = z_top + 3.5
    clip_top = [(x0 + 4.0, y0 + 4.0, fz1_top), (x1 - 4.0, y0 + 4.0, fz1_top), (x1 - 4.0, y1 - 4.0, fz1_top), (x0 + 4.0, y1 - 4.0, fz1_top)]
    extra_defs = (
        '    <clipPath id="openTopZClip">\n'
        f'      <polygon points="{c.poly_pts(clip_top)}"/>\n'
        "    </clipPath>\n"
        + _louver_90_defs(blade_len, blade_chord)
    )

    def vert_span_svg(z_a: float, z_b: float) -> str:
        _, fl, fr = c.box_faces(x0, x1, y0, y1, z_a, z_b)
        zm = (z_a + z_b) * 0.5
        lines = [
            f'    <polygon points="{c.poly_pts(fl)}" fill="url(#ductSide)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
            f'    <polygon points="{c.poly_pts(fr)}" fill="url(#flangeFront)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>',
        ]
        sc = c.iso(0.0, y1, zm)
        s00, s10 = c.iso(x0 + 2.0, y1, z_b - 2.0), c.iso(x1 - 2.0, y1, z_b - 2.0)
        s11, s01 = c.iso(x1 - 2.0, y1, z_a + 2.0), c.iso(x0 + 2.0, y1, z_a + 2.0)
        lines.extend(
            [
                f'    <polygon points="{fmt_pt(s00)} {fmt_pt(s10)} {fmt_pt(sc)}" fill="#ffffff" opacity="0.14"/>',
                f'    <polygon points="{fmt_pt(s01)} {fmt_pt(s11)} {fmt_pt(sc)}" fill="#0f172a" opacity="0.10"/>',
                f'    <line x1="{fmt(s00[0])}" y1="{fmt(s00[1])}" x2="{fmt(s11[0])}" y2="{fmt(s11[1])}" stroke="#64748b" stroke-width="0.9" opacity="0.5"/>',
                f'    <line x1="{fmt(s10[0])}" y1="{fmt(s10[1])}" x2="{fmt(s01[0])}" y2="{fmt(s01[1])}" stroke="#e2e8f0" stroke-width="0.9" opacity="0.5"/>',
            ]
        )
        rc = c.iso(x1, 0.0, zm)
        r00, r10 = c.iso(x1, y0 + 2.0, z_b - 2.0), c.iso(x1, y1 - 2.0, z_b - 2.0)
        r11, r01 = c.iso(x1, y1 - 2.0, z_a + 2.0), c.iso(x1, y0 + 2.0, z_a + 2.0)
        lines.extend(
            [
                f'    <polygon points="{fmt_pt(r00)} {fmt_pt(r10)} {fmt_pt(rc)}" fill="#ffffff" opacity="0.07"/>',
                f'    <polygon points="{fmt_pt(r01)} {fmt_pt(r11)} {fmt_pt(rc)}" fill="#0f172a" opacity="0.10"/>',
                f'    <line x1="{fmt(r00[0])}" y1="{fmt(r00[1])}" x2="{fmt(r11[0])}" y2="{fmt(r11[1])}" stroke="#334155" stroke-width="0.9" opacity="0.45"/>',
                f'    <line x1="{fmt(r10[0])}" y1="{fmt(r10[1])}" x2="{fmt(r01[0])}" y2="{fmt(r01[1])}" stroke="#94a3b8" stroke-width="0.9" opacity="0.4"/>',
            ]
        )
        return "\n".join(lines)

    zg = z_bot - 14.0
    sh = [(x0 - 16.0, y0 - 16.0, zg), (x1 + 16.0, y0 - 16.0, zg), (x1 + 16.0, y1 + 16.0, zg), (x0 - 16.0, y1 + 16.0, zg)]
    shadow = f'  <polygon points="{c.poly_pts(sh)}" fill="#0f172a" opacity="0.16" filter="url(#softShadow)"/>'

    lower_duct = "\n".join(
        [
            '  <g id="lower-duct">',
            _draw_flange_z(c, x0, x1, y0, y1, z_bot),
            vert_span_svg(z_bot + 3.5, z_ch0 - 3.5),
            _draw_flange_z(c, x0, x1, y0, y1, z_ch0),
            "  </g>",
        ]
    )

    # Vertical chamber interior (back-left wall x=ix0, back-right wall y=iy0, bottom passage z=za)
    interior = [
        '  <g id="chamber-interior">',
        f'    <polygon points="{c.poly_pts([(ix0, iy0, zb), (ix0, iy1, zb), (ix0, iy1, za), (ix0, iy0, za)])}" fill="url(#rearPassageGrad)" stroke="#0f172a" stroke-width="1.3"/>',
        f'    <polygon points="{c.poly_pts([(ix0, iy0, zb), (ix1, iy0, zb), (ix1, iy0, za), (ix0, iy0, za)])}" fill="url(#chamberBackWall)" stroke="#0f172a" stroke-width="1.3"/>',
        f'    <polygon points="{c.poly_pts([(ix0, iy0, za), (ix1, iy0, za), (ix1, iy1, za), (ix0, iy1, za)])}" fill="url(#chamberFloor)" stroke="#0f172a" stroke-width="1.3"/>',
    ]
    for rz in (-50.0, 50.0):
        p1, p2, p3 = c.iso(ix0, iy1, rz), c.iso(ix0, iy0, rz), c.iso(ix1, iy0, rz)
        interior.append(f'    <line x1="{fmt(p1[0])}" y1="{fmt(p1[1])}" x2="{fmt(p2[0])}" y2="{fmt(p2[1])}" stroke="#334155" stroke-width="1.0" opacity="0.6"/>')
        interior.append(f'    <line x1="{fmt(p2[0])}" y1="{fmt(p2[1])}" x2="{fmt(p3[0])}" y2="{fmt(p3[1])}" stroke="#475569" stroke-width="1.0" opacity="0.55"/>')

    # Modulated downstream airflow exiting underside of damper downward into lower chamber
    interior.append('    <g class="airflow-group airflow-modulated" fill="none" stroke-linecap="round">')
    for sx_a, sy_a, delay in [(-24.0, 18.0, "0s"), (0.0, 0.0, "-0.35s"), (24.0, -18.0, "-0.7s")]:
        interior.extend(
            d.stream_arrow_svg((sx_a, sy_a, dz0 - 6.0), (sx_a, sy_a, -82.0), "#38bdf8", delay, sw=2.4, head_size=5.8, indent="      ")
        )
    interior.append("    </g>")
    interior.append("  </g>")

    # Horizontal louvered damper rack inside vertical duct (z in [dz0, dz1])
    damper = ['  <g id="vertical-louvered-damper">']
    # Back-left and back-right damper frame rails
    damper.extend(c.draw_box(fx0, fx0 + frame_t, fy0, fy1, dz0, dz1, "#94a3b8", "#64748b", "#475569", "#0f172a", 1.2))
    damper.extend(c.draw_box(fx0, fx1, fy0, fy0 + frame_t, dz0, dz1, "#94a3b8", "#64748b", "#475569", "#0f172a", 1.2))

    # Deep dark aperture backing at z = dz0 + 0.5 so open passages read with strong contrast
    ap_back = [
        (fx0 + frame_t, fy0 + frame_t, dz0 + 0.5),
        (fx1 - frame_t, fy0 + frame_t, dz0 + 0.5),
        (fx1 - frame_t, fy1 - frame_t, dz0 + 0.5),
        (fx0 + frame_t, fy1 - frame_t, dz0 + 0.5),
    ]
    damper.append(f'    <polygon points="{c.poly_pts(ap_back)}" fill="#060c18" opacity="0.90"/>')

    # 4 exact-3D louver blades sweeping true -90deg (vertical OPEN) <-> 0deg (horizontal CLOSED)
    mat_blade_base = f"matrix({fmt5(-COS30 * s)} {fmt5(SIN30 * s)} {fmt5(-SIN30 * s)} {fmt5(-COS30 * s)} 0 0)"
    mat_xz = c.mat_xz()
    for idx, bx in enumerate(blade_xs):
        pc = c.iso(bx, 0.0, 0.0)
        p_l = c.iso(bx, fy0 + frame_t + 0.5, 0.0)
        p_r = c.iso(bx, fy1 - frame_t - 0.5, 0.0)
        damper.append(f'    <g id="damper-blade-{idx + 1}">')
        damper.append(
            f'      <g transform="translate({fmt(pc[0])},{fmt(pc[1])}) {mat_blade_base}">'
            f'<g class="vlouver-top"><use href="#louverTopGeom"/></g>'
            f'<g class="vlouver-front"><use href="#louverFrontGeom"/></g></g>'
        )
        # 3D metallic leading-edge rim tracking the exact circular +chord/2 arc across -90deg <-> 0deg
        damper.append('      <g class="vlouver-edge">')
        damper.append(
            f'        <line x1="{fmt(p_l[0])}" y1="{fmt(p_l[1])}" x2="{fmt(p_r[0])}" y2="{fmt(p_r[1])}" '
            f'stroke="#0f172a" stroke-width="3.6" stroke-linecap="round"/>'
        )
        damper.append(
            f'        <line x1="{fmt(p_l[0])}" y1="{fmt(p_l[1])}" x2="{fmt(p_r[0])}" y2="{fmt(p_r[1])}" '
            f'stroke="#f1f5f9" stroke-width="1.5" stroke-linecap="round" opacity="0.92"/>'
        )
        damper.append("      </g>")
        # Rotating 3D airfoil end-cap on the visible back-right inner frame rail showing exact blade angle
        damper.append(
            f'      <g transform="translate({fmt(p_l[0])},{fmt(p_l[1])}) {mat_xz}">'
            f'<g class="vcrank-arm"><use href="#bladeCapGeom"/></g></g>'
        )
        damper.append("    </g>")

    # Pass-through cyan airflow streaks descending between vertical blades when OPEN (fade out when CLOSED)
    damper.append('    <g class="airflow-group airflow-modulated" fill="none" stroke-linecap="round">')
    for sx_a, sy_a, delay in [(-26.9, 18.0, "-0.1s"), (0.0, 0.0, "-0.45s"), (26.9, -18.0, "-0.8s")]:
        p_in, p_out = c.iso(sx_a, sy_a, dz1 + 5.0), c.iso(sx_a, sy_a, dz0 + 2.0)
        dd = f"M {fmt_pt(p_in)} L {fmt_pt(p_out)}"
        damper.append(f'      <path d="{dd}" class="airflow-line" style="animation-delay:{delay}" stroke="#38bdf8" stroke-width="2.4" opacity="0.82"/>')
    damper.append("    </g>")

    # Front-left and front-right damper frame rails
    damper.extend(c.draw_box(fx0, fx1, fy1 - frame_t, fy1, dz0, dz1, "#cbd5e1", "#94a3b8", "#64748b", "#0f172a", 1.2))
    damper.extend(c.draw_box(fx1 - frame_t, fx1, fy0, fy1, dz0, dz1, "#cbd5e1", "#94a3b8", "#475569", "#0f172a", 1.2))

    # External animated crank arms & horizontal orange linkage bar sweeping true -90deg <-> 0deg!
    dx_t0 = r_crank * math.cos(math.radians(th_open))
    dz_t0 = -r_crank * math.sin(math.radians(th_open))
    bar_l = c.iso(blade_xs[0] + dx_t0, fy1 + 1.0, dz_t0)
    bar_r = c.iso(blade_xs[-1] + dx_t0, fy1 + 1.0, dz_t0)
    damper.append('    <g id="damper-external-linkage">')
    for bx in blade_xs:
        pr = c.iso(bx, fy1 + 0.8, 0.0)
        damper.append(f'      <g transform="translate({fmt(pr[0])},{fmt(pr[1])}) {mat_xz}">')
        damper.append('        <circle cx="0" cy="0" r="3.4" fill="#cbd5e1" stroke="#0f172a" stroke-width="1.0"/>')
        damper.append('        <g class="vcrank-arm">')
        damper.append('          <line x1="0" y1="0" x2="9.5" y2="0" stroke="#0f172a" stroke-width="3.8" stroke-linecap="round"/>')
        damper.append('          <line x1="0" y1="0" x2="9.5" y2="0" stroke="#f8fafc" stroke-width="1.9" stroke-linecap="round"/>')
        damper.append('          <circle cx="9.5" cy="0" r="1.8" fill="#fb923c" stroke="#0f172a" stroke-width="0.7"/>')
        damper.append("        </g>")
        damper.append('        <circle cx="0" cy="0" r="1.4" fill="#0f172a"/>')
        damper.append("      </g>")
    damper.append('      <g class="vlinkage-bar">')
    damper.append(f'        <line x1="{fmt(bar_l[0])}" y1="{fmt(bar_l[1])}" x2="{fmt(bar_r[0])}" y2="{fmt(bar_r[1])}" stroke="#0f172a" stroke-width="4.2" stroke-linecap="round"/>')
    damper.append(f'        <line x1="{fmt(bar_l[0])}" y1="{fmt(bar_l[1])}" x2="{fmt(bar_r[0])}" y2="{fmt(bar_r[1])}" stroke="#fb923c" stroke-width="2.1" stroke-linecap="round"/>')
    for bx in blade_xs:
        pp = c.iso(bx + dx_t0, fy1 + 1.0, dz_t0)
        damper.append(f'        <circle cx="{fmt(pp[0])}" cy="{fmt(pp[1])}" r="1.7" fill="#fef08a" stroke="#0f172a" stroke-width="0.7"/>')
    damper.append("      </g>")
    damper.append("    </g>")
    damper.append("  </g>")

    # Continuous upstream airflow descending from upper cutaway chamber onto damper
    plenum_flow = ['  <g id="plenum-airflow" class="airflow-group" fill="none" stroke-linecap="round">']
    for sx_a, sy_a, delay in [(-24.0, 18.0, "0s"), (0.0, 0.0, "-0.35s"), (24.0, -18.0, "-0.7s")]:
        plenum_flow.extend(
            d.stream_arrow_svg((sx_a, sy_a, 80.0), (sx_a, sy_a, dz1 + 6.0), "#38bdf8", delay, sw=2.7, head_size=6.6)
        )
    plenum_flow.append("  </g>")

    # Foreground vertical corner cutaway shell (front-left y=y1 & front-right x=x1 C-frames + beveled cut lips)
    shell = ['  <g id="duct-cutaway-shell">']
    # Exposed beveled cut lips (top underside, bottom sill, left vertical edge, right vertical edge)
    shell.append(f'    <polygon points="{c.poly_pts([(cut_x, y1 - t, cut_z0), (x1 - t, y1 - t, cut_z0), (x1, y1, cut_z0), (cut_x, y1, cut_z0)])}" fill="#f8fafc" stroke="#1e293b" stroke-width="1.2" stroke-linejoin="round"/>')
    shell.append(f'    <polygon points="{c.poly_pts([(x1 - t, cut_y, cut_z0), (x1, cut_y, cut_z0), (x1, y1, cut_z0), (x1 - t, y1 - t, cut_z0)])}" fill="#e2e8f0" stroke="#1e293b" stroke-width="1.2" stroke-linejoin="round"/>')
    shell.append(f'    <polygon points="{c.poly_pts([(cut_x, y1 - t, cut_z1), (cut_x, y1, cut_z1), (cut_x, y1, cut_z0), (cut_x, y1 - t, cut_z0)])}" fill="#cbd5e1" stroke="#1e293b" stroke-width="1.2" stroke-linejoin="round"/>')
    shell.append(f'    <polygon points="{c.poly_pts([(x1 - t, cut_y, cut_z1), (x1, cut_y, cut_z1), (x1, cut_y, cut_z0), (x1 - t, cut_y, cut_z0)])}" fill="#94a3b8" stroke="#1e293b" stroke-width="1.2" stroke-linejoin="round"/>')
    # Outer galvanized front-left C-frame (y = y1)
    fl_frame = [(x0, y1, zb), (x1, y1, zb), (x1, y1, cut_z1), (cut_x, y1, cut_z1), (cut_x, y1, cut_z0), (x1, y1, cut_z0), (x1, y1, za), (x0, y1, za)]
    shell.append(f'    <polygon points="{c.poly_pts(fl_frame)}" fill="url(#ductSide)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>')
    # Outer galvanized front-right C-frame (x = x1)
    fr_frame = [(x1, y0, zb), (x1, y1, zb), (x1, y1, cut_z1), (x1, cut_y, cut_z1), (x1, cut_y, cut_z0), (x1, y1, cut_z0), (x1, y1, za), (x1, y0, za)]
    shell.append(f'    <polygon points="{c.poly_pts(fr_frame)}" fill="url(#flangeFront)" stroke="#1e293b" stroke-width="1.6" stroke-linejoin="round"/>')
    # Crisp specular highlight along cut perimeter
    shell.append(f'    <path d="{c.path_pts([(x1, y1, cut_z1), (cut_x, y1, cut_z1), (cut_x, y1, cut_z0), (x1, y1, cut_z0)], False)}" fill="none" stroke="#f8fafc" stroke-width="1.4" opacity="0.85"/>')
    shell.append(f'    <path d="{c.path_pts([(x1, y1, cut_z1), (x1, cut_y, cut_z1), (x1, cut_y, cut_z0), (x1, y1, cut_z0)], False)}" fill="none" stroke="#cbd5e1" stroke-width="1.3" opacity="0.75"/>')
    # Subtle structural rivets on the intact vertical pillars
    for rz in (-64.0, -22.0, 22.0, 64.0):
        sp = c.iso(x0 + 9.0, y1, rz)
        shell.append(f'    <circle cx="{fmt(sp[0])}" cy="{fmt(sp[1])}" r="1.5" fill="#e2e8f0" stroke="#1e293b" stroke-width="0.7"/>')
    shell.append("  </g>")

    # Side-mounted rotary damper actuator on intact front-right vertical pillar (x in [x1, x1 + 24], y in [-62, -40], z in [-20, +20])
    mat_yz = c.mat_yz()
    act = ['  <g id="damper-actuator">']
    act.extend(c.draw_box(x1, x1 + 22.0, -63.0, -40.0, -20.0, 20.0, "url(#actuatorOrange)", "#c2410c", "#9a3412", "#0f172a", 1.3))
    g_plate = [(x1 + 22.3, -59.5, 16.0), (x1 + 22.3, -43.5, 16.0), (x1 + 22.3, -43.5, -16.0), (x1 + 22.3, -59.5, -16.0)]
    act.append(f'    <polygon points="{c.poly_pts(g_plate)}" fill="#0f172a" stroke="#1e293b" stroke-width="1.0"/>')
    ac_pt = c.iso(x1 + 22.7, -51.5, 1.5)
    act.append(f'    <g transform="translate({fmt(ac_pt[0])},{fmt(ac_pt[1])}) {mat_yz}">')
    act.append('      <circle cx="0" cy="0" r="8.8" fill="#1e293b" stroke="#64748b" stroke-width="1.0"/>')
    act.append('      <path d="M -6.4,-4.6 A 7.8,7.8 0 0 1 0,-7.8" fill="none" stroke="#22c55e" stroke-width="2.4" stroke-linecap="round"/>')
    act.append('      <path d="M 0,-7.8 A 7.8,7.8 0 0 1 6.4,-4.6" fill="none" stroke="#ef4444" stroke-width="2.4" stroke-linecap="round"/>')
    act.append('      <circle class="led-open" cx="-5.5" cy="11.2" r="2.1" fill="#22c55e" stroke="#0f172a" stroke-width="0.6"/>')
    act.append('      <circle class="led-closed" cx="5.5" cy="11.2" r="2.1" fill="#ef4444" stroke="#0f172a" stroke-width="0.6"/>')
    act.append('      <g class="actuator-arm">')
    act.append('        <line x1="0" y1="2.4" x2="0" y2="-8.6" stroke="#f8fafc" stroke-width="3.0" stroke-linecap="round"/>')
    act.append('        <circle cx="0" cy="-7.4" r="1.5" fill="#fb923c"/>')
    act.append('        <circle cx="0" cy="0" r="2.8" fill="#cbd5e1" stroke="#0f172a" stroke-width="0.9"/>')
    act.append("      </g>")
    act.append("    </g>")
    act.append("  </g>")

    # Upper vertical duct section + open bolted top flange
    upper_duct = "\n".join(
        [
            '  <g id="upper-duct">',
            _draw_flange_z(c, x0, x1, y0, y1, z_ch1),
            vert_span_svg(z_ch1 + 3.5, z_top - 3.5),
            _draw_flange_z_open(c, x0, x1, y0, y1, z_top, "openTopZClip"),
            "  </g>",
        ]
    )

    # Continuous intake airflow entering open top flange downward (-Z)
    top_flow = ['  <g id="airflow-indicators" class="airflow-group" fill="none" stroke-linecap="round">']
    for sx_a, sy_a, z_start, delay in [(-22.0, 18.0, 238.0, "0s"), (0.0, 0.0, 250.0, "-0.35s"), (22.0, -18.0, 238.0, "-0.7s")]:
        top_flow.extend(
            d.stream_arrow_svg((sx_a, sy_a, z_start), (sx_a, sy_a, z_top - 10.0), "#38bdf8", delay, sw=2.8, head_size=7.4)
        )
    top_flow.append("  </g>")

    body = "\n\n".join(
        [
            shadow,
            lower_duct,
            "\n".join(interior),
            "\n".join(damper),
            "\n".join(plenum_flow),
            "\n".join(shell),
            "\n".join(act),
            upper_duct,
            "\n".join(top_flow),
        ]
    )

    return wrap_svg(
        "Isometric Vertical Duct Cutaway with Animated Louvered Damper",
        "An isometric cutaway vertical galvanized HVAC duct with a 4-blade horizontal parallel louvered damper rotating a full 90 degrees between vertical open and horizontal closed positions, external animated crank linkage, side-mounted rotary actuator with OPEN/CLOSED indicator LEDs, and synchronized vertical airflow modulation.",
        style,
        extra_defs,
        body,
    )


def build_steam_humidifier_svg() -> str:
    """Build a 3D isometric AHU cutaway with an animated steam dispersion humidifier."""
    c = IsoCanvas()
    d = StandardDuctLayout(c)
    xa, xb, y0, y1, z0, z1 = d.inner_bounds

    in_color = "#94a3b8"
    out_color = "#38bdf8"

    style = """    .airflow-line {
      stroke-dasharray: 16 26;
      animation: airFlowMove var(--flow-dur, 1.1s) linear infinite;
    }
    .steam-plume {
      animation: steamDrift3d var(--fan-dur, 2.2s) ease-out infinite;
    }
    .steam-wisp {
      stroke-dasharray: 12 18;
      animation: steamWisp3d var(--flow-dur, 1.2s) linear infinite;
    }
    @keyframes airFlowMove {
      from { stroke-dashoffset: 42; }
      to   { stroke-dashoffset: 0; }
    }
    @keyframes steamDrift3d {
      0%   { transform: translate(0px, 0px) scale(0.55); opacity: 0; }
      18%  { opacity: 0.78; }
      68%  { opacity: 0.45; }
      100% { transform: translate(62px, 31px) scale(1.25); opacity: 0; }
    }
    @keyframes steamWisp3d {
      from { stroke-dashoffset: 30; }
      to   { stroke-dashoffset: 0; }
    }"""

    extra_defs = (
        d.open_duct_clip_def()
        + """
    <linearGradient id="stainlessTube" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#f8fafc"/>
      <stop offset="45%" stop-color="#cbd5e1"/>
      <stop offset="100%" stop-color="#475569"/>
    </linearGradient>
    <linearGradient id="brassValve" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fef08a"/>
      <stop offset="48%" stop-color="#eab308"/>
      <stop offset="100%" stop-color="#a16207"/>
    </linearGradient>
    <linearGradient id="steamHeaderVert" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#f8fafc"/>
      <stop offset="50%" stop-color="#cbd5e1"/>
      <stop offset="100%" stop-color="#64748b"/>
    </linearGradient>
    <radialGradient id="steamPuffGrad" cx="45%" cy="45%" r="55%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.95"/>
      <stop offset="55%" stop-color="#e0f2fe" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="#bae6fd" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="steamActuator" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#34d399"/>
      <stop offset="55%" stop-color="#059669"/>
      <stop offset="100%" stop-color="#065f46"/>
    </linearGradient>"""
    )

    mx = -26.0
    my0, my1 = y0 + 7.5, y1 - 7.5
    tube_zs = (-20.0, 4.0, 28.0)

    # Interior chamber + upstream dry airflow + condensate drip tray
    interior = d.chamber_interior_base(seams=(-64.0, 48.0, 96.0))
    interior.append('    <g class="airflow-group" fill="none" stroke-linecap="round">')
    for sy, sz, delay in [(-22.0, 22.0, "0s"), (2.0, 2.0, "-0.35s"), (20.0, -18.0, "-0.7s")]:
        interior.extend(
            d.stream_arrow_svg(
                (xa + 6.0, sy, sz), (mx - 12.0, sy, sz), in_color, delay, sw=2.2, head_size=5.4, indent="      "
            )
        )
    interior.append("    </g>")

    # Floor shadow & low-profile stainless condensate drip tray beneath dispersion manifold
    sh = [(mx - 12.0, my0 - 3.0, z0), (mx + 18.0, my0 - 3.0, z0), (mx + 18.0, my1 + 3.0, z0), (mx - 12.0, my1 + 3.0, z0)]
    interior.append(f'    <polygon points="{c.poly_pts(sh)}" fill="#020617" opacity="0.40"/>')
    interior.append('    <g id="condensate-tray">')
    interior.extend(
        c.draw_box(mx - 10.0, mx + 12.0, my0 - 2.0, my1 + 2.0, z0, z0 + 7.0, "#94a3b8", "#64748b", "#334155", "#0f172a", 1.1)
    )
    tray_in = [
        (mx - 7.0, my0 + 1.0, z0 + 7.0),
        (mx + 9.0, my0 + 1.0, z0 + 7.0),
        (mx + 9.0, my1 - 1.0, z0 + 7.0),
        (mx - 7.0, my1 - 1.0, z0 + 7.0),
    ]
    interior.append(f'      <polygon points="{c.poly_pts(tray_in)}" fill="#475569" stroke="#0f172a" stroke-width="0.9"/>')
    interior.append("    </g>")
    interior.append("  </g>")

    # Steam dispersion manifold assembly inside duct
    hum = ['  <g id="steam-dispersion-manifold">']
    # Back vertical supply header manifold (y = my0)
    hum.extend(
        c.draw_box(
            mx - 5.5, mx + 5.5, my0 - 4.0, my0 + 4.5, z0 + 7.0, z1 - 2.0,
            "#e2e8f0", "#cbd5e1", "#64748b", "#0f172a", 1.3
        )
    )
    # Front support rail (y = my1)
    hum.extend(
        c.draw_box(
            mx - 3.5, mx + 3.5, my1 - 2.5, my1 + 3.5, z0 + 7.0, z1 - 2.0,
            "#cbd5e1", "#94a3b8", "#475569", "#0f172a", 1.2
        )
    )

    # Three horizontal stainless steel dispersion tubes across Y with brass nozzles pointing +X
    nozzle_ys = (-26.0, -8.0, 10.0, 28.0)
    for tz in tube_zs:
        # Stainless dispersion tube along Y
        hum.append(
            c.draw_cylinder_y(mx, my0 + 3.5, my1 - 2.0, tz, 4.6, "url(#stainlessTube)", "#0f172a", 1.2)
        )
        # Specular highlight stripe along top of stainless tube
        hl1, hl2 = c.iso(mx - 1.2, my0 + 5.0, tz + 2.4), c.iso(mx - 1.2, my1 - 4.0, tz + 2.4)
        hum.append(
            f'    <line x1="{fmt(hl1[0])}" y1="{fmt(hl1[1])}" x2="{fmt(hl2[0])}" y2="{fmt(hl2[1])}" '
            f'stroke="#ffffff" stroke-width="1.3" opacity="0.72" stroke-linecap="round"/>'
        )
        # Brass injection nozzles along downstream (+X) side of each tube
        for ny in nozzle_ys:
            nb = c.iso(mx + 3.8, ny, tz)
            nt = c.iso(mx + 9.2, ny, tz)
            hum.append(
                f'    <line x1="{fmt(nb[0])}" y1="{fmt(nb[1])}" x2="{fmt(nt[0])}" y2="{fmt(nt[1])}" '
                f'stroke="#0f172a" stroke-width="5.2" stroke-linecap="round"/>'
            )
            hum.append(
                f'    <line x1="{fmt(nb[0])}" y1="{fmt(nb[1])}" x2="{fmt(nt[0])}" y2="{fmt(nt[1])}" '
                f'stroke="url(#brassValve)" stroke-width="3.2" stroke-linecap="round"/>'
            )
            hum.append(
                f'    <circle cx="{fmt(nt[0])}" cy="{fmt(nt[1])}" r="1.5" fill="#fef9c3" stroke="#0f172a" stroke-width="0.6"/>'
            )
    hum.append("  </g>")

    # Animated billowing steam plumes & vapor wisps emerging from nozzles downstream
    steam = ['  <g id="steam-plumes" class="airflow-group">']
    # Wavy vapor wisps right downstream of each dispersion tube
    for idx_z, tz in enumerate(tube_zs):
        for idx_y, ny in enumerate((-22.0, 2.0, 24.0)):
            delay = f"{-((idx_z * 0.35 + idx_y * 0.28) % 1.2):.2f}s"
            p0 = c.iso(mx + 10.5, ny, tz)
            p1 = c.iso(mx + 34.0, ny - 3.5, tz + 5.5)
            p2 = c.iso(mx + 58.0, ny + 3.5, tz + 2.0)
            p3 = c.iso(mx + 82.0, ny, tz + 6.5)
            d_wisp = f"M {fmt_pt(p0)} C {fmt_pt(p1)} {fmt_pt(p2)} {fmt_pt(p3)}"
            steam.append(
                f'    <path d="{d_wisp}" class="steam-wisp" style="animation-delay:{delay}" '
                f'fill="none" stroke="#e0f2fe" stroke-width="2.6" stroke-linecap="round" opacity="0.82"/>'
            )
    # Soft drifting billowing steam clouds emerging from nozzle rows
    puff_specs = [
        (-22.0, 28.0, 14.0, 9.5, "0.00s"),
        (6.0, 28.0, 15.0, 10.0, "-0.75s"),
        (26.0, 28.0, 13.0, 8.8, "-1.45s"),
        (-24.0, 4.0, 15.5, 10.5, "-0.40s"),
        (0.0, 4.0, 16.0, 11.0, "-1.15s"),
        (24.0, 4.0, 14.5, 9.5, "-1.85s"),
        (-20.0, -20.0, 14.0, 9.2, "-0.20s"),
        (8.0, -20.0, 15.0, 10.0, "-0.95s"),
        (26.0, -20.0, 13.5, 9.0, "-1.65s"),
    ]
    for ny, tz, rx, ry, delay in puff_specs:
        pt = c.iso(mx + 14.0, ny, tz + 1.0)
        steam.append(
            f'    <g transform="translate({fmt(pt[0])},{fmt(pt[1])})">'
            f'<g class="steam-plume" style="animation-delay:{delay}">'
            f'<ellipse cx="0" cy="0" rx="{fmt(rx)}" ry="{fmt(ry)}" fill="url(#steamPuffGrad)"/>'
            f'<ellipse cx="8" cy="-4" rx="{fmt(rx * 0.72)}" ry="{fmt(ry * 0.76)}" fill="url(#steamPuffGrad)"/>'
            f'<ellipse cx="-5" cy="3" rx="{fmt(rx * 0.62)}" ry="{fmt(ry * 0.65)}" fill="url(#steamPuffGrad)"/>'
            f"</g></g>"
        )
    steam.append("  </g>")

    # Downstream humidified airflow arrows
    plenum_flow = ['  <g id="plenum-airflow" class="airflow-group" fill="none" stroke-linecap="round">']
    for sy, sz, x_end, delay in [(-24.0, 22.0, 74.0, "0s"), (0.0, 2.0, 78.0, "-0.35s"), (22.0, -18.0, 82.0, "-0.7s")]:
        plenum_flow.extend(
            d.stream_arrow_svg((mx + 22.0, sy, sz), (x_end, sy, sz), out_color, delay, sw=2.6, head_size=6.5)
        )
    plenum_flow.append("  </g>")

    # External top steam supply riser, brass modulating control valve, actuator & pressure gauge
    ext = ['  <g id="external-steam-valve">']
    px, py = mx, -54.0
    # Top duct mounting flange collar
    ct = c.iso(px, py, d.z1)
    ext.append(
        f'    <g transform="translate({fmt(ct[0])},{fmt(ct[1])}) {c.mat_xy()}">'
        f'<circle cx="0" cy="0" r="9.5" fill="#64748b" stroke="#0f172a" stroke-width="1.3"/></g>'
    )
    # Stainless steam supply riser pipe up to modulating valve & horizontal steam feed
    top_z = d.z1 + 42.0
    ext.extend(c.draw_cylinder_z(px, py, d.z1, top_z, 5.4, "url(#steamHeaderVert)", "#f8fafc", "#0f172a", 1.2))
    # Brass union collars around control valve body
    ext.extend(c.draw_cylinder_z(px, py, d.z1 + 14.0, d.z1 + 26.0, 6.8, "url(#brassValve)", "#fef08a", "#0f172a", 1.2))
    # Horizontal steam inlet elbow pointing back-right (-Y)
    p_elb, p_out = c.iso(px, py, top_z), c.iso(px, py - 28.0, top_z)
    ext.append(
        f'    <line x1="{fmt(p_elb[0])}" y1="{fmt(p_elb[1])}" x2="{fmt(p_out[0])}" y2="{fmt(p_out[1])}" '
        f'stroke="#0f172a" stroke-width="12.0" stroke-linecap="round"/>'
    )
    ext.append(
        f'    <line x1="{fmt(p_elb[0])}" y1="{fmt(p_elb[1])}" x2="{fmt(p_out[0])}" y2="{fmt(p_out[1])}" '
        f'stroke="#cbd5e1" stroke-width="8.8" stroke-linecap="round"/>'
    )
    ext.append(
        f'    <line x1="{fmt(p_elb[0])}" y1="{fmt(p_elb[1] - 2.0)}" x2="{fmt(p_out[0])}" y2="{fmt(p_out[1] - 2.0)}" '
        f'stroke="#ffffff" stroke-width="2.0" stroke-linecap="round" opacity="0.8"/>'
    )
    # Modulating electric steam valve actuator mounted on +X side of brass valve
    ext.append(
        c.draw_cylinder_x(px + 5.0, px + 14.0, py, d.z1 + 20.0, 3.0, "#64748b", "#0f172a", 1.0)
    )
    ext.extend(
        c.draw_box(
            px + 13.0, px + 31.0, py - 10.0, py + 10.0, d.z1 + 10.0, d.z1 + 31.0,
            "#34d399", "#059669", "#065f46", "#0f172a", 1.3
        )
    )
    # Actuator status LED + dial on front face
    led_pt = c.iso(px + 22.0, py + 10.2, d.z1 + 23.0)
    ext.append(f'    <circle cx="{fmt(led_pt[0])}" cy="{fmt(led_pt[1])}" r="2.6" fill="#fef08a" stroke="#0f172a" stroke-width="0.9"/>')
    # Compact steam pressure gauge tee'd on -X side of riser
    g_stem0 = c.iso(px - 4.5, py, d.z1 + 33.0)
    g_stem1 = c.iso(px - 15.0, py, d.z1 + 33.0)
    ext.append(
        f'    <line x1="{fmt(g_stem0[0])}" y1="{fmt(g_stem0[1])}" x2="{fmt(g_stem1[0])}" y2="{fmt(g_stem1[1])}" '
        f'stroke="#0f172a" stroke-width="4.2" stroke-linecap="round"/>'
    )
    ext.append(
        f'    <line x1="{fmt(g_stem0[0])}" y1="{fmt(g_stem0[1])}" x2="{fmt(g_stem1[0])}" y2="{fmt(g_stem1[1])}" '
        f'stroke="#eab308" stroke-width="2.2" stroke-linecap="round"/>'
    )
    ext.append(f'    <circle cx="{fmt(g_stem1[0])}" cy="{fmt(g_stem1[1] - 4.0)}" r="7.5" fill="#475569" stroke="#0f172a" stroke-width="1.3"/>')
    ext.append(f'    <circle cx="{fmt(g_stem1[0])}" cy="{fmt(g_stem1[1] - 4.0)}" r="5.5" fill="#f8fafc" stroke="#334155" stroke-width="0.8"/>')
    ext.append(
        f'    <line x1="{fmt(g_stem1[0])}" y1="{fmt(g_stem1[1] - 4.0)}" x2="{fmt(g_stem1[0] + 3.2)}" y2="{fmt(g_stem1[1] - 6.8)}" '
        f'stroke="#dc2626" stroke-width="1.5" stroke-linecap="round"/>'
    )
    ext.append("  </g>")

    # Condensate steam-trap drain pipe stub exiting lower front-left wall
    dp0 = c.iso(mx + 2.0, d.y1, d.z0 + 7.5)
    dp1 = c.iso(mx + 2.0, d.y1 + 14.0, d.z0 + 7.5)
    dp2 = c.iso(mx + 2.0, d.y1 + 14.0, d.z0 - 11.0)
    drain_stub = (
        '  <g id="steam-trap-drain">\n'
        f'    <circle cx="{fmt(dp0[0])}" cy="{fmt(dp0[1])}" r="4.8" fill="#64748b" stroke="#0f172a" stroke-width="1.1"/>\n'
        f'    <path d="M {fmt_pt(dp0)} L {fmt_pt(dp1)} L {fmt_pt(dp2)}" fill="none" stroke="#0f172a" stroke-width="7.2" stroke-linecap="round" stroke-linejoin="round"/>\n'
        f'    <path d="M {fmt_pt(dp0)} L {fmt_pt(dp1)} L {fmt_pt(dp2)}" fill="none" stroke="#cbd5e1" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/>\n'
        f'    <circle cx="{fmt(dp1[0])}" cy="{fmt(dp1[1])}" r="4.6" fill="url(#brassValve)" stroke="#0f172a" stroke-width="1.2"/>\n'
        "  </g>"
    )

    parts = [
        d.ground_shadow(),
        d.rear_airflow(in_color),
        d.rear_duct_svg(),
        "\n".join(interior),
        "\n".join(hum),
        "\n".join(steam),
        "\n".join(plenum_flow),
        d.cutaway_shell_svg(),
        "\n".join(ext),
        drain_stub,
        d.front_duct_svg(),
        d.front_airflow(out_color),
    ]

    return wrap_svg(
        "Isometric AHU Cutaway with Animated Steam Humidifier",
        "An isometric cutaway galvanized HVAC duct containing a multi-tube stainless-steel steam dispersion humidifier manifold with brass injection nozzles, billowing animated steam plumes, top modulating steam control valve and pressure gauge, condensate trap, and humidified airflow.",
        style,
        extra_defs,
        "\n\n".join(parts),
    )


def main() -> None:
    generators = {
        "cold-coil.svg": lambda: build_coil_svg("cold"),
        "reheat-coil.svg": lambda: build_coil_svg("reheat"),
        "steam-humidifier.svg": build_steam_humidifier_svg,
        "louvered-damper.svg": build_louvered_damper_svg,
        "vertical-louvered-damper.svg": build_vertical_louvered_damper_svg,
        "y-duct-splitter-vertical.svg": build_y_splitter_vertical_svg,
        "return-duct-splitter.svg": build_y_splitter_up_svg,
        "dual-duct-splitter.svg": build_y_splitter_horizontal_svg,
        "duct-bend-yx.svg": build_duct_bend_yx_svg,
        "duct-section.svg": build_blank_duct_svg,
        "y-duct-section.svg": build_y_blank_duct_svg,
        "vertical-duct-section.svg": build_vertical_blank_duct_svg,
        "fan-wall.svg": build_fan_wall_svg,
        "filter-bank.svg": build_filter_bank_svg,
        "air-velocity-sensor.svg": build_air_velocity_sensor_svg,
        "high-static-pressure-probe.svg": lambda: build_static_pressure_probe_svg("high"),
        "low-static-pressure-probe.svg": lambda: build_static_pressure_probe_svg("low"),
        "freezestat-probe.svg": build_freezestat_probe_svg,
        "temp-humidity-probe.svg": build_temp_humidity_probe_svg,
        "return-fan.svg": build_return_fan_svg,
    }
    for filename, fn in generators.items():
        svg = fn()
        out = ROOT_DIR / filename
        out.write_text(svg, encoding="utf-8", newline="\n")
        print(f"Wrote {len(svg):6d} chars -> {out.name}")


if __name__ == "__main__":
    main()
