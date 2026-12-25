"""Which fit windows make the window error: AIC weight and shift from the average (MeV); relative numbers only, nothing is unblinded.

    PYTHONPATH=<repo> python3 workflows/window_spread.py <tag> <MeV per lattice unit>   (in the rhadron-gen image)"""
import sys,glob,numpy as np
from rhadron.analysis.m4 import *
from rhadron.analysis.gluelump import binned,principal_correlator,fit_windows,aic_weights
from rhadron.analysis.m3 import plateau_onset,sn_tmax
tag,k=sys.argv[1],float(sys.argv[2]); fs=sorted(glob.glob(f'/scratch/llee/rhadron/data/{tag}/quark/out/*_quark.h5')); D=load_quark(fs,exceptional_configs(fs)); K=sorted(set.intersection(*[set(v) for v in D.values()]))
g=load_glue(tag,K,'HYP2'); K=[x for x in K if x in g]
for n,b in (('0m',D['HYP2/rmeson_x/l1/ud/0m']),('1m',D['HYP2/rmeson_x/l1/ud/1m']),('R-glueball',g)):
    C=np.array([b[x] for x in K]); C=.5*(C+np.conj(C.swapaxes(2,3))).real; pc,_=principal_correlator(C,1,2); s=binned(pc.real,[(x[0],x[1],0.) for x in K],2)
    tm=max(4,min(pc.shape[1]-1,sn_tmax(s,pc.shape[1]-1,10. if n[0]=='R' else None))); on=plateau_onset(s,2,max(5,tm-1)); fl=min(on,max(2,tm-3)) if on is not None else None
    W=fit_windows(s,1,tm,tmin_floor=fl); w=aic_weights(W); E=sum(a*x['E'] for a,x in zip(w,W))
    print(tag,n,'tmax',tm,'onset',on,'bins',len(s),'|',' '.join('[%d,%d] w%.2f %+.0f chi2 %.1f/%d;'%(x['tmin'],x['tmax'],a,(x['E']-E)*k,x['chi2'],x['dof']) for a,x in sorted(zip(w,W),key=lambda z:-z[0])[:12]))
