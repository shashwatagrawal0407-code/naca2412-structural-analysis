import numpy as np, sys, subprocess, re
msh=sys.argv[1]; tag=sys.argv[2]; P=5000.0
E,nu,rho=71e9,0.33,2770.0
lines=open(msh).read().split('\n')
def block(name):
    i=lines.index('$'+name); n=int(lines[i+1]); return lines[i+2:i+2+n]
phys={}
for l in block('PhysicalNames'):
    d,t,nm=l.split(); phys[nm.strip('"')]=int(t)
nodes={}
for l in block('Nodes'):
    a=l.split(); nodes[int(a[0])]=tuple(map(float,a[1:4]))
tets=[];tri=[]
for l in block('Elements'):
    a=list(map(int,l.split())); et,nt=a[1],a[2]; tg=a[3:3+nt]; con=a[3+nt:]
    if et==11: tets.append(con)
    if et==9 and tg[0]==phys['upper']: tri.append(con)
X=np.array([nodes[k] for k in sorted(nodes)]); ids=np.array(sorted(nodes))
idx={k:i for i,k in enumerate(ids)}
# loads: uniform pressure on tri6 -> 1/3 of face area on each midside node, corners 0
F={}
cx,cy=0.2102,0.0078
tot=np.zeros(3)
for c in tri:
    p=[np.array(nodes[k]) for k in c[:3]]
    nvec=np.cross(p[1]-p[0],p[2]-p[0])/2; A=np.linalg.norm(nvec); n=nvec/A
    cen=sum(p)/3
    if (cen[0]-cx)*n[0]+(cen[1]-cy)*n[1] < 0: n=-n   # make outward
    f=-P*A*n/3
    for k in c[3:6]:
        F[k]=F.get(k,0)+f; tot+=f
root=[k for k in ids if abs(nodes[k][2])<1e-9]
with open(f'{tag}.inp','w') as o:
    o.write('*NODE\n'); [o.write(f'{k},{x:.9g},{y:.9g},{z:.9g}\n') for k,(x,y,z) in zip(ids,X)]
    o.write('*ELEMENT,TYPE=C3D10,ELSET=WING\n')
    for i,c in enumerate(tets):
        cc=[c[0],c[1],c[2],c[3],c[4],c[5],c[6],c[7],c[9],c[8]]
        o.write(f'{i+1},'+','.join(map(str,cc))+'\n')
    o.write('*NSET,NSET=ROOT\n'+'\n'.join(map(str,root))+'\n')
    o.write(f'*MATERIAL,NAME=AL\n*ELASTIC\n{E},{nu}\n*DENSITY\n{rho}\n*SOLID SECTION,ELSET=WING,MATERIAL=AL\n')
    o.write('*BOUNDARY\nROOT,1,3\n')
    if tag.endswith('static'):
        o.write('*STEP\n*STATIC\n*CLOAD\n')
        for k,f in F.items():
            for d in range(3):
                if abs(f[d])>0: o.write(f'{k},{d+1},{f[d]:.9g}\n')
        o.write('*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n')
    else:
        o.write('*STEP\n*FREQUENCY\n8\n*NODE FILE\nU\n*END STEP\n')
print('nodes',len(ids),'tets',len(tets),'upper faces',len(tri),'total load N',tot.round(2))
