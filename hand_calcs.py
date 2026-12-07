# hand_calcs.py
# Author: Shashwat Agrawal
#
# Beam-theory predictions for the NACA 2412 wing, used to check the ANSYS
# results. Section properties come from the same coordinates as the
# SpaceClaim script, splined through the points the way SpaceClaim's NURBS
# curve is.
#
# Model: solid aluminium wing, chord 0.5 m, span 1.0 m, root face fixed,
# 5000 Pa pressure on the upper surface (net 2500 N/m downward).

import numpy as np
from scipy.interpolate import splprep, splev

CHORD, SPAN, P = 0.5, 1.0, 5000.0          # m, m, Pa
E, NU, RHO = 71e9, 0.33, 2770.0            # ANSYS "Aluminum Alloy"
G = E / (2 * (1 + NU))


def section(path="naca2412.dat", n=4000):
    pts = np.loadtxt(path, skiprows=1) * CHORD
    tck, _ = splprep([pts[:, 0], pts[:, 1]], s=0, k=3)
    x, y = splev(np.linspace(0, 1, n), tck)
    xs, ys = np.append(x, x[0]), np.append(y, y[0])
    cr = xs[:-1] * ys[1:] - xs[1:] * ys[:-1]
    A = cr.sum() / 2
    sgn = np.sign(A); A = abs(A); cr = cr * sgn
    cx = ((xs[:-1] + xs[1:]) * cr).sum() / (6 * A)
    cy = ((ys[:-1] + ys[1:]) * cr).sum() / (6 * A)
    Ixx = ((ys[:-1] ** 2 + ys[:-1] * ys[1:] + ys[1:] ** 2) * cr).sum() / 12 - A * cy ** 2
    Iyy = ((xs[:-1] ** 2 + xs[:-1] * xs[1:] + xs[1:] ** 2) * cr).sum() / 12 - A * cx ** 2
    # torsion constant, thin-section estimate J = (1/3) * integral of t^3 along the chord
    xu = np.linspace(0, CHORD, 2000)
    up, lo = pts[: np.argmin(pts[:, 0]) + 1][::-1], pts[np.argmin(pts[:, 0]):]
    t = np.interp(xu, up[:, 0], up[:, 1]) - np.interp(xu, lo[:, 0], lo[:, 1])
    J = np.trapezoid(t ** 3, xu) / 3
    return dict(A=A, cx=cx, cy=cy, Ixx=Ixx, Iyy=Iyy, J=J, Ip=Ixx + Iyy, pts=pts)


def main():
    s = section()
    w = P * CHORD                      # load per metre of span (projected upper surface)
    m = RHO * s["A"]                   # mass per metre
    print("=== Section properties (chord 0.5 m) ===")
    print(f"area A            : {s['A'] * 1e4:.2f} cm^2")
    print(f"centroid (x, y)   : {s['cx'] * 1e3:.1f} mm, {s['cy'] * 1e3:.2f} mm")
    print(f"I flapwise (Ixx)  : {s['Ixx'] * 1e8:.1f} cm^4")
    print(f"I chordwise (Iyy) : {s['Iyy'] * 1e8:.0f} cm^4")
    print(f"J (thin-section)  : {s['J'] * 1e8:.1f} cm^4")
    print(f"wing mass         : {m * SPAN:.1f} kg")

    print("\n=== Static, cantilever with uniform load w = p x c ===")
    print(f"w = {w:.0f} N/m, total {w * SPAN:.0f} N, root moment {w * SPAN ** 2 / 2:.0f} N m")
    print(f"tip deflection wL^4/(8EI)           : {w * SPAN ** 4 / (8 * E * s['Ixx']) * 1e3:.3f} mm")
    y_top = 0.0788 * CHORD - s["cy"]                # top surface at x/c = 0.3
    y_bot = -0.0412 * CHORD - s["cy"]
    print("spanwise bending stress at x = 150 mm (x/c = 0.3), sigma = M y / I:")
    for z in [0.25, 0.5, 0.75]:
        M = w * (SPAN - z) ** 2 / 2
        print(f"  z = {z:.2f} m: top {M * y_top / s['Ixx'] / 1e6:+.3f} MPa, bottom {M * y_bot / s['Ixx'] / 1e6:+.3f} MPa")
    M0 = w * SPAN ** 2 / 2
    print(f"nominal root stress (top)             : {M0 * y_top / s['Ixx'] / 1e6:.2f} MPa")

    print("\n=== Natural frequencies, cantilever beam ===")
    beta = [1.8751, 4.6941]
    f = lambda b, EI: b ** 2 / (2 * np.pi * SPAN ** 2) * np.sqrt(EI / m)
    print(f"1st flapwise bending : {f(beta[0], E * s['Ixx']):.1f} Hz")
    print(f"2nd flapwise bending : {f(beta[1], E * s['Ixx']):.1f} Hz")
    print(f"1st chordwise bending: {f(beta[0], E * s['Iyy']):.0f} Hz (beam theory overestimates, span is only 2 chords)")
    ft = 1 / (4 * SPAN) * np.sqrt(G * s["J"] / (RHO * s["Ip"]))
    print(f"1st torsion          : {ft:.0f} Hz (rough: thin-section J, no warping restraint)")


if __name__ == "__main__":
    main()
