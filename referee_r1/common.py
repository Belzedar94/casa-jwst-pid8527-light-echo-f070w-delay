import os,sys
for v in('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[v]='1'
sys.dont_write_bytecode=True
import numpy as np,json
B=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','bundle_p2'))
sys.path.insert(0,os.path.join(B,'scripts'))
from core import *
F={'luna':'f070w','greebo':'f200w','maki':'f200w'}
RES=json.load(open(os.path.join(B,'results.json')))
def anti(C,t,lo=3,hi=35):
    d=t[None]-t[:,None];m=(d>=lo)&(d<hi);return (C-C.T)[m].mean()
def zboot(XY,N,f,nb=300,seed=0):
    r=np.random.default_rng(seed);v=f(XY.sum(0)/N.sum());b=[f(XY[k].sum(0)/N[k].sum()) for k in(r.integers(0,len(N),len(N)) for _ in range(nb))];return v,np.std(b,0)
