"""Outliers, autocorrelation and effective energies relative to t = 3..6 for the meson correlators (nothing is unblinded).

    PYTHONPATH=<repo> python3 workflows/correlator_check.py <tag> <MeV per lattice unit>   (in the rhadron-gen image)"""
import sys,glob,numpy as np
from rhadron.analysis.m4 import *
from rhadron.analysis.gluelump import principal_correlator
tag,k=sys.argv[1],float(sys.argv[2]); fs=sorted(glob.glob(f'/scratch/llee/rhadron/data/{tag}/quark/out/*_quark.h5')); D=load_quark(fs,exceptional_configs(fs)); K=sorted(set.intersection(*[set(v) for v in D.values()]))
for n in ('HYP2/rmeson_x/l1/ud/1m','HYP2/rmeson_x/l1/ud/0m','HYP2/rmeson_x/l1/ss/1m'):
    b=D[n]; C=np.array([b[x] for x in K]); C=.5*(C+np.conj(C.swapaxes(2,3))).real; pc,_=principal_correlator(C,1,2); pc=pc.real
    m=pc.mean(0); s=pc.std(0,ddof=1); N=len(K); T=min(14,pc.shape[1])
    eff=lambda c:np.log(c[:-1]/c[1:])
    z=(pc-m)/s; r1=[np.corrcoef(*[np.concatenate([z[[i for i,x in enumerate(K) if x[0]==q],t][a:b_] for q in (0,1)]) for a,b_ in((None,-1),(1,None))])[0,1] for t in range(1,T)]
    e=eff(m[:T]); jk=np.array([eff((m[:T]*N-pc[i,:T])/(N-1)) for i in range(N)]); de=np.sqrt((N-1)/N*((jk-jk.mean(0))**2).sum(0))
    ref=np.average(e[3:7],weights=1/de[3:7]**2)
    print(tag,n[5:],'N',N,'| m_eff - <t=3..6> MeV:',' '.join('%d:%+.0f(%.0f)'%(t,(e[t]-ref)*k,de[t]*k) for t in range(2,T-1)))
    print('    max |z| per t:',' '.join('%.1f'%abs(z[:,t]).max() for t in range(3,T)),'| S/N',' '.join('%.0f'%(m[t]/s[t]*N**.5) for t in range(3,T)),'| rho1',' '.join('%+.2f'%x for x in r1[2:]))
    i=np.argmax(abs(z[:,6:13]).sum(1)); print('    most unusual config',K[i],'z(6..12)',z[i,6:13].round(1))
