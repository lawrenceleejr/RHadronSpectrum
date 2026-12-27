"""Compare Markov streams 0 and 1 (or, with --halves, the first and second half of every stream) in EQUAL fit windows
(differences only, so nothing is unblinded).

    PYTHONPATH=<repo> python3 workflows/stream_windows.py <tag> <MeV per lattice unit> [--halves]   (in the rhadron-gen image)"""
import sys,glob,numpy as np
from rhadron.analysis import m4
from rhadron.analysis.m4 import *
from rhadron.analysis.gluelump import binned,principal_correlator,fit_corr,jackknife_samples
tag,k=sys.argv[1],float(sys.argv[2])
fs=sorted(glob.glob(f'/scratch/llee/rhadron/data/{tag}/quark/out/*_quark.h5')); data=load_quark(fs,exceptional_configs(fs))
K=sorted(set.intersection(*[set(v) for v in data.values()])); g=load_glue(tag,K,'HYP2'); K=[x for x in K if x in g]
def E(byk,keys,w):
    C=np.array([byk[x] for x in keys]); Cs=.5*(C+np.conj(C.swapaxes(2,3))).real
    pc,_=principal_correlator(Cs,1,2); s=binned(pc.real,[(a[0],a[1],0.) for a in keys],2); t=np.arange(w[0],w[1]+1)
    # diagonal weights: 20-odd bins cannot support a full covariance
    cov=np.diag(np.diag(np.cov(s,rowvar=False)/len(s)))
    p=fit_corr(s.mean(0),cov,t,1)[0]; return p[1],np.array([fit_corr(j,cov,t,1,p0=p)[0][1] for j in jackknife_samples(s)])
H=lambda i:sum(((lambda v:v[:len(v)//2] if i==0 else v[len(v)//2:])([x for x in K if x[0]==q]) for q in sorted({x[0] for x in K})),[])
S=[H(0),H(1)] if '--halves' in sys.argv else [[x for x in K if x[0]==i] for i in(0,1)]; print(tag,'used',len(K),[len(s) for s in S])
err=lambda d:((len(d)-1)/len(d)*((d-d.mean())**2).sum())**.5
for j in('0m','1m'):
    m=data[f'HYP2/rmeson_x/l1/ud/{j}']
    for wm in((3,8),(3,10),(4,9),(5,10)):
        for wg in((3,7),(4,7)):
            r=[]
            for s in S:
                a,aj=E(m,s,wm); b,bj=E(g,s,wg); r.append((a-b,err(aj-bj),a,err(aj),b,err(bj)))
            q=lambda i,e:(k*(r[0][i]-r[1][i]),k*np.hypot(r[0][e],r[1][e]))
            print(j,'meson',wm,'glue',wg,('first-second half' if '--halves' in sys.argv else 's0-s1'),'splitting %+.0f(%.0f) | meson %+.0f(%.0f) | R-glueball %+.0f(%.0f) MeV'%(q(0,1)+q(2,3)+q(4,5)))
