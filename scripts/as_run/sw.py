import sys;sys.path.insert(0,'.')
from stack import *
def repro_sw(n,w,N,b=4):
    a,h=ld(n);a=np.asarray(a);ny,nx=(s//b*b for s in a.shape);x=a[:ny,:nx]
    x=np.where((x==0)|~np.isfinite(x),np.nan,x).reshape(ny//b,b,nx//b,b).transpose(0,2,1,3).reshape(ny//b,nx//b,b*b)
    g=np.isfinite(x).sum(2);m=np.nansum(x,2)/np.maximum(g,1);bad=g<b*b*.7
    wi=WCS(h);yy,xx=np.mgrid[0:N,0:N];px,py=wi.world_to_pixel_values(*w.pixel_to_world_values(xx.ravel(),yy.ravel()));px=(px-(b-1)/2)/b;py=(py-(b-1)/2)/b
    im=map_coordinates(np.where(bad,0,m),[py,px],order=1,cval=np.nan).reshape(N,N);q=map_coordinates(bad.astype('f4'),[py,px],order=1,cval=1).reshape(N,N);im[q>.05]=np.nan
    return im.astype('f4'),h['P_DATE'],h['P_MJD']
def cubesw(names,ra,dec,half,sc,out):
    w,N=grid(ra,dec,half,sc)
    with ThreadPoolExecutor(4) as ex:R=list(ex.map(lambda n:repro_sw(n,w,N),names))
    np.savez(out,C=np.stack([r[0] for r in R]),mjd=[r[2] for r in R],names=names);return R
if __name__=='__main__':
    lw,ra,dec,flt,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4],sys.argv[5]
    z=np.load(D+lw);names=[n.replace('f444w',flt) for n in z['names'] if os.path.exists(D+n.replace('f444w',flt)+'.npy')]
    t=time.time();cubesw(names,ra,dec,95,.125,D+out);print(len(names),time.time()-t)
