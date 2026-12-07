import numpy as np, sys
def read(frd):
    L=open(frd).read().split('\n'); nodes={}; res={}
    i=0
    while i<len(L):
        l=L[i]
        if l.startswith('    2C'):
            i+=1
            while not L[i].startswith(' -3'):
                s=L[i]; nodes[int(s[3:13])]=(float(s[13:25]),float(s[25:37]),float(s[37:49])); i+=1
        elif l.startswith(' -4  DISP') or l.startswith(' -4  STRESS'):
            name=l.split()[1]; d={}; i+=1
            while L[i].startswith(' -5'): i+=1
            while not L[i].startswith(' -3'):
                s=L[i]; k=int(s[3:13]); vals=[float(s[13+12*j:25+12*j]) for j in range((len(s)-13)//12)]; d[k]=vals; i+=1
            res[name]=d
        i+=1
    return nodes,res
if __name__=='__main__':
    nodes,res=read(sys.argv[1])
    ids=np.array(list(nodes)); X=np.array([nodes[k] for k in ids])
    U=np.array([res['DISP'][k][:3] for k in ids]); S=np.array([res['STRESS'][k][:6] for k in ids])
    sxx,syy,szz,sxy,syz,szx=S.T
    vm=np.sqrt(0.5*((sxx-syy)**2+(syy-szz)**2+(szz-sxx)**2)+3*(sxy**2+syz**2+szx**2))
    tip=X[:,2]>X[:,2].max()-1e-9
    print('max |U| %.4f mm, tip mean Uy %.4f mm'%(np.linalg.norm(U,axis=1).max()*1e3, U[tip,1].mean()*1e3))
    print('max von Mises %.2f MPa at z=%.4f'%(vm.max()/1e6, X[vm.argmax(),2]))
    for zp in [0.25,0.5,0.75]:
        for side,sel in [('top',X[:,1]>0.02),('bottom',X[:,1]<-0.01)]:
            m=sel & (np.abs(X[:,2]-zp)<0.012) & (np.abs(X[:,0]-0.15)<0.012)
            if m.sum()==0: continue
            j=np.where(m)[0][np.argmax(np.abs(X[m,1]))]
            print(f'z={zp} {side}: node at x={X[j,0]:.3f} y={X[j,1]:.4f} z={X[j,2]:.3f}  sigma_zz={szz[j]/1e6:.3f} MPa  vm={vm[j]/1e6:.3f} MPa')
