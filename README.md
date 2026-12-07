# NACA 2412 Wing: Static and Modal FEA in ANSYS

Static and modal analysis of a solid aluminium wing with a NACA 2412 section (0.5 m chord, 1 m span) in ANSYS Mechanical 2026 R1. The results are checked three ways: a mesh convergence study, beam-theory hand calculations, and an independent model in Gmsh and CalculiX.

The full write-up is in [`report/NACA2412_Wing_FEA_Report.pdf`](report/NACA2412_Wing_FEA_Report.pdf).

![Mode 1](figures/mode1.png)

## Model

- Geometry: NACA 2412 coordinates from the UIUC Airfoil Database, scaled to 0.5 m chord and pulled to a 1 m span in SpaceClaim with [`naca2412_spaceclaim_v4.py`](naca2412_spaceclaim_v4.py). Upper surface, lower surface and blunt trailing edge are drawn as separate curves so the upper surface is its own face.
- Material: ANSYS Aluminum Alloy (E = 71 GPa, ν = 0.33, ρ = 2770 kg/m³)
- Root face fixed; 5000 Pa on the upper surface (2500 N/m of span)
- Quadratic swept hex mesh, final size 12 mm (66,093 nodes)

## Results

| | ANSYS (12 mm mesh) | Beam theory | CalculiX check |
|---|---|---|---|
| Tip deflection | 1.016 mm | 1.008 mm | 1.016 mm |
| Spanwise stress at 0.5 m, top surface | 2.26 MPa | 2.23 MPa | 2.37 MPa at 0.49 m |
| Mode 1, flapwise bending | 42.15 Hz | 41.3 Hz | 42.16 Hz |
| Mode 2, torsion | 199.04 Hz | about 188 Hz | 198.98 Hz |
| Mode 3, 2nd flapwise bending | 256.44 Hz | 258.7 Hz | 256.47 Hz |
| Mode 4, chordwise bending | 301.02 Hz | 333 Hz* | 301.15 Hz |

\*Beam theory overestimates the chordwise mode because the span is only two chords long.

Along the span, the bending stress on the top surface matches M y / I to within 2.4 % on average between 20 % and 80 % of the span:

![Stress along the span](figures/path_stress_vs_beam.png)

## Mesh convergence and the root singularity

| Element size | Nodes | Tip deflection | f1 | Stress at 0.5 m | Stress on root face |
|---|---|---|---|---|---|
| 30 mm | 6,562 | 1.0138 mm | 42.201 Hz | 2.259 MPa | 9.81 MPa |
| 20 mm | 17,653 | 1.0155 mm | 42.168 Hz | 2.262 MPa | 10.35 MPa |
| 15 mm | 36,304 | 1.0160 mm | 42.158 Hz | 2.265 MPa | 10.90 MPa |
| 12 mm | 66,093 | 1.0163 mm | 42.152 Hz | 2.263 MPa | 11.33 MPa |

Everything away from the root converges to within 0.1 %. The stress on the fixed root face rises about 5 % with every refinement and never settles. That is a singularity of the idealised fully fixed support, not a real stress, so the design stresses are read away from it.

![Convergence](figures/mesh_convergence.png)

## Files

```
naca2412.dat                 NACA 2412 coordinates (UIUC)
naca2412_spaceclaim_v4.py    SpaceClaim script that draws the section
hand_calcs.py                section properties and beam-theory predictions
compare_fea.py               compares ANSYS with beam theory, makes the plots
results/                     ANSYS path exports for all four meshes, convergence table, script outputs
figures/                     ANSYS result images and generated plots
crosscheck/                  independent Gmsh + CalculiX model
report/                      report (PDF and Word)
```

Run the Python checks with:

```
pip install numpy scipy pandas matplotlib
python hand_calcs.py
python compare_fea.py
```

## Limitations

The wing is solid, so it is far stronger and heavier than a real wing (factor of safety about 32, 57 kg per metre). The load is a uniform pressure rather than a real lift distribution, and the root is fully fixed. Modelling a hollow skin-and-spar section with shell elements is the next step.

## Note on the first version

An earlier version of this project modelled a 12 mm slice of aerofoil supported on its trailing edge, and reported a 5,640 MPa peak stress that was a singularity. Appendix A of the report lists every change.

## Author

Shashwat Agrawal, B.Tech Aeronautical Engineering, Manipal Institute of Technology
