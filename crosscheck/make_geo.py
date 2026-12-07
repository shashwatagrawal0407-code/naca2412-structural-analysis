import numpy as np, sys
lc=float(sys.argv[1]); L=float(sys.argv[2]) if len(sys.argv)>2 else 1.0; lte=float(sys.argv[3]) if len(sys.argv)>3 else lc/4
pts=np.loadtxt('naca2412.dat',skiprows=1)*0.5
iLE=int(np.argmin(pts[:,0]))
out=['SetFactory("OpenCASCADE");']
for i,(x,y) in enumerate(pts):
    s=lte if (x>0.45) else lc
    out.append(f'Point({i+1}) = {{{x}, {y}, 0, {s}}};')
n=len(pts)
up=','.join(str(i+1) for i in range(0,iLE+1)); lo=','.join(str(i+1) for i in range(iLE,n))
out+= [f'Spline(1) = {{{up}}};', f'Spline(2) = {{{lo}}};', f'Line(3) = {{{n}, 1}};',
 'Curve Loop(1) = {1,2,3};','Plane Surface(1) = {1};',
 f'out[] = Extrude {{0,0,{L}}} {{ Surface{{1}}; }};',
 'Physical Volume("wing") = {out[1]};',
 'Physical Surface("root") = {1};',
 'Physical Surface("upper") = {out[2]};',   # lateral face from Spline(1)
 'Mesh.ElementOrder = 2;','Mesh.SecondOrderLinear = 0;','Mesh.HighOrderOptimize = 1;',
 f'Mesh.MeshSizeMax = {lc};','Mesh.MeshSizeFromCurvature = 12;','Mesh.Algorithm3D = 1;']
open('wing.geo','w').write('\n'.join(out)+'\n')
