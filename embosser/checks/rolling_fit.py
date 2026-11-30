"""Roll the embosser pair through one pattern period and check that nothing collides.

Plugin-native replacement of the old check_fit.py: `cad.model.interference` on the
roller_pair mechanism at roll angles 0 to 89 degrees (the pattern repeats every 90). The
card wrap (robots widened by the card thickness) sits on the positive roller on purpose, so
that pair is a fit. The planted fault, roller_pair_no_clearance, must collide, which proves
the check can fail.

Run: cad run embosser/checks/rolling_fit.py [step_deg]
"""

import sys
from pathlib import Path

import build123d  # noqa: F401  (the models need cad's build123d integration)
import cad

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import robot_rollers as rr  # noqa: E402

FITS = [("*card_wrap*", "*positive_roller*")]
STEP = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
CHUNK = 10  # poses per call: the check stops itself after 20 minutes


def run(handle, angles):
    found, unmeasured = [], []
    for i in range(0, len(angles), CHUNK):
        poses = [{"roll": a} for a in angles[i:i + CHUNK]]
        res = cad.model.interference(handle, poses=poses, fits=FITS)
        found += [f for f in res.findings if getattr(f, "severity", "") == "error" or "overlap" in str(getattr(f, "code", ""))]
        if not res.ok and not found:
            unmeasured.append(str(res.findings)[:300])
        print(f"  roll {angles[i]:g} to {angles[min(i + CHUNK, len(angles)) - 1]:g}: "
              f"{'clear' if res.ok else 'FINDINGS'}", flush=True)
        if found:
            break
    return found, unmeasured


angles = [round(k * STEP, 3) for k in range(int(90 / STEP))]
print("planted fault (no clearance):", flush=True)
fault, _ = run(rr.roller_pair_no_clearance(), angles)
print("design:", flush=True)
design, unmeasured = run(rr.roller_pair(), angles)
for f in (fault[:2] + design[:3]):
    print(" ", getattr(f, "message", f))
ok = bool(fault) and not design and not unmeasured
print("OK" if ok else f"FAILED (fault found: {bool(fault)}, design findings: {len(design)}, unmeasured: {unmeasured})")
sys.exit(0 if ok else 1)
