"""Embosser rollers with small Spot and Crazyflie silhouettes.

For the Makerspace.Online "Business Card Embosser" (https://makerworld.com/en/models/148536,
CC BY-NC-SA 4.0). This remix keeps that license.

These models are the outer rings (radius 11.5 to 15 mm). assemble.py joins each ring to the
core of an original roller (radius below 12 mm, with the square gear sockets), so the gears,
the body and the assembly stay exactly as the designer made them.

Sizes measured from the original STL files (2026-11-30):
- both rollers: base radius 15.0 mm, length 60 mm, 0.6 mm chamfer at both ends
- raised pattern 1.2 mm high, recesses 1.2 mm deep
- axle holes in the body 30.1 mm apart, so the two surfaces almost touch (0.1 mm)
- phase rule (fitted on the Confetti pair): both rollers stand the same way up, and a dot at
  angle t on the positive roller meets a recess at angle -t on the negative one, modulo 90
  degrees. The square socket fits in 4 positions, so the pattern repeats every 90 degrees.

check_fit.py turns the pair through the rolling motion and measures any overlap.
"""

import math

import build123d as bd
from cad import model

R = 15.0  # base radius of both rollers, mm
L = 60.0  # roller length, mm
CHAMFER = 0.6  # outer chamfer at both ends (the original: radius 14.7 at 0.3 mm from the end)
R_CORE = 11.5  # inner radius of the ring; the original core (r < 12) overlaps it

H = 1.2  # height of the raised robots, as the original dots
PAPER = 0.4  # card thickness (300 g/m2 Invercote Creato is about 0.4 mm), mm
A = 30.1  # center distance of the two rollers, from the body's axle holes
GAP = A - 2 * R  # 0.1 mm: the card is squeezed, as with the original rollers

RECESS_DEPTH = 1.2  # as the original recesses
RECESS_CLEAR = PAPER + 0.2  # 2D widening of the recess: paper wrap plus a margin
ROLL_EXTRA = 0.6  # extra recess length along the rolling direction, each way (check_fit.py)
RECESS_CLOSE = 0.8  # fill gaps under 2 x 0.8 mm in a recess outline: no fins under the 0.8 mm printable wall

ROW_Z = [7.0, 18.5, 30.0, 41.5, 53.0]  # row centers along the roller
PERIOD = 90.0  # degrees: the pattern repeats every quarter turn

POS_COLOR = "#f2c94c"  # Spot yellow
NEG_COLOR = "#3b4a6b"


def stroke(p1, p2, w):
    """A straight bar of width w with round ends, from p1 to p2."""
    (x1, y1), (x2, y2) = p1, p2
    length = math.hypot(x2 - x1, y2 - y1)
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    bar = bd.Pos((x1 + x2) / 2, (y1 + y2) / 2) * bd.Rot(0, 0, ang) * bd.Rectangle(length, w)
    return bar + bd.Pos(x1, y1) * bd.Circle(w / 2) + bd.Pos(x2, y2) * bd.Circle(w / 2)


def spot_2d():
    """Side view of Spot, facing +x, about 10.6 x 6.8 mm. Smallest width 1.1 mm."""
    body = bd.Pos(0, 1.0) * bd.RectangleRounded(7.6, 2.0, 0.5)
    head = bd.Polygon((3.2, 2.0), (5.3, 1.55), (5.3, 0.25), (3.2, 0.0), align=None)
    payload = bd.Pos(-1.0, 2.35) * bd.RectangleRounded(3.4, 0.9, 0.3)
    legs = bd.Sketch()
    for hip in (-2.6, 2.4):
        knee = (hip - 1.3, -1.4)
        foot = (hip + 0.1, -3.2)
        legs += stroke((hip, 0.3), knee, 1.1) + stroke(knee, foot, 1.1)
        legs += bd.Pos(*foot) * bd.Circle(0.75)
    shape = body + head + payload + legs
    return bd.Pos(0, 0.4) * shape  # center it vertically


def drone_2d():
    """Top view of a quadrotor (Crazyflie-like X frame), about 8.6 x 8.6 mm."""
    d = 2.5  # motor offset from the center along x and y
    shape = bd.RectangleRounded(2.8, 2.8, 0.6)
    shape += stroke((-d, -d), (d, d), 1.1) + stroke((-d, d), (d, -d), 1.1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            shape += bd.Pos(sx * d, sy * d) * bd.Circle(1.8)
    return shape


def motif_layout():
    """(sketch, angle in rad, z) for every robot.

    Rows alternate Spot and drone. Each row has one robot per 90 degrees, and odd rows are
    turned by 45 degrees, so the pattern repeats every 90 degrees.
    """
    spot, drone = spot_2d(), drone_2d()
    out = []
    for r, z in enumerate(ROW_Z):
        sketch = spot if r % 2 == 0 else drone
        for c in range(int(360 / PERIOD)):
            deg = c * PERIOD + (PERIOD / 2 if r % 2 else 0.0)
            out.append((sketch, math.radians(deg), z))
    return out


def radial_prism(sketch, z, reach):
    """Extrude a 2D motif (u along the circumference, v along the axis) radially along +X."""
    face = bd.Plane.YZ * (bd.Pos(0, z) * sketch)
    return bd.extrude(face, amount=reach)


def cylinder(r, length=L):
    return bd.Cylinder(r, length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))


def annulus(r_in, r_out, length=L):
    return cylinder(r_out, length) - cylinder(r_in, length)


def base_ring():
    """Plain ring from R_CORE to R, with the original 0.6 mm chamfer at both outer edges."""
    ring = annulus(R_CORE, R)
    outer = ring.edges().filter_by(bd.GeomType.CIRCLE).filter_by(lambda e: e.radius > R - 0.01)
    return bd.chamfer(outer, CHAMFER)


def bumps(offset=0.0, extra_h=0.0):
    """Raised robots of the positive roller, in its own frame. offset widens them in 2D."""
    ring = annulus(R - 0.5, R + H + extra_h)
    parts = []
    for sketch, ang, z in motif_layout():
        s = bd.offset(sketch, amount=offset) if offset else sketch
        parts.append(bd.Rot(0, 0, math.degrees(ang)) * (radial_prism(s, z, R + H + 3) & ring))
    return parts


def recess_cutters(depth, clear, roll_extra=0.0, close=0.0):
    """Static recesses of the negative roller, in its own frame.

    A robot at angle t on the positive roller meets the negative roller at angle pi - t (equal
    to -t modulo 90 degrees, the rule measured on the original rollers), and the
    circumferential direction is mirrored there. The 2D motif is mirrored, widened by `clear`
    (paper wrap plus margin), stretched by `roll_extra` each way along the rolling direction
    (the robot's front and rear edges sweep while they roll in and out), closed by `close`
    (gaps narrower than 2 x close, such as between Spot's legs, become recess, because the
    fins left there are thinner than a 0.4 mm nozzle can print), and cut `depth` deep.
    """
    ring = annulus(R - depth, R + 2)
    parts = []
    for sketch, ang, z in motif_layout():
        mirrored = bd.mirror(sketch, about=bd.Plane.YZ)
        s = bd.offset(mirrored, amount=clear)
        if roll_extra:
            s = bd.Pos(-roll_extra, 0) * s + s + bd.Pos(roll_extra, 0) * s
        if close:
            s = bd.offset(bd.offset(s, amount=close), amount=-close)
        parts.append(bd.Rot(0, 0, math.degrees(math.pi - ang)) * (radial_prism(s, z, R + 3) & ring))
    return parts


@model
def positive_ring():
    body = base_ring()
    for b in bumps():
        body += b
    body.label = "positive_ring"
    body.color = POS_COLOR
    return body


@model
def negative_ring():
    body = base_ring()
    for c in recess_cutters(RECESS_DEPTH, RECESS_CLEAR, ROLL_EXTRA, RECESS_CLOSE):
        body -= c
    body.label = "negative_ring"
    body.color = NEG_COLOR
    return body


@model
def ring_pair():
    pos = positive_ring().shape
    neg = negative_ring().shape.moved(bd.Location((A, 0, 0)))
    pos.label, neg.label = "positive_ring", "negative_ring"
    return bd.Compound([pos, neg])


if __name__ == "__main__":
    positive_ring()
    negative_ring()
    ring_pair()
