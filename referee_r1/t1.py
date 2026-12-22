# reproduction, model free antisymmetry, zero lag and lagged injections, static leakage in pair statistic, registration
from common import *
from scipy.ndimage import shift as ndshift, gaussian_filter as gf
f=sys.argv[1];CA,ta,oa=load(f,'f444w');CB,tb,_=load(f,F[f]);t=ta-ta[0]
X,Y,act,sky,led=prepare(CA,CB);print(f,led['used'],'max |tA-tB| d',abs(ta-tb).max())
XY,XX,YY,N=block_cov(X,Y,act);S=XX.sum(0)/N.sum();q=acf_fit(S,t);G=response(t,q,EDGES);pin=np.linalg.pinv(G);s2=np.trace(S)/len(t)
K=pin@(XY.sum(0)/N.sum()).ravel();print('kernel e3',np.round(K[:-1]*1e3,1))
for lo,hi in((3,20),(20,35),(35,50),(50,75),(75,141)):
    v,e=zboot(XY,N,lambda C:anti(C,t,lo,hi)/s2);print(' model free antisym lag',lo,hi,'%.4f +- %.4f z %.1f'%(v,e,v/e))
P=proj(len(t))
def two(C,Sx=S):
    T=json.load(open(os.path.join(RAW,'templates.json')))['SN1993J'];g=np.arange(.5,105);m=np.array(T['mag']);w=10**(-.4*(np.interp(g,T['t'],m)-m.min()));w/=w.sum()
    d=t[None]-t[:,None];tr=(P@(q[0]*np.exp(-(np.abs(d[...,None]-g)/q[1])**q[2])*w).sum(2)@P).ravel()
    return np.linalg.lstsq(np.array([Sx.ravel(),tr,P.ravel()]).T,C.ravel(),rcond=None)[0][:2]
print('two part',two(XY.sum(0)/N.sum()))
# injection: noise = real short wave series from shifted sky, signal = a*X with sharper/softer PSF
sh=(97,-71);Yn=np.roll(Y,sh,(1,2));ok=act&np.roll(sky,sh,(0,1))
a=.0285 if f=='luna' else .14
for nm,sig in(('zero lag',a*X),('zero lag blurred 0.8 px',a*np.stack([gf(np.nan_to_num(x),.8) for x in X])),('noise only',0*X)):
    y=np.nan_to_num(sig+Yn);xy,_,_,n=block_cov(X,y,ok);k=pin@(xy.sum(0)/n.sum()).ravel();v,e=zboot(xy,n,lambda C:anti(C,t)/s2)
    print('INJ',nm,np.round(k[:-1]*1e3,1),'antisym<35 %.4f+-%.4f'%(v,e),'two',np.round(two(xy.sum(0)/n.sum())*1e3,1))
# known lag by linear interpolation of the series, epochs with t>=lag
for L in(10.,20.,40.):
    k0=[i for i in range(len(t)) if t[i]>=L];Z=[]
    for i in k0:
        j=np.searchsorted(t,t[i]-L);j=max(j,1);w=(t[i]-L-t[j-1])/(t[j]-t[j-1]);Z.append((1-w)*X[j-1]+w*X[j])
    x=X[k0]-X[k0].mean(0);y=a*np.stack(Z)+Yn[k0];y=np.nan_to_num(y-y.mean(0));tt=t[k0]
    xy,xx,_,n=block_cov(x,y,ok);qq=acf_fit(xx.sum(0)/n.sum(),tt);k=np.linalg.pinv(response(tt,qq,EDGES))@(xy.sum(0)/n.sum()).ravel()
    print('INJ lag %g'%L,np.round(k[:-1]*1e3,1),'centroid all bins %.1f'%((k[3:11]*MID[3:11]).sum()/k[3:11].sum()))
# static leakage of the pair statistic: undemeaned high passed
A0,B0=recentre(CA),recentre(CB)
s1=np.nan_to_num(np.sort(A0,0)[1],nan=9);foot=np.isfinite(A0).all(0)&np.isfinite(B0).all(0)
Xr=np.stack([highpass(np.where(sky,c,np.nan),24) for c in A0]);Yr=np.stack([highpass(np.where(sky,c,np.nan),24) for c in B0])
lim=6*1.4826*np.median(np.abs(Yr[:,sky]));Yr=np.clip(Yr,-lim,lim);yb=Yr.mean(0);xb=Xr.mean(0)
num=den=st=dem=stx=0
per={}
for i in range(len(t)):
    for j in range(i+1,len(t)):
        if t[j]-t[i]>=35:continue
        d=np.where(sky,Xr[i]-Xr[j],0);v=gaussian_filter(d**2,3)/np.maximum(gaussian_filter(sky.astype('f4'),3),.05);m=sky&(v>=np.quantile(v[sky],.7))
        x0,x1,y0,y1,s,sx=Xr[i][m],Xr[j][m],Yr[i][m],Yr[j][m],yb[m],xb[m]
        nu=(x0*y1-x1*y0).sum();de=((x0-x1)**2/2).sum();num+=nu;den+=de;st+=((x0-x1)*s).sum();stx+=(sx*(y1-y0)).sum();dem+=((x0-sx)*(y1-s)-(x1-sx)*(y0-s)).sum()
        p=per.setdefault(j,[0,0]);p[0]+=nu;p[1]+=de
print('PAIR centre raw %.4f = demeaned part %.4f + static short wave %.4f + static F444W %.4f'%(num/den,dem/den,st/den,stx/den))
print('PAIR per later epoch e3',{oa[j]:round(1e3*p[0]/p[1],1) for j,p in per.items()})
print('corr(static F444W, static short)',np.corrcoef(xb[act],yb[act])[0,1])
np.savez('cache_%s.npz'%f,X=np.nan_to_num(X).astype('f4'),Y=np.nan_to_num(Y).astype('f4'),act=act,sky=sky,t=t)
