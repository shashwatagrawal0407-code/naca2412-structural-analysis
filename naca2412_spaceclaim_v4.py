# NACA 2412 wing section for ANSYS SpaceClaim (2026 R1)
# Author: Shashwat Agrawal
#
# v4: draws the aerofoil as three separate curves (upper surface, lower
# surface, blunt trailing edge) instead of one closed curve. After the
# sketch is pulled into a solid, the upper surface is then its own face,
# so the pressure load can be applied to the upper surface only.
#
# Run in SpaceClaim: Design tab > Script Editor > open this file > Run.
# Then press Pull (P), click the aerofoil face and type 1000 mm to make
# a 1 m span wing. Check the Structure tree shows ONE solid body.

import clr
import System
from System.Collections.Generic import List

CHORD = 0.5   # m

# NACA 2412, Selig order: upper surface TE -> LE, then lower surface LE -> TE
# (UIUC Airfoil Coordinates Database, normalised to chord = 1)
raw_points = [
    (1.0000,  0.0013), (0.9500,  0.0114), (0.9000,  0.0208), (0.8000,  0.0375),
    (0.7000,  0.0518), (0.6000,  0.0636), (0.5000,  0.0724), (0.4000,  0.0780),
    (0.3000,  0.0788), (0.2500,  0.0767), (0.2000,  0.0726), (0.1500,  0.0661),
    (0.1000,  0.0563), (0.0750,  0.0496), (0.0500,  0.0413), (0.0250,  0.0299),
    (0.0125,  0.0215), (0.0000,  0.0000),
    (0.0125, -0.0165), (0.0250, -0.0227), (0.0500, -0.0301), (0.0750, -0.0346),
    (0.1000, -0.0375), (0.1500, -0.0410), (0.2000, -0.0423), (0.2500, -0.0422),
    (0.3000, -0.0412), (0.4000, -0.0380), (0.5000, -0.0334), (0.6000, -0.0276),
    (0.7000, -0.0214), (0.8000, -0.0150), (0.9000, -0.0082), (0.9500, -0.0048),
    (1.0000, -0.0013),
]

i_le = raw_points.index((0.0000, 0.0000))
upper = raw_points[:i_le + 1]     # TE -> LE
lower = raw_points[i_le:]         # LE -> TE


def to_array(points):
    pts = List[Point2D]()
    for x, y in points:
        pts.Add(Point2D.Create(x * CHORD, y * CHORD))
    return pts.ToArray()


# open curves: closed flag (first argument) is False
r1 = SketchNurbs.CreateFrom2DPoints(False, to_array(upper))
r2 = SketchNurbs.CreateFrom2DPoints(False, to_array(lower))

# straight line closing the blunt trailing edge (1.3 mm thick)
te_top = Point2D.Create(upper[0][0] * CHORD, upper[0][1] * CHORD)
te_bot = Point2D.Create(lower[-1][0] * CHORD, lower[-1][1] * CHORD)
r3 = SketchLine.Create(te_top, te_bot)

print("upper surface:", r1.Success, " lower surface:", r2.Success, " trailing edge:", r3.Success)
