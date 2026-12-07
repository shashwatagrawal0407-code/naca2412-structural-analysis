# Independent cross-check (Gmsh + CalculiX)

Optional. Rebuilds the same wing with open-source tools so the ANSYS results
can be checked against a second, unrelated FE solver.

Needs `gmsh` (4.x) and `ccx` (CalculiX 2.x) on the path, plus numpy.

```
python make_geo.py 0.020 1.0 0.005      # writes wing.geo: 20 mm elements, 5 mm near the trailing edge
gmsh wing.geo -3 -format msh2 -o wing.msh
python run_ccx.py wing.msh w_static     # writes w_static.inp (fixed root, 5000 Pa on upper surface)
python run_ccx.py wing.msh w_modal      # writes w_modal.inp (first 8 modes)
ccx w_static
ccx w_modal
python read_frd.py w_static.frd         # displacement and stress along the top surface
```

Frequencies are printed in `w_modal.dat`. The numbers from the run used in the
report are in `calculix_results.txt`.

`run_ccx.py` turns the 5000 Pa pressure into nodal forces itself: for each
quadratic triangle on the upper surface, a third of the face force goes to each
mid-side node (the consistent load for a 6-node triangle under uniform
pressure). The total comes out at 2500 N downward, as it should.
