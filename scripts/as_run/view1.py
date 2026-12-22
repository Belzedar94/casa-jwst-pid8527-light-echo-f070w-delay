import sys,glob;sys.path.insert(0,'.')
import numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from astropy.io import fits;from astropy.wcs import WCS;import warnings;warnings.simplefilter('ignore')
D='D:/Claudestronomy_Cache/front64/'
def ld(n):return np.load(D+n+'.npy',mmap_mode='r'),fits.Header.fromstring(open(D+n+'.hdr').read(),sep='\n')
if __name__=='__main__':
    L=sorted(glob.glob(D+'*t002*f444w.npy'));H=[]
    for p in L:
        n=p.replace('\\','/').split('/')[-1][:-4];a,h=ld(n);w=WCS(h)
        c=w.pixel_to_world_values(a.shape[1]/2,a.shape[0]/2);pa=np.degrees(np.arctan2(h['PC1_2'],h['PC2_2']));H.append((h['P_DATE'],n));print(n[:12],h['P_DATE'][:10],a.shape,np.round(c,4),'PA%.1f'%pa,'scale',round(h['CDELT1']*3600,4),'med %.3f'%np.nanmedian(np.where(a!=0,a,np.nan)),h['P_VER'],h['P_CTX'])
    H.sort();fig,ax=plt.subplots(2,1,figsize=(17,17))
    for x,(d,n) in zip(ax,(H[0],H[-1])):
        a,h=ld(n);b=np.where(a==0,np.nan,a)[::3,::3];lo,hi=np.nanpercentile(b,[3,98]);x.imshow(b,origin='lower',cmap='gray',vmin=lo,vmax=hi);x.set_title(n+' '+d)
    plt.savefig('v1.png',dpi=60,bbox_inches='tight')
