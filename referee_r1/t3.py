# light curve ranking under honest variations: covariance choice, prompt term, time zero shift, finite dust pulse; pair prediction power
from common import *
from numpy.linalg import inv
f='luna';z=np.load('cache_luna.npz');X,Y,act,t=z['X'],z['Y'],z['act'],z['t'];XY,XX,_,N=block_cov(X,Y,act);S=XX.sum(0)/N.sum();q=acf_fit(S,t);G=response(t,q,EDGES);pin=np.linalg.pinv(G);K=(pin@(XY.sum(0)/N.sum()).ravel())[:-1]
r=np.random.default_rng(1);Bt=np.array([(pin@(XY[k].sum(0)/N[k].sum()).ravel())[:-1] for k in(r.integers(0,len(N),len(N)) for _ in range(500))])
Nl=np.array(RES['fields']['luna']['null']['draws']);T=json.load(open(os.path.join(RAW,'templates.json')))
kz=(pin@S.ravel())[:-1];kz/=np.abs(kz[4:6].sum());print('kernel of a pure zero lag signal (unit)',np.round(kz,2))
print('boot sd e3',np.round(Bt.std(0)*1e3,2),'null sd',np.round(Nl.std(0)*1e3,2),'sum0-60 z boot %.1f null %.1f'%(K[5:9].sum()/Bt[:,5:9].sum(1).std(),K[5:9].sum()/Nl[:,5:9].sum(1).std()))
def flux(tp,g):
    m=np.array(tp['mag']);return np.where(g<0,0,10**(-.4*(np.interp(g,tp['t'],m)-m.min())))
def bins(tp,t0,w):  # t0: dust pulse centre after explosion; w: exponential pulse e fold
    g=np.arange(-75+.25,105,.5);u=np.arange(.25,60,.5) if w else np.array([0.]);e=np.exp(-u/w) if w else np.array([1.]);e/=e.sum()
    F_=sum(a*flux(tp,g+t0) if not w else 0 for a in e) if not w else flux(tp,g+t0)
    return F_.reshape(12,30).mean(1)
def fit(tp,cov,sl,t0=0,prompt=False,n=60):
    c=bins(tp,t0,0);last=min(12,5+int((tp['t'][-1]+4-t0)//15));ix=np.arange(sl,last);A=[c[ix]]+([kz[ix]] if prompt else []);A=np.array(A).T
    C=inv(cov[np.ix_(ix,ix)])*(n-len(ix)-2)/(n-1);p=inv(A.T@C@A)@A.T@C@K[ix];d=K[ix]-A@p;return d@C@d,len(ix)-A.shape[1]
cn,cb=np.cov(Nl.T),np.cov(Bt.T)
print('%-10s %14s %14s %14s %14s %22s'%('SN','as report','boot cov','12 bins','12+prompt boot','12+prompt boot best t0'))
for k,tp in T.items():
    a=fit(tp,cn,5);b=fit(tp,cb,5,n=500);c=fit(tp,cb,0,n=500);d=fit(tp,cb,0,prompt=True,n=500);e=min((fit(tp,cb,0,t0=s,prompt=True,n=500)+(s,) for s in range(0,16)),key=lambda v:v[0])
    print('%-10s'%k,tp['type'],'first pt',tp['t'][0],*['%8.1f/%d'%v[:2] for v in(a,b,c,d)],'%8.1f/%d t0=%d'%(e[0],e[1]-1,e[2]))
# zero lag rival done properly
for nm,A in(('zero lag kernel',np.array([kz]).T),):
    C=inv(cb)*(500-14)/499;p=inv(A.T@C@A)@A.T@C@K;d=K-A@p;print(nm,'chi2 boot',d@C@d,'dof 11')
z=np.load(os.path.join(RAW,'luna_pair_blocks.npz'));s=(z['dt']<35)
for reg in('centre','outer'):
    v=[]
    for i in np.unique(z['i'][s&(z['region']==reg)]):
        m=s&(z['region']==reg)&(z['i']==i);v.append((round(float(z['dt'][m][0]),1),round(1e3*z['num'][m].sum()/z['den'][m].sum(),1)))
    print(reg,'per epoch pair (dt, antisym e3)',v)
