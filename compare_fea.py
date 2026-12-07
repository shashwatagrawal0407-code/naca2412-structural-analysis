# compare_fea.py
# Author: Shashwat Agrawal
#
# Compares the ANSYS results with beam theory and makes the plots used in the
# report:
#   figures/path_stress_vs_beam.png  spanwise bending stress along the top surface
#   figures/mesh_convergence.png     tip deflection, f1 and root stress vs mesh size
# Prints the comparison tables. Run: python compare_fea.py

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from hand_calcs import section, CHORD, SPAN, P, E, RHO

ROOT = Path(__file__).resolve().parent
RES, FIG = ROOT / "results", ROOT / "figures"
PATH_X = 0.039          # path height above the chord line in ANSYS (just inside the top surface)


def read_path(name):
    """Read an ANSYS path export (tab separated: index, length [m], value [Pa])."""
    rows = []
    text = (RES / name).read_text(encoding="utf-8-sig").replace("\r", "")
    for line in text.split("\n")[1:]:
        parts = [p for p in line.split("\t") if p.strip()]
        if len(parts) >= 3:
            rows.append((float(parts[1]), float(parts[2])))
    d = np.array(rows)
    return d[:, 0], d[:, 1] / 1e6


def main():
    s = section()
    w = P * CHORD
    beam = lambda z: w * (SPAN - z) ** 2 / 2 * (PATH_X - s["cy"]) / s["Ixx"] / 1e6
    tip = w * SPAN ** 4 / (8 * E * s["Ixx"]) * 1e3
    f1 = 1.8751 ** 2 / (2 * np.pi * SPAN ** 2) * np.sqrt(E * s["Ixx"] / (RHO * s["A"]))
    f3 = 4.6941 ** 2 / (2 * np.pi * SPAN ** 2) * np.sqrt(E * s["Ixx"] / (RHO * s["A"]))

    conv = pd.read_csv(RES / "ansys_results.csv")
    final = conv.iloc[-1]

    # Spanwise stress, final mesh
    z, sig = read_path("normal_stress_path_012.txt")
    b = beam(z)
    print("=== Spanwise bending stress on the top surface (x/c = 0.3), 12 mm mesh ===")
    print(f"{'y (m)':>7} {'ANSYS':>8} {'beam':>8} {'diff':>8}")
    for zz in [0.0, 0.01, 0.1, 0.25, 0.5, 0.75, 0.9]:
        i = np.argmin(abs(z - zz))
        print(f"{z[i]:7.3f} {sig[i]:8.3f} {b[i]:8.3f} {sig[i] - b[i]:+8.3f} MPa")
    mid = (z > 0.2) & (z < 0.8)
    print(f"mean difference between 0.2 and 0.8 m: {np.mean(abs(sig[mid] - b[mid]) / b[mid]) * 100:.1f} %")

    print("\n=== ANSYS (12 mm mesh) against beam theory ===")
    print(f"tip deflection : {final.tip_deflection_mm:.4f} mm vs {-tip:.4f} mm "
          f"({100 * (abs(final.tip_deflection_mm) - tip) / tip:+.1f} %)")
    print(f"mode 1 (flap)  : {final.f1_Hz:.2f} Hz vs {f1:.2f} Hz ({100 * (final.f1_Hz - f1) / f1:+.1f} %)")
    print(f"mode 3 (flap 2): {final.f3_Hz:.2f} Hz vs {f3:.2f} Hz ({100 * (final.f3_Hz - f3) / f3:+.1f} %)")

    print("\n=== Mesh convergence ===")
    for _, r in conv.iterrows():
        zz, ss = read_path(f"normal_stress_path_{int(round(r.element_size_m * 1000)):03d}.txt")
        i = np.argmin(abs(zz - 0.5))
        print(f"{r.element_size_m * 1000:4.0f} mm, {int(r.nodes):6d} nodes: tip {r.tip_deflection_mm:.4f} mm, "
              f"f1 {r.f1_Hz:.3f} Hz, stress at 0.5 m {ss[i]:.3f} MPa, at root face {r.path_stress_root_MPa:.2f} MPa")

    # Plot 1: stress along the span
    fig, ax = plt.subplots(figsize=(8, 4.5))
    zf = np.linspace(0, SPAN, 200)
    ax.plot(zf, beam(zf), "k--", lw=1.2, label="beam theory, M y / I")
    for name, lab in [("normal_stress_path_030.txt", "ANSYS 30 mm"), ("normal_stress_path_012.txt", "ANSYS 12 mm")]:
        zz, ss = read_path(name)
        ax.plot(zz, ss, ".-", ms=3, lw=0.8, label=lab)
    ax.set_xlabel("distance from root (m)")
    ax.set_ylabel("spanwise normal stress (MPa)")
    ax.set_title("Bending stress along the top surface at x/c = 0.3")
    ax.grid(alpha=0.3)
    ax.legend()
    ax.annotate("root face: rises with\nevery mesh refinement", xy=(0.0, 11.3), xytext=(0.18, 10.5),
                arrowprops=dict(arrowstyle="->", lw=0.8), fontsize=9)
    plt.tight_layout()
    plt.savefig(FIG / "path_stress_vs_beam.png", dpi=150)
    plt.close()

    # Plot 2: convergence
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.8))
    n = conv.nodes / 1000
    ax[0].plot(n, conv.tip_deflection_mm.abs(), "o-"); ax[0].axhline(tip, color="k", ls="--", lw=1)
    ax[0].set_title("tip deflection (mm)")
    ax[1].plot(n, conv.f1_Hz, "o-"); ax[1].axhline(f1, color="k", ls="--", lw=1)
    ax[1].set_title("1st bending frequency (Hz)")
    ax[2].plot(n, conv.path_stress_root_MPa, "o-", color="tab:red", label="at root face")
    mid_vals = []
    for _, r in conv.iterrows():
        zz, ss = read_path(f"normal_stress_path_{int(round(r.element_size_m * 1000)):03d}.txt")
        mid_vals.append(ss[np.argmin(abs(zz - 0.5))])
    ax[2].plot(n, mid_vals, "o-", color="tab:blue", label="at 0.5 m")
    ax[2].set_title("spanwise stress (MPa)")
    ax[2].legend(fontsize=8)
    for a in ax:
        a.set_xlabel("nodes (thousands)")
        a.grid(alpha=0.3)
    ax[0].text(0.98, 0.05, "dashed = beam theory", transform=ax[0].transAxes, ha="right", fontsize=8)
    plt.tight_layout()
    plt.savefig(FIG / "mesh_convergence.png", dpi=150)
    plt.close()
    print("\nsaved figures/path_stress_vs_beam.png and figures/mesh_convergence.png")


if __name__ == "__main__":
    main()
