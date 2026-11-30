"""Measure the original embosser rollers, gear and body from their STL meshes.

text-to-cad reads a mesh as data (`stl.read`: vertices and triangles), never as a shape, so
the sizes the robot rollers copy are measured here from the vertices.

Run: cad run embosser/checks/measure_original.py
"""

from pathlib import Path

import numpy as np
from cad import stl

ORIG = Path(__file__).resolve().parent.parent / "original"


def load(name):
    m = stl.read(ORIG / name)
    v = np.asarray(m.vertices, dtype=float)
    bb = m.bounding_box()
    c = np.array([(bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2, bb.min.Z])
    return v - c, bb


def roller(name, raised):
    v, bb = load(name)
    r = np.hypot(v[:, 0], v[:, 1])
    z = v[:, 2]
    length = bb.max.Z - bb.min.Z
    outer = r > 10.5
    mid = outer & (z > 1.5) & (z < length - 1.5)
    surf = r[mid].min() if raised else r[mid].max()  # the plain surface between the dots
    relief = r[mid].max() - surf if raised else surf - r[mid].min()
    half = np.maximum(np.abs(v[:, 0]), np.abs(v[:, 1]))
    out = [f"{name}: length {length:.2f}, surface r {surf:.2f}, {'raised' if raised else 'recess'} {relief:.2f}"]
    for end, zz in (("bottom", z), ("top", length - z)):
        sock = (r < 10.5) & (zz < length / 2)
        levels = np.unique(np.round(zz[sock], 3))  # flat faces: vertices only at their ends
        halves = [half[sock & (np.round(zz, 3) == lv)].max() for lv in levels]
        rim = outer & (np.round(zz, 3) == 0)
        out.append(f"  {end} end: outer r at the end face {r[rim].max():.2f}, socket levels "
                   + ", ".join(f"{lv:g} mm half {h:.3f}" for lv, h in zip(levels, halves)))
    print("\n".join(out))


def gear_peg(name):
    v, bb = load(name)
    z = v[:, 2]
    half = np.maximum(np.abs(v[:, 0]), np.abs(v[:, 1]))
    r = np.hypot(v[:, 0], v[:, 1])
    peg = z > 9.99
    levels = np.unique(np.round(z[peg], 3))
    print(f"{name}: height {bb.max.Z - bb.min.Z:.2f}, peg levels "
          + ", ".join(f"{lv:g} mm half {half[peg & (np.round(z, 3) == lv) & (r < 9)].max():.3f}" for lv in levels))


def body_axles(name, seeds, r_hole=6.8):
    v, _ = load(name)
    out = []
    for sx, sy in seeds:
        d = np.hypot(v[:, 0] - sx, v[:, 1] - sy)
        sel = (np.abs(d - r_hole) < 0.5) & (v[:, 2] > 2) & (v[:, 2] < 6)
        x, y = v[sel, 0], v[sel, 1]
        A = np.c_[2 * x, 2 * y, np.ones_like(x)]
        cx, cy, k = np.linalg.lstsq(A, x**2 + y**2, rcond=None)[0]
        out.append((cx, cy, np.sqrt(k + cx**2 + cy**2), sel.sum()))
    (x1, y1, r1, n1), (x2, y2, r2, n2) = out
    print(f"{name}: axle holes r {r1:.2f} and {r2:.2f} ({n1}, {n2} vertices), "
          f"center distance {np.hypot(x2 - x1, y2 - y1):.3f}")


roller("Embosser_Polkadot Positive.stl", raised=True)
roller("Embosser_Polkadot Negative.stl", raised=False)
roller("Embosser_Confetti Positive.stl", raised=True)
gear_peg("Embosser_Gear1.stl")
# seeds: the hole centers seen in a first section of the body, relative to its box center
body_axles("Embosser_Body.stl", [(15.06, 0.24), (-15.06, 0.24)])
