"""Turn the roller pair through the contact zone and measure overlap.

The positive roller's robots, widened by the card thickness, must never overlap the walls of
the negative roller's recesses. Radially the check uses the robots without the card: with
the original center distance (30.1 mm), a 1.2 mm robot in a 1.2 mm recess leaves 0.1 mm, so
a 0.4 mm card is squeezed by 0.3 mm at the recess bottom, exactly as with the original
rollers. A planted fault (recesses without clearance) must show overlap, which proves that
the check can fail.

Run: systemd-run --user --scope -p MemoryMax=4G cad run embosser/check_fit.py
"""

import math
import sys

import build123d as bd

sys.path.insert(0, "embosser")
import robot_rollers as rr  # noqa: E402

# One Spot (row 0) and one drone (row 1). Every other robot is one of these, turned by a
# multiple of 45 degrees, with the same neighbors.
SAMPLES = (0, 4)


def negative_body(depth, clear, roll_extra=0.0, close=0.0):
    body = rr.base_ring()
    for c in rr.recess_cutters(depth, clear, roll_extra, close):
        body -= c
    return body


def worst_overlap(neg, fat_bumps, half=0.65, step=0.02):
    """Largest overlap volume (mm3) over the rolling poses, with the pose where it happens."""
    worst = (0.0, None, None)
    layout = rr.motif_layout()
    for i in SAMPLES:
        theta = layout[i][1]
        n = int(2 * half / step) + 1
        for k in range(n):
            phi = -theta - half + k * step
            bump = fat_bumps[i].moved(bd.Location((0, 0, 0), (0, 0, 1), math.degrees(phi)))
            n_pose = neg.moved(bd.Location((rr.A, 0, 0), (0, 0, 1), math.degrees(-phi)))
            inter = bump & n_pose
            vol = sum(s.volume for s in inter.solids()) if inter else 0.0
            if vol > worst[0]:
                worst = (vol, i, round(phi, 3))
    return worst


if __name__ == "__main__":
    fat = rr.bumps(offset=rr.PAPER)
    design = worst_overlap(negative_body(rr.RECESS_DEPTH, rr.RECESS_CLEAR, rr.ROLL_EXTRA, rr.RECESS_CLOSE), fat)
    print(f"design: worst overlap {design[0]:.4f} mm3 (motif {design[1]}, phi {design[2]})", flush=True)
    fault = worst_overlap(negative_body(rr.RECESS_DEPTH, 0.0), fat)
    print(f"planted fault (no clearance): worst overlap {fault[0]:.4f} mm3 (motif {fault[1]}, phi {fault[2]})")
    ok = design[0] < 1e-3 and fault[0] > 1e-2
    print("OK" if ok else "FAILED")
    sys.exit(0 if ok else 1)
