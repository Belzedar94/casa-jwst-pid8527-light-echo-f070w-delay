# templates fitted directly to the 12x12 covariance with the report's own two part model; block bootstrap of chi2 like residual differences
from common import *
z=np.load('cache_luna.npz');X,Y,act,t=z['X'],z['Y'],z['act'],z['t'];XY,XX,_,N=block_cov(X,Y,act);S=XX.sum(0)/N.sum();q=acf_fit(S,t);P=proj(12);d=t[None]-t[:,None];g=np.arange(.5,105)
T=json.load(open(os.path.join(RAW,'templates.json')));D={}
def tr(w):w=w/w.sum();return (P@(q[0]*np.exp(-(np.abs(d[...,None]-g)/q[1])**q[2])*w).sum(2)@P).ravel()
for k,tp in T.items():
    m=np.array(tp['mag']);D[k]=tr(10**(-.4*(np.interp(g,tp['t'],m)-m.min())))
for e in(20,30,45):D['exp%d'%e]=tr(np.exp(-g/e))
r=np.random.default_rng(2);idx=[np.arange(len(N))]+[r.integers(0,len(N),len(N)) for _ in range(300)]
C=np.array([(XY[k].sum(0)/N[k].sum()).ravel() for k in idx]);out={}
for k,v in D.items():
    for pr in(0,1):
        G=np.array(([S.ravel()] if pr else [])+[v,P.ravel()]).T;c=np.linalg.lstsq(G,C.T,rcond=None)[0];rs=((C.T-G@c)**2).sum(0);out[k,pr]=(rs,c[0,0],c[0].std() )
ref=out['SN1993J',1][0]
for k in D:print('%-10s'%k,'rms resid no prompt %.3f with prompt %.3f'%tuple(np.sqrt(out[k,p][0][0]/(C[0]**2).sum()) for p in(0,1)),'prompt %.1f+-%.1f'%(1e3*out[k,1][1],1e3*out[k,1][2]),'beats 1993J (with prompt) in %.0f%% of bootstraps'%(100*(out[k,1][0][1:]<ref[1:]).mean()))
