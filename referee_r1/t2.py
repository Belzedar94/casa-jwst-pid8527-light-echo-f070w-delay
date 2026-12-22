# registration: star offset between filters, and response to a deliberate offset of the short wave series
from common import *
from scipy.ndimage import shift as sft,maximum_filter
f=sys.argv[1];CA,ta,oa=load(f,'f444w');CB,_,_=load(f,F[f]);t=ta-ta[0];A,Bq=recentre(CA),recentre(CB)
n=len(t);off=[]
for e in range(n):
    b=np.nan_to_num(Bq[e]);a=np.nan_to_num(A[e]);pk=(b==maximum_filter(b,15))&(b>.5)&(b<20);D=[]
    for y,x in zip(*np.nonzero(pk)):
        if min(y,x)<8 or max(y,x)>1079:continue
        r=[];g=np.arange(-3,4)
        for im in(b,a):
            c=im[y-3:y+4,x-3:x+4];c=np.clip(c-np.median(im[y-7:y+8,x-7:x+8]),0,None);s=c.sum();r+= [(c.sum(1)*g).sum()/s,(c.sum(0)*g).sum()/s] if s>0 else [9,9]
        D.append((r[0]-r[2],r[1]-r[3]))
    D=np.array(D);off.append(np.median(D,0))
off=np.array(off)*125;print(f,'stars',len(D),'short minus F444W mas (y,x) per epoch median',np.round(np.median(off,0),1),'scatter',np.round(off.std(0),1))
z=np.load('cache_%s.npz'%f);X,Y,act=z['X'],z['Y'],z['act'];XY,XX,_,N=block_cov(X,Y,act);S=XX.sum(0)/N.sum();q=acf_fit(S,t);pin=np.linalg.pinv(response(t,q,EDGES));s2=np.trace(S)/n
Yi=[y for y in Y]
def st(dy,dx):
    y=np.stack([sft(v,(dy,dx),order=1) for v in Y]);C=X[:,act]@y[:,act].T/act.sum();k=pin@C.ravel()*1e3
    return anti(C,t)/s2*1e3,k[:4].sum(),k[4],k[5:9].sum(),(k[4:9]*MID[4:9]).sum()/k[4:9].sum()
print('shift px (dy,dx): antisym<35d e3, sum -75..-15, bin -15..0, sum 0..60, centroid(-15..60)')
for s in((0,0),(.25,0),(-.25,0),(0,.25),(0,-.25),(1,0),(-1,0),(0,1),(0,-1),(3,0),(-3,0),(0,3),(0,-3)):print(' ',s,np.round(st(*s),1),flush=True)
