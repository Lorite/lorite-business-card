"""Join each robot ring to the core of an original roller.

The core is everything of the original roller inside a radius of 12 mm, which holds the
square gear sockets. The ring (radius 11.5 to 15 mm plus the robots) comes from
robot_rollers.py, exported to embosser/build/. The result is a printable STL per roller.

Run: uv run --with trimesh --with manifold3d --with numpy --with scipy --with networkx \
    python embosser/assemble.py
"""

import numpy as np
import trimesh

PAIRS = {
    "positive": ("embosser/original/Embosser_Polkadot Positive.stl", "embosser/build/positive_ring.stl"),
    "negative": ("embosser/original/Embosser_Polkadot Negative.stl", "embosser/build/negative_ring.stl"),
}

for name, (orig_path, ring_path) in PAIRS.items():
    orig = trimesh.load(orig_path)
    lo, hi = orig.bounds
    orig.apply_translation([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]])
    core_cut = trimesh.creation.cylinder(radius=12.0, height=60.2, sections=360)
    core_cut.apply_translation([0, 0, 30.0])
    core = trimesh.boolean.intersection([orig, core_cut], engine="manifold")
    ring = trimesh.load(ring_path)
    roller = trimesh.boolean.union([core, ring], engine="manifold")
    out = f"embosser/build/robot_{name}_roller.stl"
    roller.export(out)
    print(f"{out}: watertight {roller.is_watertight}, bodies {len(roller.split(only_watertight=False))}, "
          f"bounds {np.round(roller.bounds[1] - roller.bounds[0], 2)}, volume {roller.volume:.0f} mm3 "
          f"(original {orig.volume:.0f})")
