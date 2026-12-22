"""Round 1 table maker for sky outside the common footprint. It does not separate the two modules; superseded by scripts/modules.py."""
import sys,warnings;sys.path.insert(0,'.');warnings.simplefilter('ignore')
from stack import *;from sw import repro_sw;from core import *
def go(lw,ra,dec,sw,half=205,sc=.125):
    A=np.load(D+lw);names=[str(n) for n in A['names']];t=np.array(A['mjd']);t=t-t[0];w,N=grid(ra,dec,half,sc)
    with ThreadPoolExecutor(3) as ex:
        CA=np.stack(list(ex.map(lambda n:repro(n,w,N)[0],names)));CB=np.stack(list(ex.map(lambda n:repro_sw(n.replace('f444w',sw),w,N)[0],names)))
    for C in (CA,CB):
        for k in range(len(C)):C[k]-=np.nanmedian(C[k])
    cok=np.isfinite(CA).all(0);cen=binary_dilation(cok,iterations=8);cov=(np.isfinite(CA)&np.isfinite(CB)).sum(0)
    sa=np.sort(CA,0);sb=np.sort(CB,0);r=np.where(cov>=3,1,0)
    s1=np.take_along_axis(sa,r[None],0)[0];s2=np.take_along_axis(sb,r[None],0)[0]
    st=binary_dilation(np.nan_to_num(s1)>.35,iterations=4)
    for th,rad in ((.07,4),(.5,9),(2,18),(8,36),(30,64)):
        k=np.nan_to_num(s2)>th
        if rad>9:k&=uniform_filter(k.astype('f4'),3)>.6
        st|=distance_transform_edt(~k)<=rad
    good=(cov>=2)&~st;print(lw,'good outer',(good&~cen).sum(),'centre',(good&cok).sum(),flush=True)
    H=lambda C:np.stack([box(np.where(good,c,np.nan),24).astype('f4') for c in C])
    X=H(CA);Y=H(CB)
    ly=6*1.4826*np.nanmedian(np.abs(Y));ny=(np.abs(Y)>ly*1.5);Y=np.clip(Y,-ly,ly);X=np.clip(X,-.5,.5);X[ny]=np.nan
    J=np.isfinite(X)&np.isfinite(Y);X[~J]=np.nan;Y[~J]=np.nan;nc=J.sum(0);good&=nc>=4;X-=np.nanmean(X,0);Y-=np.nanmean(Y,0)
    out={};yy,xx=np.mgrid[:N,:N];bl=(yy//80)*1000+xx//80
    for i in range(len(t)):
        for j in range(i+1,len(t)):
            dt=t[j]-t[i]
            if dt>50:continue
            ok0=np.isfinite(X[i]+X[j]+Y[i]+Y[j])&good
            for reg,rg in(('outer',~cen),('centre',cok)):
                ok=ok0&rg
                if ok.sum()<3e4:continue
                d=np.where(ok,X[i]-X[j],0);v=gaussian_filter(d**2,3)/np.maximum(gaussian_filter(ok.astype('f4'),3),.05);m=ok&(v>=np.quantile(v[ok],.7))
                x0,x1,y0,y1=X[i][m],X[j][m],Y[i][m],Y[j][m];out.setdefault(reg,[]).append((dt,bl[m],x0*y1-x1*y0,(x0-x1)**2/2))
    S=dict(region=[],i=[],j=[],dt=[],block=[],num=[],den=[],npix=[])
    for reg,q0 in out.items():
        for k,(dt,b,nu,de) in enumerate(q0):
            u,inv=np.unique(b,return_inverse=True)
            for a,v in zip(('region','i','dt','block','num','den','npix'),(np.full(len(u),reg),np.full(len(u),k),np.full(len(u),dt),u,np.bincount(inv,nu.astype('f8')),np.bincount(inv,de.astype('f8')),np.bincount(inv))):S[a].append(v)
    np.savez_compressed('%s_pair_blocks_demeaned.npz'%lw.split('444')[0],**{a:np.concatenate(v) for a,v in S.items() if v})
    rng=np.random.default_rng(0);res=[]
    for reg,q0 in out.items():
        for lo,hi in((3,12),(12,20),(20,35),(35,50),(3,50)):
            q=[o for o in q0 if lo<=o[0]<hi]
            if not q:continue
            b=np.concatenate([o[1] for o in q]);u,inv=np.unique(b,return_inverse=True);s=np.bincount(inv,np.concatenate([o[2] for o in q]).astype('f8'));sx=np.bincount(inv,np.concatenate([o[3] for o in q]).astype('f8'));v=s.sum()/sx.sum();e=np.std([s[k].sum()/sx[k].sum() for k in (rng.integers(0,len(s),len(s)) for _ in range(400))])
            res.append(dict(region=reg,lag=[lo,hi],pairs=len(q),blocks=len(s),antisym=float(v),err=float(e)));print(lw[:6],sw,reg,(lo,hi),'pairs',len(q),'blocks',len(s),'antisym %.4f +- %.4f z=%.1f'%(v,e,v/e),flush=True)
    json.dump(res,open('outer3_%s.json'%lw[:5],'w'),indent=1)
import json
go(*{'luna':('luna444c.npz',350.8625,56.8308,'f070w'),'greebo':('greebo444c.npz',350.25,58.2011,'f200w'),'maki':('maki444c.npz',347.675,59.9219,'f200w')}[sys.argv[1]])
