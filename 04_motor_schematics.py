"""
04_motor_schematics.py
======================

**Copyright notice:** Copyright © 2026 Empa, Matthias Roesslein
**Licence:** CC BY 4.0, Creative Commons Attribution 4.0 International; the full text is in `LICENSE` at the root of the repository.

Generates ten high-resolution 16:9 (4'800 x 2'700 px, 300 dpi) engineering
schematics and visual comparison plates for every traction-motor architecture
covered in `RAWCLICVehicleTractionMotor` (including both double-sided
axial-flux topologies: dual-rotor/single-stator YASA R-S-R and
dual-stator/single-rotor S-R-S):

  01_interior_permanent_magnet_16x9.png
  02_magnet_reduced_reluctance_16x9.png
  03_pure_induction_motor_16x9.png
  04_externally_excited_motor_16x9.png
  05_dual_axle_induction_and_magnet_16x9.png
  06a_axial_flux_dual_rotor_yasa_16x9.png
  06b_axial_flux_dual_stator_16x9.png
  07_dual_rotor_radial_magnet_16x9.png
  08_all_traction_motor_architectures_gallery_16x9.png
  09_advantages_and_tradeoffs_comparison_16x9.png

Each individual operating-principle plate pairs a physically verified,
flux-free 3D CAD cutaway (left) with a mathematically exact electromagnetic
cross-section (right; div B = 0 closed flux loops, Ampere/Faraday/Lorentz
right-hand rules, exact rotating-vs.-stationary mechanical clearances).

Run with no arguments:
    ./.venv/bin/python 04_motor_schematics.py
"""
from __future__ import annotations

import math
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.bootstrap import ensure_venv

ensure_venv()

import matplotlib                                           # noqa: E402
matplotlib.use("Agg")
from matplotlib import font_manager as fm, ft2font          # noqa: E402
import matplotlib.pyplot as plt                             # noqa: E402
from matplotlib.patches import (                            # noqa: E402
    Circle,
    FancyArrowPatch,
    PathPatch,
    Polygon,
    Rectangle,
    Wedge,
)
from matplotlib.path import Path as MplPath                 # noqa: E402
import numpy as np                                          # noqa: E402
from PIL import Image                                       # noqa: E402

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "figures" / "schematics"
RAW_DIR = OUT_DIR / "raw"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Search standard Luciole font locations across sibling RAWCLIC repos
_LUCIOLE_CANDIDATES = [
    ROOT / "fonts" / "Luciole",
    ROOT.parent / "RAWCLICDataCenters" / "fonts" / "Luciole",
    ROOT.parent / "RAWCLICRecoveryModel" / "fonts" / "Luciole",
    ROOT.parent / "RAWCLICHumanoidRobots" / "fonts" / "Luciole",
]
LUCIOLE_DIR = next((p for p in _LUCIOLE_CANDIDATES if p.exists()), None)

# Strict 6-color verified USWDS Grade 60 / CVD-safe material palette (0 FigureTests faults)
COL_MAG   = "#783CB9"   # Rare-earth magnet (USWDS Grade 60 violet)
COL_CU    = "#B85C24"   # Copper winding
COL_STEEL = "#4A5D73"   # Laminated electrical steel
COL_AL    = "#C2CCD6"   # Cast aluminium (housing & squirrel-cage bars)
COL_SHAFT = "#1E242B"   # Alloy steel shaft & gears
COL_FLUX  = "#00B4CC"   # Magnetic flux path (lines & swatches only; COL_INK for all text)
COL_INK   = "#1B1B1B"
COL_MUTED = "#4A4A4A"

KEY_ALL = [
    ("Rare-earth magnet",  COL_MAG),
    ("Copper winding",     COL_CU),
    ("Electrical steel",   COL_STEEL),
    ("Cast aluminium",     COL_AL),
    ("Alloy steel shaft",  COL_SHAFT),
    ("Magnetic flux path", COL_FLUX),
]

KEY_DUAL_AXLE = [
    ("Rare-earth magnet",  COL_MAG),
    ("Copper winding",     COL_CU),
    ("Electrical steel",   COL_STEEL),
    ("Cast aluminium",     COL_AL),
    ("Alloy steel shaft",  COL_SHAFT),
    ("Active drive power", COL_FLUX),
]

KEY_NO_MAG = [
    ("Copper winding",     COL_CU),
    ("Electrical steel",   COL_STEEL),
    ("Cast aluminium",     COL_AL),
    ("Alloy steel shaft",  COL_SHAFT),
    ("Magnetic flux path", COL_FLUX),
]

KEY_HARDWARE_ONLY = [
    ("Rare-earth magnet", COL_MAG),
    ("Copper winding",    COL_CU),
    ("Electrical steel",  COL_STEEL),
    ("Cast aluminium",    COL_AL),
    ("Alloy steel shaft", COL_SHAFT),
]

RAW_FILES = {
    "01":  RAW_DIR / "01_ipm_raw.jpg",
    "02":  RAW_DIR / "02_pma_synrm_raw.jpg",
    "03":  RAW_DIR / "03_pure_induction_raw.jpg",
    "04":  RAW_DIR / "04_eesm_raw.jpg",
    "05":  RAW_DIR / "05_dual_axle_raw.jpg",
    "06a": RAW_DIR / "06a_axial_dual_rotor_raw.jpg",
    "06b": RAW_DIR / "06b_axial_dual_stator_raw.jpg",
    "07":  RAW_DIR / "07_dual_rotor_raw.jpg",
}


# ======================================================================
# TYPOGRAPHY, IMAGE & VECTOR PRIMITIVES
# ======================================================================

def setup_luciole() -> None:
    if LUCIOLE_DIR is not None:
        for ttf in sorted(LUCIOLE_DIR.glob("*.ttf")):
            fm.fontManager.addfont(str(ttf))
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Luciole", "DejaVu Sans"],
        "axes.grid": False,
    })


def cap_half_height_in(fontsize_pt: float) -> float:
    if LUCIOLE_DIR is not None:
        reg = LUCIOLE_DIR / "Luciole-Regular.ttf"
        if reg.exists():
            ft = ft2font.FT2Font(str(reg))
            ft.set_size(fontsize_pt, 72)
            g = ft.load_char(ord("H"), flags=ft2font.LoadFlags.NO_HINTING)
            return (g.horiBearingY / 64.0 / 2.0) / 72.0
    return (0.72 * fontsize_pt / 2.0) / 72.0


def load_clean_white(path: Path, tight_crop: bool = False) -> np.ndarray:
    arr = np.asarray(Image.open(path).convert("RGB"), dtype=np.float32)
    min_ch = arr.min(axis=2)
    mask = np.clip((min_ch - 242.0) / 8.0, 0.0, 1.0)[..., None]
    clean = np.clip(arr * (1.0 - mask) + 255.0 * mask, 0, 255).astype(np.uint8)
    if tight_crop:
        nonwhite = np.any(clean < 248, axis=2)
        ys, xs = np.where(nonwhite)
        if len(xs) > 0:
            pad = 10
            clean = clean[
                max(0, int(ys.min()) - pad):min(clean.shape[0], int(ys.max()) + pad),
                max(0, int(xs.min()) - pad):min(clean.shape[1], int(xs.max()) + pad),
            ]
    return clean


def add_polyline(ax: plt.Axes, pts: list[tuple[float, float]], color: str = "#333333", lw: float = 1.0, zorder: int = 5) -> None:
    codes = [MplPath.MOVETO] + [MplPath.LINETO] * (len(pts) - 1)
    ax.add_patch(PathPatch(
        MplPath(pts, codes), facecolor="none", edgecolor=color, linewidth=lw,
        capstyle="round", joinstyle="round", zorder=zorder,
    ))


def draw_current_symbol(ax: plt.Axes, x: float, y: float, r: float, direction: str) -> None:
    ax.add_patch(Circle((x, y), radius=r, facecolor="#FFFFFF", edgecolor=COL_INK, lw=0.82, zorder=11))
    if direction == "out":
        ax.add_patch(Circle((x, y), radius=r * 0.36, facecolor=COL_INK, edgecolor="none", zorder=12))
    else:
        d = r * 0.56
        for (x0, y0, x1, y1) in [(x - d, y - d, x + d, y + d), (x - d, y + d, x + d, y - d)]:
            ax.add_patch(PathPatch(MplPath([(x0, y0), (x1, y1)], [MplPath.MOVETO, MplPath.LINETO]),
                                   facecolor="none", edgecolor=COL_INK, lw=0.82, zorder=12))


def draw_closed_loop_with_arrows(
    ax: plt.Axes, pts: np.ndarray, color: str = COL_FLUX, lw: float = 1.85,
    arrow_fracs: tuple[float, ...] = (0.25, 0.75), zorder: int = 9,
) -> None:
    closed = np.vstack([pts, pts[0:1]])
    codes = [MplPath.MOVETO] + [MplPath.LINETO] * (len(closed) - 2) + [MplPath.CLOSEPOLY]
    ax.add_patch(PathPatch(
        MplPath(closed, codes), facecolor="none", edgecolor=color, linewidth=lw,
        joinstyle="round", capstyle="round", zorder=zorder,
    ))
    diffs = np.diff(closed, axis=0)
    cum = np.concatenate([[0.0], np.cumsum(np.hypot(diffs[:, 0], diffs[:, 1]))])
    total = cum[-1]
    for frac in arrow_fracs:
        s = (frac % 1.0) * total
        idx = max(1, min(int(np.searchsorted(cum, s)), len(closed) - 1))
        p0, p1 = closed[idx - 1], closed[idx]
        v = p1 - p0
        norm = np.hypot(v[0], v[1])
        if norm < 1e-9:
            continue
        u = v / norm
        tip = p0 + 0.5 * v + 0.048 * u
        tail = tip - 0.096 * u
        ax.add_patch(FancyArrowPatch(
            posA=tuple(tail), posB=tuple(tip),
            arrowstyle="-|>,head_length=5.0,head_width=3.2",
            color=color, lw=0.0, mutation_scale=1.0, zorder=zorder + 1,
        ))


def _rounded_polar_loop(cx: float, cy: float, r_in: float, r_out: float, a0_deg: float, a1_deg: float, p: float = 4.5) -> np.ndarray:
    u = np.linspace(0.0, 2.0 * math.pi, 120, endpoint=False)
    ca, sr = np.cos(u), np.sin(u)
    na = np.sign(ca) * (np.abs(ca) ** (2.0 / p))
    nr = np.sign(sr) * (np.abs(sr) ** (2.0 / p))
    ang = np.radians(0.5 * (a0_deg + a1_deg) + 0.5 * (a1_deg - a0_deg) * na)
    rad = 0.5 * (r_in + r_out) + 0.5 * (r_out - r_in) * nr
    return np.column_stack([cx + rad * np.cos(ang), cy + rad * np.sin(ang)])


def _draw_rotated_rect(ax: plt.Axes, cx: float, cy: float, w: float, h: float, angle_rad: float,
                       facecolor: str, edgecolor: str = "#1E242B", lw: float = 0.75, zorder: int = 7) -> None:
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    hw, hh = w / 2.0, h / 2.0
    pts = [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]]
    ax.add_patch(Polygon(pts, closed=True, facecolor=facecolor, edgecolor=edgecolor, lw=lw, zorder=zorder))


def _draw_radial_stator_shell(ax: plt.Axes, cx: float, cy: float, R: float, n_slots: int = 24) -> tuple[float, float]:
    r_house_in, r_cool_in, r_cool_out = 0.875 * R, 0.905 * R, 0.955 * R
    r_stator_in, r_slot_out = 0.615 * R, 0.770 * R

    ax.add_patch(Circle((cx, cy), R, facecolor=COL_AL, edgecolor="#333333", lw=1.0, zorder=1))
    for k in range(8):
        ax.add_patch(Wedge((cx, cy), r_cool_out, k * 45.0 + 7.0, (k + 1) * 45.0 - 7.0,
                           width=r_cool_out - r_cool_in, facecolor="#FFFFFF", edgecolor="#333333", lw=0.65, zorder=2))
    ax.add_patch(Circle((cx, cy), r_house_in, facecolor=COL_STEEL, edgecolor="#1E242B", lw=0.9, zorder=3))
    for s in range(n_slots):
        th = math.radians(s * (360.0 / n_slots) + 180.0 / n_slots)
        dth = math.radians(4.2)
        pts_slot = [
            (cx + (r_stator_in + 0.018 * R) * math.cos(th - dth), cy + (r_stator_in + 0.018 * R) * math.sin(th - dth)),
            (cx + (r_stator_in + 0.018 * R) * math.cos(th + dth), cy + (r_stator_in + 0.018 * R) * math.sin(th + dth)),
            (cx + r_slot_out * math.cos(th + dth * 0.92), cy + r_slot_out * math.sin(th + dth * 0.92)),
            (cx + r_slot_out * math.cos(th - dth * 0.92), cy + r_slot_out * math.sin(th - dth * 0.92)),
        ]
        ax.add_patch(Polygon(pts_slot, closed=True, facecolor=COL_CU, edgecolor="#333333", lw=0.55, zorder=4))
    ax.add_patch(Circle((cx, cy), r_stator_in, facecolor="#FFFFFF", edgecolor="#1E242B", lw=0.75, zorder=5))
    return r_stator_in, 0.585 * R


# ======================================================================
# EXACT ELECTROMAGNETIC CROSS-SECTIONS (ALL 8 ARCHITECTURES)
# ======================================================================

def draw_01_ipm(ax: plt.Axes, cx: float, cy: float, R: float) -> None:
    _r_sin, r_rot = _draw_radial_stator_shell(ax, cx, cy, R)
    ax.add_patch(Circle((cx, cy), r_rot, facecolor=COL_STEEL, edgecolor="#1E242B", lw=0.9, zorder=6))
    ax.add_patch(Circle((cx, cy), 0.195 * R, facecolor=COL_SHAFT, edgecolor="#111111", lw=0.9, zorder=8))

    cap_h = cap_half_height_in(8.6)
    for k, pol in enumerate(["N", "S", "N", "S"]):
        phi = math.radians(k * 90.0)
        ur = np.array([math.cos(phi), math.sin(phi)])
        ut = np.array([-math.sin(phi), math.cos(phi)])
        for sgn in (+1.0, -1.0):
            center = np.array([cx, cy]) + 0.405 * R * ur + sgn * 0.145 * R * ut
            bar_ang = phi + sgn * math.radians(52.0)
            _draw_rotated_rect(ax, center[0], center[1], 0.225 * R, 0.068 * R, bar_ang, "#FFFFFF", "#1E242B", 0.6, zorder=7)
            _draw_rotated_rect(ax, center[0], center[1], 0.175 * R, 0.064 * R, bar_ang, COL_MAG, "#1E242B", 0.7, zorder=8)
        px, py = cx + 0.500 * R * ur[0], cy + 0.500 * R * ur[1]
        ax.add_patch(Circle((px, py), radius=0.056 * R, facecolor="#FFFFFF", edgecolor=COL_MAG, lw=1.0, zorder=11))
        ax.text(px, py - cap_h, pol, fontsize=8.6, color=COL_INK, ha="center", va="baseline", zorder=12)

    for q in range(4):
        loop = _rounded_polar_loop(cx, cy, 0.285 * R, 0.822 * R, q * 90.0 + 14.0, (q + 1) * 90.0 - 14.0)
        if q % 2 == 0:
            loop = loop[::-1]
        draw_closed_loop_with_arrows(ax, loop, COL_FLUX, 1.85, (0.25, 0.75), zorder=9)

    ts = np.linspace(math.radians(24.0), math.radians(62.0), 24)
    ps = np.column_stack([cx + 1.095 * R * np.cos(ts), cy + 1.095 * R * np.sin(ts)])
    ax.add_patch(PathPatch(MplPath(ps, [MplPath.MOVETO] + [MplPath.LINETO] * (len(ps) - 1)),
                           facecolor="none", edgecolor=COL_INK, lw=1.5, zorder=10))
    ax.add_patch(FancyArrowPatch(posA=tuple(ps[-3]), posB=tuple(ps[-1]),
                                 arrowstyle="-|>,head_length=5.2,head_width=3.3", color=COL_INK, lw=0.0, zorder=11))
    ax.text(cx + 1.14 * R * math.cos(math.radians(44.0)), cy + 1.14 * R * math.sin(math.radians(44.0)),
            "Synchronous\nrotation", fontsize=9.0, color=COL_INK, ha="left", va="bottom", zorder=12)
    ax.text(cx, cy - 1.18 * R, "Buried V-shaped magnets combine magnetic and reluctance torque",
            fontsize=8.6, color=COL_INK, ha="center", va="top", zorder=12)


def draw_02_pma_synrm(ax: plt.Axes, cx: float, cy: float, R: float) -> None:
    _r_sin, r_rot = _draw_radial_stator_shell(ax, cx, cy, R)
    ax.add_patch(Circle((cx, cy), r_rot, facecolor=COL_STEEL, edgecolor="#1E242B", lw=0.9, zorder=6))
    ax.add_patch(Circle((cx, cy), 0.195 * R, facecolor=COL_SHAFT, edgecolor="#111111", lw=0.9, zorder=8))

    barrier_specs = [
        (0.64 * R, 0.36 * R, 34.0, 0.036 * R, True,  11.0),
        (0.66 * R, 0.25 * R, 38.0, 0.034 * R, True,  12.0),
        (0.68 * R, 0.15 * R, 42.0, 0.030 * R, False,  0.0),
    ]
    for k in range(4):
        phi = math.radians(k * 90.0)
        ur = np.array([math.cos(phi), math.sin(phi)])
        for c_dist, b_rad, hang_deg, thick, has_mag, mhang_deg in barrier_specs:
            cc = np.array([cx, cy]) + c_dist * ur
            ts = np.linspace(phi + math.pi - math.radians(hang_deg), phi + math.pi + math.radians(hang_deg), 26)
            r_o, r_i = b_rad + thick / 2.0, b_rad - thick / 2.0
            poly = np.vstack([
                np.column_stack([cc[0] + r_o * np.cos(ts), cc[1] + r_o * np.sin(ts)]),
                np.column_stack([cc[0] + r_i * np.cos(ts[::-1]), cc[1] + r_i * np.sin(ts[::-1])]),
            ])
            d_c = np.hypot(poly[:, 0] - cx, poly[:, 1] - cy)
            rmax = r_rot - 0.024 * R
            over = d_c > rmax
            if np.any(over):
                poly[over, 0] = cx + (poly[over, 0] - cx) * (rmax / d_c[over])
                poly[over, 1] = cy + (poly[over, 1] - cy) * (rmax / d_c[over])
            ax.add_patch(Polygon(poly, closed=True, facecolor="#FFFFFF", edgecolor="#1E242B", lw=0.6, zorder=7))
            if has_mag:
                tm = np.linspace(phi + math.pi - math.radians(mhang_deg), phi + math.pi + math.radians(mhang_deg), 12)
                mp = np.vstack([
                    np.column_stack([cc[0] + (r_o - 0.002 * R) * np.cos(tm), cc[1] + (r_o - 0.002 * R) * np.sin(tm)]),
                    np.column_stack([cc[0] + (r_i + 0.002 * R) * np.cos(tm[::-1]), cc[1] + (r_i + 0.002 * R) * np.sin(tm[::-1])]),
                ])
                ax.add_patch(Polygon(mp, closed=True, facecolor=COL_MAG, edgecolor="#1E242B", lw=0.6, zorder=8))

    for q in range(4):
        a0 = q * 90.0 + 45.0
        loop = _rounded_polar_loop(cx, cy, 0.255 * R, 0.822 * R, a0 + 6.0, a0 + 84.0, p=3.2)
        if q % 2 == 1:
            loop = loop[::-1]
        draw_closed_loop_with_arrows(ax, loop, COL_FLUX, 1.85, (0.25, 0.75), zorder=9)

    for ang_deg, txt, ha, va in [
        (45.0, "Easy flux axis\n(steel ribs)", "left", "bottom"),
        (0.0,  "Blocked axis\n(air barriers)", "left", "center"),
    ]:
        th = math.radians(ang_deg)
        ax.add_patch(FancyArrowPatch(
            posA=(cx + 1.02 * R * math.cos(th), cy + 1.02 * R * math.sin(th)),
            posB=(cx + 1.13 * R * math.cos(th), cy + 1.13 * R * math.sin(th)),
            arrowstyle="-|>,head_length=4.5,head_width=2.8", color=COL_INK, lw=1.1, zorder=10,
        ))
        ax.text(cx + 1.16 * R * math.cos(th), cy + 1.16 * R * math.sin(th), txt,
                fontsize=8.6, color=COL_INK, ha=ha, va=va, linespacing=1.12, zorder=12)

    ax.text(cx, cy - 1.18 * R, "Curved air barriers drive reluctance torque with slim magnet inserts",
            fontsize=8.6, color=COL_INK, ha="center", va="top", zorder=12)


def draw_03_induction(ax: plt.Axes, cx: float, cy: float, R: float) -> None:
    _r_sin, r_rot = _draw_radial_stator_shell(ax, cx, cy, R)
    ax.add_patch(Circle((cx, cy), r_rot, facecolor=COL_STEEL, edgecolor="#1E242B", lw=0.9, zorder=6))

    n_bars = 20
    for b in range(n_bars):
        th_deg = b * (360.0 / n_bars) + 9.0
        th = math.radians(th_deg)
        dth_o, dth_i = math.radians(3.4), math.radians(2.2)
        ro, ri = r_rot - 0.022 * R, r_rot - 0.135 * R
        pts_bar = [
            (cx + ro * math.cos(th - dth_o), cy + ro * math.sin(th - dth_o)),
            (cx + ro * math.cos(th + dth_o), cy + ro * math.sin(th + dth_o)),
            (cx + ri * math.cos(th + dth_i), cy + ri * math.sin(th + dth_i)),
            (cx + ri * math.cos(th - dth_i), cy + ri * math.sin(th - dth_i)),
        ]
        ax.add_patch(Polygon(pts_bar, closed=True, facecolor=COL_AL, edgecolor="#1E242B", lw=0.65, zorder=7))
        pole_quad = int(((th_deg + 45.0) % 360.0) // 90.0)
        direction = "in" if pole_quad % 2 == 0 else "out"
        if abs(((th_deg + 45.0) % 90.0) - 45.0) < 20.0:
            draw_current_symbol(ax, cx + 0.5 * (ro + ri) * math.cos(th), cy + 0.5 * (ro + ri) * math.sin(th),
                                0.036 * R, direction)

    ax.add_patch(Circle((cx, cy), 0.195 * R, facecolor=COL_SHAFT, edgecolor="#111111", lw=0.9, zorder=8))

    for q in range(4):
        loop = _rounded_polar_loop(cx, cy, 0.315 * R, 0.822 * R, q * 90.0 + 11.0, (q + 1) * 90.0 - 11.0)
        if q % 2 == 1:
            loop = loop[::-1]
        draw_closed_loop_with_arrows(ax, loop, COL_FLUX, 1.85, (0.25, 0.75), zorder=9)

    cap_h = cap_half_height_in(8.8)
    for ang_deg, pol in [(0.0, "N"), (90.0, "S"), (180.0, "N"), (270.0, "S")]:
        th = math.radians(ang_deg)
        px, py = cx + 0.822 * R * math.cos(th), cy + 0.822 * R * math.sin(th)
        ax.add_patch(Circle((px, py), radius=0.068 * R, facecolor="#FFFFFF", edgecolor=COL_FLUX, lw=1.1, zorder=11))
        ax.text(px, py - cap_h, pol, fontsize=8.8, color=COL_INK, ha="center", va="baseline", zorder=12)

    ts = np.linspace(math.radians(24.0), math.radians(62.0), 24)
    ps = np.column_stack([cx + 1.095 * R * np.cos(ts), cy + 1.095 * R * np.sin(ts)])
    ax.add_patch(PathPatch(MplPath(ps, [MplPath.MOVETO] + [MplPath.LINETO] * (len(ps) - 1)),
                           facecolor="none", edgecolor=COL_FLUX, lw=1.8, zorder=10))
    ax.add_patch(FancyArrowPatch(posA=tuple(ps[-3]), posB=tuple(ps[-1]),
                                 arrowstyle="-|>,head_length=5.5,head_width=3.5", color=COL_FLUX, lw=0.0, zorder=11))
    ax.text(cx + 1.15 * R * math.cos(math.radians(44.0)), cy + 1.15 * R * math.sin(math.radians(44.0)),
            "Rotating stator field", fontsize=9.2, color=COL_INK, ha="left", va="bottom", zorder=12)

    ts2 = np.linspace(math.radians(-62.0), math.radians(-26.0), 22)
    ps2 = np.column_stack([cx + 1.095 * R * np.cos(ts2), cy + 1.095 * R * np.sin(ts2)])
    ax.add_patch(PathPatch(MplPath(ps2, [MplPath.MOVETO] + [MplPath.LINETO] * (len(ps2) - 1)),
                           facecolor="none", edgecolor=COL_INK, lw=1.5, zorder=10))
    ax.add_patch(FancyArrowPatch(posA=tuple(ps2[-3]), posB=tuple(ps2[-1]),
                                 arrowstyle="-|>,head_length=5.0,head_width=3.2", color=COL_INK, lw=0.0, zorder=11))
    ax.text(cx + 1.14 * R * math.cos(math.radians(-44.0)), cy + 1.14 * R * math.sin(math.radians(-44.0)),
            "Rotor follows\nwith slip", fontsize=9.0, color=COL_INK, ha="left", va="top", zorder=12)

    ly = cy - 1.20 * R
    draw_current_symbol(ax, cx - 0.94 * R, ly, 0.044 * R, "in")
    ax.text(cx - 0.85 * R, ly, "Induced current in", fontsize=8.8, color=COL_INK, ha="left", va="center", zorder=12)
    draw_current_symbol(ax, cx + 0.14 * R, ly, 0.044 * R, "out")
    ax.text(cx + 0.23 * R, ly, "Induced current out", fontsize=8.8, color=COL_INK, ha="left", va="center", zorder=12)


def draw_04_eesm(ax: plt.Axes, cx: float, cy: float, R: float) -> None:
    _r_sin, r_rot = _draw_radial_stator_shell(ax, cx, cy, R)
    ax.add_patch(Circle((cx, cy), 0.275 * R, facecolor=COL_STEEL, edgecolor="#1E242B", lw=0.9, zorder=6))

    cap_h = cap_half_height_in(8.6)
    for k, pol in enumerate(["N", "S", "N", "S"]):
        phi = math.radians(k * 90.0)
        ur = np.array([math.cos(phi), math.sin(phi)])
        ut = np.array([-math.sin(phi), math.cos(phi)])
        stem_c = np.array([cx, cy]) + 0.395 * R * ur
        _draw_rotated_rect(ax, stem_c[0], stem_c[1], 0.26 * R, 0.145 * R, phi, COL_STEEL, "#1E242B", 0.85, zorder=6)
        ax.add_patch(Wedge((cx, cy), r_rot, k * 90.0 - 27.0, k * 90.0 + 27.0, width=0.095 * R,
                           facecolor=COL_STEEL, edgecolor="#1E242B", lw=0.85, zorder=7))
        for sgn in (+1.0, -1.0):
            coil_c = np.array([cx, cy]) + 0.390 * R * ur + sgn * 0.118 * R * ut
            _draw_rotated_rect(ax, coil_c[0], coil_c[1], 0.185 * R, 0.088 * R, phi, COL_CU, "#333333", 0.65, zorder=7)
            cdir = ("out" if sgn > 0 else "in") if (k % 2 == 0) else ("in" if sgn > 0 else "out")
            draw_current_symbol(ax, coil_c[0], coil_c[1], 0.034 * R, cdir)

        px, py = cx + 0.538 * R * ur[0], cy + 0.538 * R * ur[1]
        ax.add_patch(Circle((px, py), radius=0.056 * R, facecolor="#FFFFFF", edgecolor=COL_CU, lw=1.0, zorder=11))
        ax.text(px, py - cap_h, pol, fontsize=8.6, color=COL_INK, ha="center", va="baseline", zorder=12)

    ax.add_patch(Circle((cx, cy), 0.175 * R, facecolor=COL_SHAFT, edgecolor="#111111", lw=0.9, zorder=8))

    for q in range(4):
        loop = _rounded_polar_loop(cx, cy, 0.228 * R, 0.822 * R, q * 90.0 + 10.0, (q + 1) * 90.0 - 10.0)
        if q % 2 == 0:
            loop = loop[::-1]
        draw_closed_loop_with_arrows(ax, loop, COL_FLUX, 1.85, (0.25, 0.75), zorder=9)

    ly = cy - 1.15 * R
    draw_current_symbol(ax, cx - 1.06 * R, ly, 0.042 * R, "in")
    ax.text(cx - 0.98 * R, ly, "Field current in", fontsize=8.6, color=COL_INK, ha="left", va="center", zorder=12)
    draw_current_symbol(ax, cx + 0.18 * R, ly, 0.042 * R, "out")
    ax.text(cx + 0.26 * R, ly, "Field current out", fontsize=8.6, color=COL_INK, ha="left", va="center", zorder=12)
    ax.text(cx, cy - 1.32 * R, "Adjustable direct current fed via sealed rear slip rings (zero coasting drag)",
            fontsize=8.4, color=COL_MUTED, ha="center", va="top", zorder=12)


def draw_05_dual_axle_states(ax: plt.Axes, cx: float, cy: float, W: float, H: float) -> None:
    states = [
        ("Highway cruise (high efficiency)",         True,  False, "Rear magnet drive active · Front induction freewheels without drag"),
        ("Peak acceleration and all-wheel traction", True,  True,  "Both axles energized simultaneously for maximum torque and grip"),
    ]
    y_centers = [cy + 0.275 * H, cy - 0.255 * H]
    ch_w = 0.78 * W

    for (heading, rear_on, front_on, caption), yc in zip(states, y_centers):
        ax.text(cx - ch_w / 2.0, yc + 0.195 * H, heading, fontsize=10.2, color=COL_INK, ha="left", va="bottom", zorder=10)
        x_fl, x_rr = cx - 0.36 * W, cx + 0.36 * W
        y_wt, y_wb = yc + 0.095 * H, yc - 0.095 * H

        for xw, active in [(x_fl, front_on), (x_rr, rear_on)]:
            ax.add_patch(PathPatch(MplPath([(xw, y_wb), (xw, y_wt)], [MplPath.MOVETO, MplPath.LINETO]),
                                   facecolor="none", edgecolor=COL_SHAFT if active else COL_AL, lw=2.2, zorder=3))
            for yw in (y_wt, y_wb):
                ax.add_patch(Rectangle((xw - 0.052 * W, yw - 0.020 * H), 0.104 * W, 0.040 * H,
                                       facecolor=COL_SHAFT if active else COL_AL, edgecolor="#1E242B", lw=0.8, zorder=4))
                if active:
                    ax.add_patch(FancyArrowPatch(
                        posA=(xw - 0.058 * W, yw), posB=(xw - 0.130 * W, yw),
                        arrowstyle="-|>,head_length=4.8,head_width=3.0", color=COL_FLUX, lw=1.6, zorder=10,
                    ))

        bat_w, bat_h = 0.28 * W, 0.115 * H
        ax.add_patch(Rectangle((cx - bat_w / 2.0, yc - bat_h / 2.0), bat_w, bat_h,
                               facecolor=COL_STEEL, edgecolor="#1E242B", lw=0.9, zorder=5))
        ax.text(cx, yc + bat_h / 2.0 + 0.018 * H, "Battery pack", fontsize=8.6, color=COL_INK, ha="center", va="bottom", zorder=8)

        m_w, m_h = 0.110 * W, 0.090 * H
        ax.add_patch(Rectangle((x_fl - m_w / 2.0, yc - m_h / 2.0), m_w, m_h,
                               facecolor=COL_CU if front_on else COL_AL, edgecolor="#1E242B", lw=0.9, zorder=6))
        ax.add_patch(Rectangle((x_fl + m_w / 2.0, yc - 0.032 * H), 0.040 * W, 0.064 * H,
                               facecolor=COL_SHAFT if front_on else COL_AL, edgecolor="#1E242B", lw=0.75, zorder=6))
        ax.text(x_fl, y_wt + 0.030 * H, "Front induction", fontsize=8.6, color=COL_INK, ha="center", va="bottom", zorder=8)

        ax.add_patch(Rectangle((x_rr - m_w / 2.0, yc - m_h / 2.0), m_w, m_h,
                               facecolor=COL_MAG, edgecolor="#1E242B", lw=0.9, zorder=6))
        ax.add_patch(Rectangle((x_rr - m_w / 2.0 - 0.040 * W, yc - 0.032 * H), 0.040 * W, 0.064 * H,
                               facecolor=COL_SHAFT, edgecolor="#1E242B", lw=0.75, zorder=6))
        ax.text(x_rr, y_wt + 0.030 * H, "Rear magnet", fontsize=8.6, color=COL_INK, ha="center", va="bottom", zorder=8)

        ax.add_patch(FancyArrowPatch(
            posA=(cx + bat_w / 2.0 + 0.010 * W, yc), posB=(x_rr - m_w / 2.0 - 0.046 * W, yc),
            arrowstyle="-|>,head_length=5.0,head_width=3.0", color=COL_FLUX, lw=1.9, zorder=9,
        ))
        if front_on:
            ax.add_patch(FancyArrowPatch(
                posA=(cx - bat_w / 2.0 - 0.010 * W, yc), posB=(x_fl + m_w / 2.0 + 0.046 * W, yc),
                arrowstyle="-|>,head_length=5.0,head_width=3.0", color=COL_FLUX, lw=1.9, zorder=9,
            ))
        else:
            ax.add_patch(PathPatch(
                MplPath([(cx - bat_w / 2.0 - 0.015 * W, yc), (x_fl + m_w / 2.0 + 0.048 * W, yc)], [MplPath.MOVETO, MplPath.LINETO]),
                facecolor="none", edgecolor="#9AA5B1", lw=1.2, ls="--", zorder=8,
            ))
        ax.text(cx, yc - 0.145 * H, caption, fontsize=8.5, color=COL_MUTED, ha="center", va="top", zorder=10)

    ax.add_patch(Rectangle((cx - 0.45 * W, cy + 0.008 * H), 0.90 * W, 0.006 * H, facecolor="#E2E7EC", edgecolor="none", zorder=2))


def draw_06a_axial_yasa(ax: plt.Axes, cx: float, cy: float, W: float, H: float) -> None:
    disc_w, mag_w, gap_w, stator_w = 0.115 * W, 0.085 * W, 0.055 * W, 0.260 * W
    x_st_l, x_st_r = cx - stator_w / 2.0, cx + stator_w / 2.0
    x_ml_r = x_st_l - gap_w
    x_ml_l = x_ml_r - mag_w
    x_dl_l = x_ml_l - disc_w
    x_mr_l = x_st_r + gap_w
    x_mr_r = x_mr_l + mag_w
    x_dr_r = x_mr_r + disc_w
    y_bot, y_top = cy - 0.41 * H, cy + 0.41 * H
    total_h = y_top - y_bot

    ax.add_patch(Rectangle((x_dl_l, y_bot), disc_w, total_h, facecolor=COL_STEEL, edgecolor="#1E242B", lw=0.95, zorder=3))
    ax.add_patch(Rectangle((x_mr_r, y_bot), disc_w, total_h, facecolor=COL_STEEL, edgecolor="#1E242B", lw=0.95, zorder=3))
    for x_arr in (x_dl_l - 0.045 * W, x_dr_r + 0.045 * W):
        ax.add_patch(FancyArrowPatch(posA=(x_arr, cy - 0.15 * H), posB=(x_arr, cy + 0.15 * H),
                                     arrowstyle="-|>,head_length=5.8,head_width=3.6", color=COL_INK, lw=1.5, zorder=8))
    ax.text(x_dl_l - 0.075 * W, cy, "Rear disc\nrotates", fontsize=8.8, color=COL_INK, ha="right", va="center", zorder=10)
    ax.text(x_dr_r + 0.075 * W, cy, "Front disc\nrotates", fontsize=8.8, color=COL_INK, ha="left", va="center", zorder=10)

    pitch = total_h / 3.0
    y_centers = [y_bot + (k + 0.5) * pitch for k in range(3)]
    mag_h, core_h, coil_h = pitch * 0.72, pitch * 0.44, pitch * 0.145
    cap_ns = cap_half_height_in(9.4)

    for k, yc in enumerate(y_centers):
        is_ltr = (k % 2 == 1)
        pol_l, pol_r = ("N", "S") if is_ltr else ("S", "N")
        ax.add_patch(Rectangle((x_ml_l, yc - mag_h / 2.0), mag_w, mag_h, facecolor=COL_MAG, edgecolor="#1E242B", lw=0.85, zorder=5))
        ax.text(x_ml_l + mag_w / 2.0, yc - cap_ns, pol_l, fontsize=9.4, color="#FFFFFF", ha="center", va="baseline", zorder=12)
        ax.add_patch(Rectangle((x_mr_l, yc - mag_h / 2.0), mag_w, mag_h, facecolor=COL_MAG, edgecolor="#1E242B", lw=0.85, zorder=5))
        ax.text(x_mr_l + mag_w / 2.0, yc - cap_ns, pol_r, fontsize=9.4, color="#FFFFFF", ha="center", va="baseline", zorder=12)
        ax.add_patch(Rectangle((x_st_l, yc - core_h / 2.0), stator_w, core_h, facecolor=COL_STEEL, edgecolor="#1E242B", lw=0.9, zorder=5))
        for sgn in (+1, -1):
            y_cu = yc + (core_h / 2.0 if sgn > 0 else -(core_h / 2.0 + coil_h))
            ax.add_patch(Rectangle((x_st_l + 0.015 * W, y_cu), stator_w - 0.030 * W, coil_h,
                                   facecolor=COL_CU, edgecolor="#333333", lw=0.7, zorder=6))
            cdir = ("in" if sgn > 0 else "out") if is_ltr else ("out" if sgn > 0 else "in")
            draw_current_symbol(ax, cx, y_cu + coil_h / 2.0, 0.018 * H, cdir)

    x_dl_mid, x_dr_mid, offset_y = x_dl_l + 0.50 * disc_w, x_mr_r + 0.50 * disc_w, 0.038 * H

    def _rect(x0: float, x1: float, y0: float, y1: float, cw: bool) -> np.ndarray:
        c = np.array([(x0, y1), (x1, y1), (x1, y0), (x0, y0)]) if cw else np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        return np.vstack([
            np.column_stack([np.linspace(c[i][0], c[(i + 1) % 4][0], 24, endpoint=False),
                             np.linspace(c[i][1], c[(i + 1) % 4][1], 24, endpoint=False)])
            for i in range(4)
        ])

    draw_closed_loop_with_arrows(ax, _rect(x_dl_mid, x_dr_mid, y_centers[0] + offset_y, y_centers[1] - offset_y, True),
                                 COL_FLUX, 1.9, (0.125, 0.375, 0.625, 0.875), zorder=9)
    draw_closed_loop_with_arrows(ax, _rect(x_dl_mid, x_dr_mid, y_centers[1] + offset_y, y_centers[2] - offset_y, False),
                                 COL_FLUX, 1.9, (0.125, 0.375, 0.625, 0.875), zorder=9)

    ax.text(cx, y_top + 0.095 * H, "Stationary yokeless stator segments", fontsize=9.4, color=COL_INK, ha="center", va="bottom", zorder=10)
    ax.text(x_st_l - gap_w / 2.0, y_top + 0.025 * H, "Air gap", fontsize=8.4, color=COL_MUTED, ha="center", va="bottom", zorder=10)
    ax.text(x_st_r + gap_w / 2.0, y_top + 0.025 * H, "Air gap", fontsize=8.4, color=COL_MUTED, ha="center", va="bottom", zorder=10)
    ly = y_bot - 0.065 * H
    draw_current_symbol(ax, cx - 0.31 * W, ly, 0.019 * H, "in")
    ax.text(cx - 0.27 * W, ly, "Coil current in", fontsize=8.6, color=COL_INK, ha="left", va="center", zorder=10)
    draw_current_symbol(ax, cx + 0.06 * W, ly, 0.019 * H, "out")
    ax.text(cx + 0.10 * W, ly, "Coil current out", fontsize=8.6, color=COL_INK, ha="left", va="center", zorder=10)


def draw_06b_axial_dual_stator(ax: plt.Axes, cx: float, cy: float, W: float, H: float) -> None:
    yoke_w, tooth_w, gap_w, rot_w = 0.095 * W, 0.145 * W, 0.050 * W, 0.115 * W
    x_rl, x_rr = cx - rot_w / 2.0, cx + rot_w / 2.0
    x_t1_r = x_rl - gap_w
    x_t1_l = x_t1_r - tooth_w
    x_y1_l = x_t1_l - yoke_w
    x_t2_l = x_rr + gap_w
    x_t2_r = x_t2_l + tooth_w
    x_y2_r = x_t2_r + yoke_w
    y_bot, y_top = cy - 0.41 * H, cy + 0.41 * H
    total_h = y_top - y_bot

    ax.add_patch(Rectangle((x_y1_l, y_bot), yoke_w, total_h, facecolor=COL_STEEL, edgecolor="#1E242B", lw=0.95, zorder=3))
    ax.add_patch(Rectangle((x_t2_r, y_bot), yoke_w, total_h, facecolor=COL_STEEL, edgecolor="#1E242B", lw=0.95, zorder=3))
    ax.add_patch(Rectangle((x_rl + 0.018 * W, y_bot), rot_w - 0.036 * W, total_h,
                           facecolor=COL_AL, edgecolor="#1E242B", lw=0.75, zorder=2))

    ax.add_patch(FancyArrowPatch(posA=(cx, y_top + 0.012 * H), posB=(cx, y_top + 0.082 * H),
                                 arrowstyle="-|>,head_length=5.5,head_width=3.5", color=COL_INK, lw=1.5, zorder=10))
    ax.text(cx, y_top + 0.095 * H, "Single central rotor rotates", fontsize=9.2, color=COL_INK, ha="center", va="bottom", zorder=10)
    ax.text(x_y1_l - 0.035 * W, cy, "Stationary\nstator 1", fontsize=8.8, color=COL_INK, ha="right", va="center", zorder=10)
    ax.text(x_y2_r + 0.035 * W, cy, "Stationary\nstator 2", fontsize=8.8, color=COL_INK, ha="left", va="center", zorder=10)

    pitch = total_h / 3.0
    y_centers = [y_bot + (k + 0.5) * pitch for k in range(3)]
    mag_h, tooth_h, coil_h = pitch * 0.72, pitch * 0.42, pitch * 0.14
    cap_ns = cap_half_height_in(8.6)

    for k, yc in enumerate(y_centers):
        is_ltr = (k % 2 == 1)
        ax.add_patch(Rectangle((x_rl, yc - mag_h / 2.0), rot_w, mag_h, facecolor=COL_MAG, edgecolor="#1E242B", lw=0.85, zorder=5))
        pol_l, pol_r = ("S", "N") if is_ltr else ("N", "S")
        ax.text(x_rl + 0.26 * rot_w, yc - cap_ns, pol_l, fontsize=8.6, color="#FFFFFF", ha="center", va="baseline", zorder=12)
        ax.text(x_rl + 0.74 * rot_w, yc - cap_ns, pol_r, fontsize=8.6, color="#FFFFFF", ha="center", va="baseline", zorder=12)

        for x_tl in (x_t1_l, x_t2_l):
            ax.add_patch(Rectangle((x_tl, yc - tooth_h / 2.0), tooth_w, tooth_h, facecolor=COL_STEEL, edgecolor="#1E242B", lw=0.85, zorder=5))
            for sgn in (+1, -1):
                y_cu = yc + (tooth_h / 2.0 if sgn > 0 else -(tooth_h / 2.0 + coil_h))
                ax.add_patch(Rectangle((x_tl + 0.012 * W, y_cu), tooth_w - 0.024 * W, coil_h,
                                       facecolor=COL_CU, edgecolor="#333333", lw=0.65, zorder=6))
                cdir = ("in" if sgn > 0 else "out") if is_ltr else ("out" if sgn > 0 else "in")
                draw_current_symbol(ax, x_tl + tooth_w / 2.0, y_cu + coil_h / 2.0, 0.016 * H, cdir)

    x_y1_mid, x_y2_mid, offset_y = x_y1_l + 0.50 * yoke_w, x_t2_r + 0.50 * yoke_w, 0.038 * H

    def _rect(x0: float, x1: float, y0: float, y1: float, cw: bool) -> np.ndarray:
        c = np.array([(x0, y1), (x1, y1), (x1, y0), (x0, y0)]) if cw else np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        return np.vstack([
            np.column_stack([np.linspace(c[i][0], c[(i + 1) % 4][0], 24, endpoint=False),
                             np.linspace(c[i][1], c[(i + 1) % 4][1], 24, endpoint=False)])
            for i in range(4)
        ])

    draw_closed_loop_with_arrows(ax, _rect(x_y1_mid, x_y2_mid, y_centers[0] + offset_y, y_centers[1] - offset_y, True),
                                 COL_FLUX, 1.85, (0.125, 0.375, 0.625, 0.875), zorder=9)
    draw_closed_loop_with_arrows(ax, _rect(x_y1_mid, x_y2_mid, y_centers[1] + offset_y, y_centers[2] - offset_y, False),
                                 COL_FLUX, 1.85, (0.125, 0.375, 0.625, 0.875), zorder=9)

    ax.text(x_rl - gap_w / 2.0, y_top + 0.022 * H, "Gap", fontsize=8.2, color=COL_MUTED, ha="center", va="bottom", zorder=10)
    ax.text(x_rr + gap_w / 2.0, y_top + 0.022 * H, "Gap", fontsize=8.2, color=COL_MUTED, ha="center", va="bottom", zorder=10)
    ly = y_bot - 0.065 * H
    draw_current_symbol(ax, cx - 0.31 * W, ly, 0.019 * H, "in")
    ax.text(cx - 0.27 * W, ly, "Coil current in", fontsize=8.6, color=COL_INK, ha="left", va="center", zorder=10)
    draw_current_symbol(ax, cx + 0.06 * W, ly, 0.019 * H, "out")
    ax.text(cx + 0.10 * W, ly, "Coil current out", fontsize=8.6, color=COL_INK, ha="left", va="center", zorder=10)


def draw_07_dual_rotor(ax: plt.Axes, cx: float, cy: float, R: float) -> None:
    r_house_in = 0.910 * R
    r_or_out, r_or_in, r_om_in = 0.875 * R, 0.785 * R, 0.705 * R
    r_st_out, r_st_in = 0.675 * R, 0.530 * R
    r_im_out, r_ir_out, r_ir_in = 0.500 * R, 0.422 * R, 0.330 * R

    ax.add_patch(Circle((cx, cy), R, facecolor=COL_AL, edgecolor="#333333", lw=1.0, zorder=1))
    ax.add_patch(Circle((cx, cy), r_house_in, facecolor="#FFFFFF", edgecolor="#333333", lw=0.75, zorder=2))
    ax.add_patch(Circle((cx, cy), r_or_out, facecolor=COL_STEEL, edgecolor="#1E242B", lw=0.9, zorder=3))
    ax.add_patch(Circle((cx, cy), r_or_in, facecolor="#FFFFFF", edgecolor="#1E242B", lw=0.7, zorder=4))

    cap_ns = cap_half_height_in(8.2)
    for k, pol_out in [(0, "N"), (1, "S"), (2, "N"), (3, "S")]:
        ax.add_patch(Wedge((cx, cy), r_or_in, k * 90.0 - 34.0, k * 90.0 + 34.0, width=r_or_in - r_om_in,
                           facecolor=COL_MAG, edgecolor="#1E242B", lw=0.75, zorder=5))
        th = math.radians(k * 90.0)
        ax.text(cx + 0.5 * (r_or_in + r_om_in) * math.cos(th), cy + 0.5 * (r_or_in + r_om_in) * math.sin(th) - cap_ns,
                pol_out, fontsize=8.2, color="#FFFFFF", ha="center", va="baseline", zorder=12)

    ax.add_patch(Circle((cx, cy), r_om_in, facecolor="#FFFFFF", edgecolor="none", zorder=4))
    for s in range(16):
        a_mid = s * 22.5 + 11.25
        ax.add_patch(Wedge((cx, cy), r_st_out, a_mid - 5.2, a_mid + 5.2, width=r_st_out - r_st_in,
                           facecolor=COL_STEEL, edgecolor="#1E242B", lw=0.65, zorder=6))
        a_cu = s * 22.5
        ax.add_patch(Wedge((cx, cy), r_st_out - 0.012 * R, a_cu - 5.2, a_cu + 5.2, width=(r_st_out - r_st_in) - 0.024 * R,
                           facecolor=COL_CU, edgecolor="#333333", lw=0.55, zorder=6))

    ax.add_patch(Circle((cx, cy), r_im_out, facecolor="#FFFFFF", edgecolor="none", zorder=5))
    ax.add_patch(Circle((cx, cy), r_ir_out, facecolor=COL_STEEL, edgecolor="#1E242B", lw=0.9, zorder=6))
    for k, pol_in in [(0, "S"), (1, "N"), (2, "S"), (3, "N")]:
        ax.add_patch(Wedge((cx, cy), r_im_out, k * 90.0 - 34.0, k * 90.0 + 34.0, width=r_im_out - r_ir_out,
                           facecolor=COL_MAG, edgecolor="#1E242B", lw=0.75, zorder=7))
        th = math.radians(k * 90.0)
        ax.text(cx + 0.5 * (r_im_out + r_ir_out) * math.cos(th), cy + 0.5 * (r_im_out + r_ir_out) * math.sin(th) - cap_ns,
                pol_in, fontsize=8.2, color="#FFFFFF", ha="center", va="baseline", zorder=12)

    ax.add_patch(Circle((cx, cy), r_ir_in, facecolor="#FFFFFF", edgecolor="#1E242B", lw=0.85, zorder=7))
    ax.add_patch(Circle((cx, cy), 0.285 * R, facecolor="#FFFFFF", edgecolor=COL_SHAFT, lw=1.4, zorder=8))
    ax.add_patch(Circle((cx, cy), 0.105 * R, facecolor=COL_SHAFT, edgecolor="#111111", lw=0.8, zorder=9))
    for pg in range(3):
        ang = math.radians(pg * 120.0 + 30.0)
        gx, gy = cx + 0.195 * R * math.cos(ang), cy + 0.195 * R * math.sin(ang)
        ax.add_patch(Circle((gx, gy), 0.084 * R, facecolor=COL_AL, edgecolor=COL_SHAFT, lw=1.0, zorder=9))
        ax.add_patch(Circle((gx, gy), 0.030 * R, facecolor=COL_SHAFT, edgecolor="none", zorder=10))

    for q in range(4):
        loop = _rounded_polar_loop(cx, cy, 0.378 * R, 0.830 * R, q * 90.0 + 14.0, (q + 1) * 90.0 - 14.0)
        if q % 2 == 0:
            loop = loop[::-1]
        draw_closed_loop_with_arrows(ax, loop, COL_FLUX, 1.8, (0.25, 0.75), zorder=10)

    ax.text(cx, cy - 1.13 * R, "Outer and inner rotors spin together around one yokeless stator",
            fontsize=8.6, color=COL_INK, ha="center", va="top", zorder=12)
    ax.text(cx, cy - 1.29 * R, "Clearance gap separates rotating outer rotor from stationary housing",
            fontsize=8.3, color=COL_MUTED, ha="center", va="top", zorder=12)


# ======================================================================
# SHARED CHROME & INDIVIDUAL PLATE COMPOSER (PLATES 01 - 07)
# ======================================================================

def _draw_chrome(
    ax: plt.Axes, title: str, subtitle: str,
    left_heading: str | None, right_heading: str | None,
    key_items: list[tuple[str, str]] | None,
    split_x: float | None = 8.95, bottom_rule_y: float = 1.12, key_y: float = 0.60,
) -> None:
    ax.text(0.55, 8.46, title, fontsize=19.5, fontweight="normal", color=COL_INK, ha="left", va="baseline", zorder=10)
    ax.text(0.55, 8.06, subtitle, fontsize=11.8, fontweight="normal", color=COL_MUTED, ha="left", va="baseline", zorder=10)
    ax.add_patch(Rectangle((0.55, 7.84), 14.90, 0.012, facecolor="#D6DCE2", edgecolor="none", zorder=2))
    ax.add_patch(Rectangle((0.55, bottom_rule_y), 14.90, 0.012, facecolor="#D6DCE2", edgecolor="none", zorder=2))
    if split_x is not None:
        ax.add_patch(Rectangle((split_x, 1.38), 0.010, 6.22, facecolor="#E2E7EC", edgecolor="none", zorder=2))
    if left_heading:
        ax.text(0.55, 7.45, left_heading, fontsize=11.5, fontweight="normal", color=COL_MUTED, ha="left", va="baseline", zorder=10)
    if right_heading:
        ax.text(9.35, 7.45, right_heading, fontsize=11.5, fontweight="normal", color=COL_MUTED, ha="left", va="baseline", zorder=10)

    if key_items:
        n_k = len(key_items)
        x_start = 0.60 if n_k >= 6 else 1.25
        step = (14.80 - (x_start - 0.60) * 2.0) / n_k if n_k < 6 else 14.90 / n_k
        sw_w, sw_h = 0.28, 0.20
        key_fs = 10.5
        cap_half = cap_half_height_in(key_fs)
        for i, (name, col) in enumerate(key_items):
            kx = x_start + i * step
            ax.add_patch(Rectangle((kx, key_y - sw_h / 2.0), sw_w, sw_h, facecolor=col, edgecolor="#333333", lw=0.6, zorder=8))
            ax.text(kx + sw_w + 0.12, key_y - cap_half, name, fontsize=key_fs, color=COL_INK, ha="left", va="baseline", zorder=10)


def _draw_left_callouts(
    ax: plt.Axes, box: tuple[float, float, float, float],
    top_calls: list[tuple[str, tuple[float, float], float, float]],
    bot_calls: list[tuple[str, tuple[float, float], float, float]],
) -> None:
    x0, y0, img_w, img_h = box
    fs = 10.0

    def uv(u: float, v: float) -> tuple[float, float]:
        return x0 + u * img_w, y0 + v * img_h

    for label, (u, v), lx, ly in top_calls:
        tx, ty = uv(u, v)
        add_polyline(ax, [(lx, ly - 0.14), (tx, ty)], "#333333", 1.0, zorder=5)
        ax.add_patch(Circle((tx, ty), radius=0.052, facecolor="#FFFFFF", edgecolor="#333333", lw=1.15, zorder=7))
        ax.text(lx, ly, label, fontsize=fs, color=COL_INK, ha="center", va="bottom", linespacing=1.15, zorder=8)

    for label, (u, v), lx, ly in bot_calls:
        tx, ty = uv(u, v)
        add_polyline(ax, [(lx, ly + 0.34), (tx, ty)], "#333333", 1.0, zorder=5)
        ax.add_patch(Circle((tx, ty), radius=0.052, facecolor="#FFFFFF", edgecolor="#333333", lw=1.15, zorder=7))
        ax.text(lx, ly + 0.24, label, fontsize=fs, color=COL_INK, ha="center", va="top", linespacing=1.15, zorder=8)


INDIVIDUAL_SPECS = [
    {
        "id": "01",
        "filename": "01_interior_permanent_magnet_16x9.png",
        "title": "Interior permanent-magnet synchronous motor",
        "subtitle": "Rotating stator field locks onto buried V-shaped magnets, combining magnetic and reluctance torque",
        "right_heading": "Electromagnetic cross-section (4-pole transverse)",
        "key": KEY_ALL,
        "box": (0.45, 2.05, 8.20, 4.6125),
        "top": [
            ("Cast aluminium housing",  (0.355, 0.825), 1.80, 6.82),
            ("Liquid-cooling channel",  (0.505, 0.815), 4.65, 6.82),
            ("Buried V-shaped magnets", (0.562, 0.618), 7.50, 6.82),
        ],
        "bot": [
            ("Copper hairpin\nwindings", (0.365, 0.460), 1.45, 1.72),
            ("Laminated steel\nstator",  (0.450, 0.300), 3.65, 1.72),
            ("Laminated steel\nrotor",   (0.475, 0.500), 5.75, 1.72),
            ("Alloy steel\ndrive shaft", (0.720, 0.425), 7.80, 1.72),
        ],
        "draw_right": lambda ax: draw_01_ipm(ax, cx=12.15, cy=4.42, R=2.12),
    },
    {
        "id": "02",
        "filename": "02_magnet_reduced_reluctance_16x9.png",
        "title": "Magnet-reduced synchronous reluctance motor",
        "subtitle": "Curved air flux barriers guide reluctance torque while slim buried magnets cut rare-earth mass nearly in half",
        "right_heading": "Electromagnetic cross-section (4-pole flux barriers)",
        "key": KEY_ALL,
        "box": (0.45, 2.05, 8.20, 4.6125),
        "top": [
            ("Cast aluminium housing",   (0.355, 0.825), 1.80, 6.82),
            ("Liquid-cooling channel",   (0.505, 0.815), 4.65, 6.82),
            ("Curved air flux barriers", (0.578, 0.625), 7.50, 6.82),
        ],
        "bot": [
            ("Copper hairpin\nwindings", (0.365, 0.460), 1.45, 1.72),
            ("Laminated steel\nstator",  (0.450, 0.300), 3.65, 1.72),
            ("Slim buried\nmagnet",      (0.536, 0.450), 5.75, 1.72),
            ("Alloy steel\ndrive shaft", (0.720, 0.425), 7.80, 1.72),
        ],
        "draw_right": lambda ax: draw_02_pma_synrm(ax, cx=11.95, cy=4.42, R=2.10),
    },
    {
        "id": "03",
        "filename": "03_pure_induction_motor_16x9.png",
        "title": "Pure induction traction motor",
        "subtitle": "Rotating stator field induces current in a cast-aluminium squirrel cage, producing torque without rare-earth magnets",
        "right_heading": "Electromagnetic cross-section (4-pole transverse)",
        "key": KEY_NO_MAG,
        "box": (0.45, 2.05, 8.20, 4.6125),
        "top": [
            ("Cast aluminium housing", (0.355, 0.825), 1.80, 6.82),
            ("Liquid-cooling channel", (0.505, 0.815), 4.65, 6.82),
            ("Short-circuit end ring", (0.558, 0.615), 7.50, 6.82),
        ],
        "bot": [
            ("Copper hairpin\nwindings", (0.365, 0.460), 1.45, 1.72),
            ("Laminated steel\nstator",  (0.450, 0.300), 3.65, 1.72),
            ("Skewed aluminium\nbars",   (0.470, 0.595), 5.75, 1.72),
            ("Alloy steel\ndrive shaft", (0.720, 0.425), 7.80, 1.72),
        ],
        "draw_right": lambda ax: draw_03_induction(ax, cx=12.15, cy=4.42, R=2.12),
    },
    {
        "id": "04",
        "filename": "04_externally_excited_motor_16x9.png",
        "title": "Externally excited synchronous motor",
        "subtitle": "Adjustable direct current through sealed rear slip rings energizes copper rotor coils without rare-earth magnets",
        "right_heading": "Electromagnetic cross-section (4-pole wound rotor)",
        "key": KEY_NO_MAG,
        "box": (0.45, 2.05, 8.20, 4.6125),
        "top": [
            ("Rear exciter brushes",     (0.312, 0.715), 1.80, 6.82),
            ("Liquid-cooling channel",   (0.505, 0.815), 4.65, 6.82),
            ("Copper rotor field coils", (0.568, 0.630), 7.50, 6.82),
        ],
        "bot": [
            ("Rear copper\nslip rings",  (0.305, 0.600), 1.45, 1.72),
            ("Laminated steel\nstator",  (0.440, 0.305), 3.65, 1.72),
            ("Salient steel\nrotor pole", (0.468, 0.485), 5.75, 1.72),
            ("Alloy steel\ndrive shaft", (0.720, 0.425), 7.80, 1.72),
        ],
        "draw_right": lambda ax: draw_04_eesm(ax, cx=12.25, cy=4.55, R=2.04),
    },
    {
        "id": "05",
        "filename": "05_dual_axle_induction_and_magnet_16x9.png",
        "title": "Dual-axle induction and permanent-magnet drive",
        "subtitle": "Primary rear magnet axle drives efficient cruising while the front induction axle freewheels without magnetic drag",
        "right_heading": "Two-state drivetrain operation",
        "key": KEY_DUAL_AXLE,
        "box": (0.45, 2.05, 8.20, 4.6125),
        "top": [
            ("Front power inverter",        (0.345, 0.525), 1.80, 6.82),
            ("Rear permanent-magnet motor", (0.648, 0.700), 4.75, 6.82),
            ("Rear reduction gearbox",      (0.715, 0.680), 7.60, 6.82),
        ],
        "bot": [
            ("Front reduction\ngearbox",    (0.278, 0.380), 1.45, 1.72),
            ("Front pure\ninduction motor", (0.345, 0.445), 3.55, 1.72),
            ("Underbody\nbattery pack",     (0.535, 0.470), 5.65, 1.72),
            ("Rear buried\nV-magnets",      (0.676, 0.675), 7.75, 1.72),
        ],
        "draw_right": lambda ax: draw_05_dual_axle_states(ax, cx=12.30, cy=4.35, W=5.55, H=5.25),
    },
    {
        "id": "06a",
        "filename": "06a_axial_flux_dual_rotor_yasa_16x9.png",
        "title": "Axial-flux permanent-magnet motor (dual rotor, single stator)",
        "subtitle": "Twin outer rotor discs sandwich one yokeless segmented stator, halving active steel mass (YASA topology)",
        "right_heading": "Axial-circumferential flux circuit (unrolled at magnet radius)",
        "key": KEY_ALL,
        "box": (0.45, 2.00, 8.20, 4.6125),
        "top": [
            ("Front steel rotor disc",    (0.415, 0.720), 1.85, 6.82),
            ("Pancake aluminium housing", (0.525, 0.880), 4.75, 6.82),
            ("Segmented copper stator",   (0.618, 0.585), 7.60, 6.82),
        ],
        "bot": [
            ("Alloy steel\ndrive shaft",    (0.425, 0.455), 1.45, 1.72),
            ("Shaft ball\nbearing",         (0.458, 0.435), 3.55, 1.72),
            ("Rear rotor\ndisc hub",        (0.525, 0.545), 5.65, 1.72),
            ("Surface rare-earth\nmagnets", (0.560, 0.400), 7.75, 1.72),
        ],
        "draw_right": lambda ax: draw_06a_axial_yasa(ax, cx=12.30, cy=4.28, W=5.35, H=4.95),
    },
    {
        "id": "06b",
        "filename": "06b_axial_flux_dual_stator_16x9.png",
        "title": "Axial-flux permanent-magnet motor (dual stator, single rotor)",
        "subtitle": "Two stationary outer coil stators sandwich one central magnet rotor disc, halving magnet layers and inertia",
        "right_heading": "Axial-circumferential flux circuit (unrolled at magnet radius)",
        "key": KEY_ALL,
        "box": (0.45, 2.00, 8.20, 4.6125),
        "top": [
            ("Front stator coils",        (0.468, 0.790), 1.85, 6.82),
            ("Pancake aluminium housing", (0.505, 0.895), 4.75, 6.82),
            ("Rear stator coils",         (0.585, 0.760), 7.60, 6.82),
        ],
        "bot": [
            ("Alloy steel\ndrive shaft",   (0.405, 0.455), 1.45, 1.72),
            ("Shaft ball\nbearing",        (0.452, 0.402), 3.55, 1.72),
            ("Central rotor\ndisc hub",    (0.505, 0.545), 5.65, 1.72),
            ("Single central\nmagnet layer", (0.565, 0.555), 7.75, 1.72),
        ],
        "draw_right": lambda ax: draw_06b_axial_dual_stator(ax, cx=12.30, cy=4.28, W=5.35, H=4.95),
    },
    {
        "id": "07",
        "filename": "07_dual_rotor_radial_magnet_16x9.png",
        "title": "Dual-rotor radial-flux permanent-magnet motor",
        "subtitle": "Concentric inner and outer magnet rotors double active torque area around one yokeless stator and central planetary gears",
        "right_heading": "Concentric dual-gap cross-section (4-pole radial)",
        "key": KEY_ALL,
        "box": (0.45, 2.00, 8.20, 4.6125),
        "top": [
            ("Outer steel rotor drum",   (0.385, 0.720), 1.80, 6.82),
            ("Finned aluminium housing", (0.495, 0.855), 4.75, 6.82),
            ("Outer rotor magnets",      (0.555, 0.755), 7.60, 6.82),
        ],
        "bot": [
            ("Yokeless copper\nstator ring", (0.445, 0.555), 1.45, 1.72),
            ("Inner magnet\nrotor drum",     (0.506, 0.354), 3.60, 1.72),
            ("Central planetary\ngearbox",   (0.578, 0.535), 5.75, 1.72),
            ("Alloy steel\noutput shaft",    (0.715, 0.395), 7.80, 1.72),
        ],
        "draw_right": lambda ax: draw_07_dual_rotor(ax, cx=12.25, cy=4.52, R=2.04),
    },
]


def build_individual_plate(spec: dict) -> tuple[plt.Figure, Path]:
    setup_luciole()
    fig = plt.figure(figsize=(16.0, 9.0), dpi=300, facecolor="#FFFFFF")
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], facecolor="#FFFFFF")
    ax.set_xlim(0.0, 16.0); ax.set_ylim(0.0, 9.0); ax.set_aspect("equal"); ax.axis("off")

    _draw_chrome(
        ax,
        title=spec["title"],
        subtitle=spec["subtitle"],
        left_heading="3D mechanical cutaway",
        right_heading=spec["right_heading"],
        key_items=spec["key"],
    )
    box = spec["box"]
    img = load_clean_white(RAW_FILES[spec["id"]])
    ax.imshow(img, extent=[box[0], box[0] + box[2], box[1], box[1] + box[3]], interpolation="lanczos", zorder=1)
    _draw_left_callouts(ax, box, spec["top"], spec["bot"])
    spec["draw_right"](ax)

    out = OUT_DIR / spec["filename"]
    fig.savefig(out, dpi=300, facecolor="#FFFFFF")
    return fig, out


# ======================================================================
# TWO VISUAL COMPARISON & ADVANTAGES PLATES (08 & 09)
# ======================================================================

def _place_fitted(ax: plt.Axes, img: np.ndarray, cx: float, cy: float, max_w: float, max_h: float, zorder: int = 2) -> None:
    h_px, w_px = img.shape[:2]
    aspect = w_px / h_px
    if max_w / max_h > aspect:
        h, w = max_h, max_h * aspect
    else:
        w, h = max_w, max_w / aspect
    ax.imshow(img, extent=[cx - w / 2.0, cx + w / 2.0, cy - h / 2.0, cy + h / 2.0], interpolation="lanczos", zorder=zorder)


def build_plate_08_gallery() -> tuple[plt.Figure, Path]:
    """Plate 08: Clean 2x4 3D hardware gallery of all 8 verified traction-motor architectures."""
    setup_luciole()
    fig = plt.figure(figsize=(16.0, 9.0), dpi=300, facecolor="#FFFFFF")
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], facecolor="#FFFFFF")
    ax.set_xlim(0.0, 16.0); ax.set_ylim(0.0, 9.0); ax.set_aspect("equal"); ax.axis("off")

    _draw_chrome(
        ax,
        title="Electric-vehicle traction-motor architectures side by side",
        subtitle="Visual comparison of all seven drive categories (showing both double-sided axial-flux topologies)",
        left_heading=None,
        right_heading=None,
        key_items=KEY_HARDWARE_ONLY,
        split_x=None,
        bottom_rule_y=1.06,
        key_y=0.58,
    )

    ax.add_patch(Rectangle((0.55, 4.44), 14.90, 0.010, facecolor="#E5E9EE", edgecolor="none", zorder=1))

    top_row = [
        ("01",  "Interior permanent-magnet",       "Buried V-magnets · Balanced efficiency"),
        ("02",  "Magnet-reduced reluctance",       "Air flux barriers · Half the magnets"),
        ("03",  "Pure induction",                  "Aluminium cage · Zero rare earths"),
        ("04",  "Externally excited",              "Wound copper rotor · Zero rare earths"),
    ]
    bot_row = [
        ("05",  "Dual-axle induction and magnet",  "Rear magnet + front zero-drag cruise"),
        ("06a", "Axial-flux (dual rotor)",         "YASA yokeless · Half the active steel"),
        ("06b", "Axial-flux (dual stator)",        "Two coil layers · One magnet disc"),
        ("07",  "Dual-rotor radial magnet",        "Twin air gaps · Built-in planetary gears"),
    ]

    xs = [2.42, 6.14, 9.86, 13.58]
    for cx, (pid, name, note) in zip(xs, top_row):
        _place_fitted(ax, load_clean_white(RAW_FILES[pid], tight_crop=True), cx=cx, cy=6.34, max_w=3.35, max_h=2.28)
        ax.text(cx, 4.96, name, fontsize=11.0, color=COL_INK, ha="center", va="baseline", zorder=5)
        ax.text(cx, 4.65, note, fontsize=8.8, color=COL_MUTED, ha="center", va="baseline", zorder=5)

    for cx, (pid, name, note) in zip(xs, bot_row):
        _place_fitted(ax, load_clean_white(RAW_FILES[pid], tight_crop=True), cx=cx, cy=2.96, max_w=3.35, max_h=2.24)
        ax.text(cx, 1.56, name, fontsize=11.0, color=COL_INK, ha="center", va="baseline", zorder=5)
        ax.text(cx, 1.25, note, fontsize=8.8, color=COL_MUTED, ha="center", va="baseline", zorder=5)

    out = OUT_DIR / "08_all_traction_motor_architectures_gallery_16x9.png"
    fig.savefig(out, dpi=300, facecolor="#FFFFFF")
    return fig, out


def build_plate_09_advantages() -> tuple[plt.Figure, Path]:
    """Plate 09: Engineering advantages and trade-offs across all 8 verified architectures."""
    setup_luciole()
    fig = plt.figure(figsize=(16.0, 9.0), dpi=300, facecolor="#FFFFFF")
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], facecolor="#FFFFFF")
    ax.set_xlim(0.0, 16.0); ax.set_ylim(0.0, 9.0); ax.set_aspect("equal"); ax.axis("off")

    _draw_chrome(
        ax,
        title="Engineering advantages and trade-offs across traction-motor types",
        subtitle="Qualitative comparison of raw-material independence, compactness, efficiency, and primary vehicle advantage",
        left_heading=None,
        right_heading=None,
        key_items=None,
        split_x=None,
        bottom_rule_y=0.98,
    )

    col_x_img = 1.20
    col_x_name = 2.02
    crit_cols = [
        (5.22, "Rare-earth\nindependence"),
        (6.72, "Copper\neconomy"),
        (8.22, "Compactness and\ntorque density"),
        (9.72, "Highway cruise\nefficiency"),
        (11.22, "Thermal and\nmagnet stability"),
    ]
    col_x_adv = 12.18

    hdr_y = 7.40
    ax.text(0.55, hdr_y, "Architecture", fontsize=10.8, color=COL_INK, ha="left", va="center", zorder=5)
    for cx, title in crit_cols:
        ax.text(cx, hdr_y, title, fontsize=10.0, color=COL_INK, ha="center", va="center", linespacing=1.16, zorder=5)
    ax.text(col_x_adv, hdr_y, "Primary advantage", fontsize=10.8, color=COL_INK, ha="left", va="center", zorder=5)
    ax.add_patch(Rectangle((0.55, 7.02), 14.90, 0.014, facecolor="#333333", edgecolor="none", zorder=2))

    rows = [
        ("01",  "Interior permanent-magnet",      [1, 3, 3, 3, 2], "Balanced efficiency and peak power"),
        ("02",  "Magnet-reduced reluctance",      [3, 4, 3, 3, 3], "Cuts rare earths with reluctance torque"),
        ("03",  "Pure induction",                 [4, 2, 2, 2, 4], "Magnet-free, rugged, zero-drag freewheel"),
        ("04",  "Externally excited",             [4, 1, 2, 4, 4], "Magnet-free with tunable highway efficiency"),
        ("05",  "Dual-axle induction and magnet", [3, 3, 2, 4, 3], "Zero-drag cruise plus all-wheel traction"),
        ("06a", "Axial-flux (dual rotor, YASA)",  [1, 4, 4, 3, 2], "Half the active steel, flat pancake shape"),
        ("06b", "Axial-flux (dual stator)",       [3, 2, 4, 3, 3], "Single magnet layer, housing-cooled coils"),
        ("07",  "Dual-rotor radial magnet",       [3, 3, 4, 3, 2], "Doubled air-gap torque, built-in gears"),
    ]

    fill_col = "#005EA2"   # USWDS Grade 60 deep blue
    empty_col = "#E3E8EE"
    empty_edge = "#9AA5B1"
    row_top = 6.62
    row_step = 0.74
    cap_row = cap_half_height_in(9.6)

    for idx, (pid, name, scores, advantage) in enumerate(rows):
        ry = row_top - idx * row_step
        if idx < len(rows) - 1:
            ax.add_patch(Rectangle((0.55, ry - row_step / 2.0), 14.90, 0.008,
                                   facecolor="#E6EBF0", edgecolor="none", zorder=1))
        _place_fitted(ax, load_clean_white(RAW_FILES[pid], tight_crop=True), cx=col_x_img, cy=ry, max_w=1.22, max_h=0.60)
        ax.text(col_x_name, ry - cap_row, name, fontsize=9.8, color=COL_INK, ha="left", va="baseline", zorder=5)

        dot_r, dot_sp = 0.090, 0.24
        for (cx, _), val in zip(crit_cols, scores):
            start_x = cx - 1.5 * dot_sp
            for d in range(4):
                filled = d < val
                ax.add_patch(Circle((start_x + d * dot_sp, ry), radius=dot_r,
                                    facecolor=fill_col if filled else empty_col,
                                    edgecolor=fill_col if filled else empty_edge, lw=0.9, zorder=4))
        ax.text(col_x_adv, ry - cap_row, advantage, fontsize=9.5, color=COL_INK, ha="left", va="baseline", zorder=5)

    ky = 0.52
    key_fs = 10.0
    cap_k = cap_half_height_in(key_fs)
    dot_r, dot_sp = 0.084, 0.22
    for x0_k, n_fill, lbl in [(0.72, 1, "Stronger trade-off"), (4.05, 4, "Strongest architectural advantage")]:
        for d in range(4):
            filled = d < n_fill
            ax.add_patch(Circle((x0_k + d * dot_sp, ky), radius=dot_r,
                                facecolor=fill_col if filled else empty_col,
                                edgecolor=fill_col if filled else empty_edge, lw=0.9, zorder=4))
        ax.text(x0_k + 4 * dot_sp + 0.06, ky - cap_k, lbl, fontsize=key_fs, color=COL_INK, ha="left", va="baseline", zorder=5)

    ax.text(15.45, ky - cap_k,
            "Ratings compare physical electromagnetic and raw-material trade-offs across equivalent passenger-car torque classes",
            fontsize=9.0, color=COL_MUTED, ha="right", va="baseline", zorder=5)

    out = OUT_DIR / "09_advantages_and_tradeoffs_comparison_16x9.png"
    fig.savefig(out, dpi=300, facecolor="#FFFFFF")
    return fig, out


def main() -> int:
    missing = [str(p) for p in RAW_FILES.values() if not p.exists()]
    if missing:
        print("Missing raw 3D cutaway image(s):", missing, file=sys.stderr)
        return 1

    ft_src = ROOT.parent / "FigureTests" / "src"
    audit_fn = None
    settings = None
    if ft_src.exists():
        sys.path.insert(0, str(ft_src))
        from figure_tests.rules import Settings, audit_figure
        audit_fn = audit_figure
        settings = Settings(font="Luciole")

    total_faults = 0
    for spec in INDIVIDUAL_SPECS:
        fig, out = build_individual_plate(spec)
        if audit_fn is not None:
            faults = audit_fn(fig, str(out), settings=settings, tight=False)
            print(f"Plate {spec['id']:3s} ({out.name}): {len(faults)} fault(s)")
            for r, _w, msg in faults:
                print(f"  [{r}] {msg}")
            total_faults += len(faults)
        else:
            print(f"Saved: {out.name}")
        plt.close(fig)

    for tag, fn in [("08 ", build_plate_08_gallery), ("09 ", build_plate_09_advantages)]:
        fig, out = fn()
        if audit_fn is not None:
            faults = audit_fn(fig, str(out), settings=settings, tight=False)
            print(f"Plate {tag} ({out.name}): {len(faults)} fault(s)")
            for r, _w, msg in faults:
                print(f"  [{r}] {msg}")
            total_faults += len(faults)
        else:
            print(f"Saved: {out.name}")
        plt.close(fig)

    if audit_fn is not None:
        print(f"\nTOTAL FIGURETESTS v0.13.0 FAULTS ACROSS ALL 10 PLATES: {total_faults}")
    return 1 if total_faults else 0


if __name__ == "__main__":
    raise SystemExit(main())
