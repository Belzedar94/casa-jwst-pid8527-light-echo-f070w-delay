import sys,glob,os,time;sys.path.insert(0,'.')
from view1 import *
from scipy.ndimage import map_coordinates
from concurrent.futures import ThreadPoolExecutor
def grid(ra,dec,half,sc):
    n=int(2*half/sc);w=WCS(naxis=2);w.wcs.ctype=['RA---TAN','DEC--TAN'];w.wcs.crval=[ra,dec];w.wcs.crpix=[(n+1)/2,(n+1)/2];w.wcs.cdelt=[-sc/3600,sc/3600];return w,n
def repro(n,w,N,order=1):
    a,h=ld(n);wi=WCS(h);y,x=np.mgrid[0:N,0:N];s=w.pixel_to_world_values(x.ravel(),y.ravel());px,py=wi.world_to_pixel_values(*s)
    b=np.where(np.asarray(a)==0,np.nan,a);bad=~np.isfinite(b);b=np.where(bad,0,b)
    im=map_coordinates(b,[py,px],order=order,cval=np.nan).reshape(N,N);m=map_coordinates(bad.astype('f4'),[py,px],order=1,cval=1).reshape(N,N)
    im[m>.05]=np.nan;return im.astype('f4'),h['P_DATE'],h['P_MJD']
def cube(pat,ra,dec,half,sc,out):
    L=[p.replace('\\','/').split('/')[-1][:-4] for p in glob.glob(D+pat+'.npy')];w,N=grid(ra,dec,half,sc)
    with ThreadPoolExecutor(4) as ex:R=list(ex.map(lambda n:repro(n,w,N),L))
    o=np.argsort([r[2] for r in R]);C=np.stack([R[i][0] for i in o]);np.savez(out,C=C,mjd=[R[i][2] for i in o],names=[L[i] for i in o],dates=[R[i][1] for i in o]);return C,[R[i][2] for i in o],[L[i] for i in o]
if __name__=='__main__':
    C,t,n=cube('*t002*f444w',350.8625,56.8308,95,.125,D+'luna444c.npz')
    print(C.shape,np.round(np.array(t)-t[0],1),[x[8:12] for x in n],np.isfinite(C).mean((1,2)))
    fig,ax=plt.subplots(2,3,figsize=(21,14))
    M=np.nanmedian(C,0)
    for x,i in zip(ax[0],(0,len(t)//2,len(t)-1)):
        b=C[i]-np.nanmedian(C[i]);x.imshow(b,origin='lower',cmap='gray',vmin=-.1,vmax=.5);x.set_title(n[i]+' %.0f d'%(t[i]-t[0]))
    for x,(i,j) in zip(ax[1],((1,0),(len(t)//2,len(t)//2-1),(len(t)-1,0))):
        b=C[i]-C[j];b-=np.nanmedian(b);x.imshow(b,origin='lower',cmap='RdBu_r',vmin=-.2,vmax=.2);x.set_title(f'{i}-{j}')
    for x in ax.flat:x.axis('off')
    plt.tight_layout();plt.savefig('v2.png',dpi=55)
