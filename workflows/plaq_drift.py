"""Registered plaquette test (precision_plan.md, Amendment 2) for downloaded ensembles, from fetch.log (also for deleted configurations).\n\n    ~/rhadron_venv/bin/python workflows/plaq_drift.py <tag>"""
import re,sys,numpy as np
t=sys.argv[1]; Q={}
for l in open(f'/scratch/llee/rhadron/data/{t}/fetch.log'):
    m=re.search(r' s(\d) traj (\d+) plaq ([\d.]+)',l)
    if m: Q[int(m[1]),int(m[2])]=float(m[3])
K=sorted(Q); S=np.array([k[0] for k in K]); X=np.array([k[1] for k in K],float); Y=np.array([Q[k] for k in K]); print(t,len(K))
for s in np.unique(S):
    x,y=X[S==s],Y[S==s]; print(' stream',s,len(x),'traj %d-%d'%(x[0],x[-1]),'eighths 1e-6',[int(round((k.mean()-Y.mean())*1e6)) for k in np.array_split(y,8)],'se',int(y.std()/(len(y)/8)**.5*1e6))
def test(sel,b,lab):
    xs,ys=[],[]
    for s in np.unique(S[sel]):
        x,y=X[(S==s)&sel],Y[(S==s)&sel]
        for a in np.arange(x[0],x[-1]+1,b):
            g=(x>=a)&(x<a+b)
            if g.any(): xs.append(x[g].mean()); ys.append(y[g].mean())
    x,y=np.array(xs),np.array(ys); o=x.min(); B=None
    for tau in np.geomspace(30,2000,250):
        A=np.stack([np.ones_like(x),np.exp(-(x-o)/tau)],1); q,*_=np.linalg.lstsq(A,y,rcond=None); c=((A@q-y)**2).sum()
        if B is None or c<B[0]: B=(c,tau,*q)
    c,tau,P,A=B; sd=(c/(len(x)-3))**.5; d=(((y-y.mean())**2).sum()-c)/sd**2
    r={int(n):abs(A*np.exp(-(x[x>n]-o)/tau).mean())/(sd/(x>n).sum()**.5) for n in range(int(o//100*100),4600,100) if (x>n).sum()>4}
    print(' ',lab,'block',b,'n',len(x),'tau %.0f A %.0fe-6 dchi2 %.1f cut %s'%(tau,A*1e6,d,next((n for n,v in r.items() if v<=1),None)))
for b in (50,100,200,400): test(S>=0,b,'all')
for s in np.unique(S): test(S==s,50,'s%d'%s); test(S==s,200,'s%d'%s)
