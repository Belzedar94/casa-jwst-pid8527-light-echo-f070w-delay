import sys,json,os,time;sys.path.insert(0,'.')
from s3cut import *
D='D:/Claudestronomy_Cache/front64/'
K=[k for k,s in json.load(open('s3all.json')) if k.endswith('i2d.fits')]
def grab(k):
    n=k.split('/')[-1][:-9]
    if os.path.exists(D+n+'.npy'):return n,'have'
    t=time.time()
    try:a,h,p=full(B+k,n=6)
    except Exception as e:return n,repr(e)[:150]
    np.save(D+n+'.npy',a);h2=h.copy();h2['P_EXPT']=p.get('EFFEXPTM',0);h2['P_DATE']=p.get('DATE-BEG','');h2['P_MJD']=(p.get('EXPSTART',0) or h.get('MJD-AVG',0));h2['P_CTX']=p.get('CRDS_CTX','');h2['P_VER']=p.get('CAL_VER','')
    open(D+n+'.hdr','w').write(h2.tostring(sep='\n'));return n,a.shape,round(time.time()-t)
if __name__=='__main__':
    pat=sys.argv[1];L=[k for k in K if re.search(pat,k)]
    print(len(L))
    with ThreadPoolExecutor(int(sys.argv[2])) as ex:
        for x in ex.map(grab,L):print(x,flush=True)
