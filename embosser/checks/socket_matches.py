"""Compare the modeled roller ends with the original mesh.

Every vertex of the original Polkadot rollers in the socket (r < 10.5 mm) and on the rounded
outer rim (r > 13 mm, within 1.2 mm of an end face) must lie on the surface of the modeled
plain roller. Prints the largest distance per region.

Run: cad run embosser/checks/socket_matches.py
"""

import sys
from pathlib import Path

import build123d as bd
import numpy as np
from cad import stl

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import robot_rollers as rr  # noqa: E402

surface = bd.Compound(rr.plain_roller().faces())
worst = 0.0
for name in ("Embosser_Polkadot Positive.stl", "Embosser_Polkadot Negative.stl"):
    m = stl.read(HERE.parent / "original" / name)
    v = np.array(m.vertices, dtype=float)
    bb = m.bounding_box()
    v -= [(bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2, bb.min.Z]
    r = np.hypot(v[:, 0], v[:, 1])
    zz = np.minimum(v[:, 2], rr.L - v[:, 2])
    for region, sel in (("socket", r < 10.5), ("rounded rim", (r > 13) & (zz < 1.2))):
        pts = np.unique(np.round(v[sel], 4), axis=0)
        d = np.array([surface.distance_to(bd.Vector(*p)) for p in pts])
        worst = max(worst, d.max())
        print(f"{name} {region}: {len(pts)} vertices, max distance {d.max():.4f} mm, mean {d.mean():.4f} mm")
print("OK" if worst < 0.02 else f"FAILED: {worst:.3f} mm")
sys.exit(0 if worst < 0.02 else 1)
