"""Build the offline inputs of bundle_p2 from the cached SCI arrays (network free)."""
import sys;sys.path.insert(0,'.')
from stack import *;from sw import repro_sw
import hashlib,json
OUT='../bundle_p2/raw_inputs/';HALF=68;SC=.125;STEP=.0005
F={'luna':('*t002*f444w',350.8625,56.8308,'f070w'),'greebo':('*t003*f444w',350.25,58.2011,'f200w'),'maki':('*t001*f444w',347.675,59.9219,'f200w')}
def q(a):
    r=np.round(a/STEP);bad=~np.isfinite(r);r=np.clip(np.where(bad,0,r),-32000,32000).astype('i2');r[bad]=-32768;return r
prov=[]
def one(f,n,sw,w,N):
    a=(repro_sw if sw else repro)(n,w,N);raw=np.load(D+n+'.npy',mmap_mode='r');h=fits.Header.fromstring(open(D+n+'.hdr').read(),sep='\n')
    prov.append(dict(field=f,product=n+'_i2d.fits',s3_key='jwst/public/jw08527/L3/t/'+n[8:12]+'/'+n+'_i2d.fits',sci_shape=list(raw.shape),sci_sha256_float32le=hashlib.sha256(np.ascontiguousarray(raw).tobytes()).hexdigest(),date_beg=h['P_DATE'],mjd_start=h['P_MJD'],crds_context=h['P_CTX'],cal_version=h['P_VER'],bunit=h.get('BUNIT')))
    med=float(np.nanmedian(a[0]));return a[0]-med,med,a[2]
for f,(pat,ra,dec,sw) in F.items():
    L=[p.replace('\\','/').split('/')[-1][:-4] for p in glob.glob(D+pat+'.npy')]
    if f=='luna':L.append('jw08527-o027_t006_nircam_clear-f444w')
    w,N=grid(ra,dec,HALF,SC)
    with ThreadPoolExecutor(4) as ex:A=list(ex.map(lambda n:one(f,n,0,w,N),L));B=list(ex.map(lambda n:one(f,n.replace('f444w',sw),1,w,N),L))
    o=np.argsort([x[2] for x in A])
    for nm,S in (('f444w',A),(sw,B)):
        np.savez_compressed(OUT+f'{f}_{nm}.npz',cube=np.stack([q(S[i][0]) for i in o]),step=STEP,mjd=np.array([S[i][2] for i in o]),obs=np.array([L[i][8:12] for i in o]),sky_median=np.array([S[i][1] for i in o]),centre=np.array([ra,dec]),pixel_arcsec=SC)
        print(f,nm,len(o),N,os.path.getsize(OUT+f'{f}_{nm}.npz')//10**6,'MB',flush=True)
json.dump(sorted(prov,key=lambda p:p['product']),open(OUT+'provenance.json','w'),indent=1)
