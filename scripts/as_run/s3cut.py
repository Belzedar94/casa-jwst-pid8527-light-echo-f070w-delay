import requests,io,re,numpy as np
from astropy.io import fits
from concurrent.futures import ThreadPoolExecutor
B='https://stpubdata.s3.us-east-1.amazonaws.com/'
S=requests.Session()
def rng(u,a,b):
    for k in range(4):
        try:
            r=S.get(u,headers={'Range':f'bytes={a}-{b}'},timeout=(10,60))
            if r.status_code==206 and len(r.content)==b-a+1:return r.content
        except Exception:pass
    raise IOError((u,a,b))
def headers(u,want=('SCI',)):
    """walk HDUs by range reads"""
    off=0;out=[]
    while True:
        buf=b''
        while True:
            buf+=rng(u,off+len(buf),off+len(buf)+28799)
            t=buf.decode('latin1');m=None
            for i in range(0,len(t),80):
                if t[i:i+80].rstrip()=='END':m=i;break
            if m is not None:break
        h=fits.Header.fromstring(t[:m+80]);hl=(m//2880+1)*2880
        sz=abs(h['BITPIX'])//8
        n=1
        for k in range(h['NAXIS']):n*=h[f'NAXIS{k+1}']
        if h['NAXIS']==0:n=0
        ds=(n+h.get('PCOUNT',0))*sz if h['NAXIS'] else 0
        out.append((h,off+hl));off+=hl+(ds+2879)//2880*2880
        if h.get('EXTNAME') in want:return out
def full(u,ext='SCI',chunk=8<<20,n=8,hd=None):
    H=hd or headers(u,(ext,));h,o=H[-1]
    nb=h['NAXIS1']*h['NAXIS2']*4
    rs=[(o+a,min(o+a+chunk,o+nb)-1) for a in range(0,nb,chunk)]
    with ThreadPoolExecutor(n) as ex:d=b''.join(ex.map(lambda x:rng(u,*x),rs))
    return np.frombuffer(d,'>f4').reshape(h['NAXIS2'],h['NAXIS1']).astype('f4'),h,H[0][0]
