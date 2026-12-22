import json,numpy as np
EXP=dict(SN1993J=(49073.5,'IIb'),SN2008ax=(54528.3,'IIb'),SN2011dh=(55712.9,'IIb'),SN2013df=(56447.3,'IIb'),SN2016gkg=(57651.2,'IIb'),SN1999em=(51475.6,'II-P'),SN2005cs=(53548.5,'II-P'),SN1987A=(46849.3,'II-pec'),SN1994I=(49439.0,'Ic'),SN2011fe=(55796.7,'Ia'),SN2013ej=(56496.9,'II-P/L'))
if __name__=='__main__':
    out={}
    for s,(t0,ty) in EXP.items():
        try:P=list(json.load(open(s+'.json',encoding='utf8')).values())[0]['photometry']
        except Exception as e:print(s,'no',repr(e)[:60]);continue
        best=None
        for b in ('R','r','Rc',"r'",'I'):
            q=[]
            for p in P:
                if p.get('band')==b and 'magnitude' in p and not p.get('upperlimit'):
                    tt=p['time'];tt=tt[0] if isinstance(tt,list) else tt;q.append((float(tt)-t0,float(p['magnitude'])))
            q=np.array(sorted(q)) if q else np.zeros((0,2));q=q[(q[:,0]>-1)&(q[:,0]<130)] if len(q) else q
            if len(q)>12 and (best is None):best=(b,q)
        if best is None:print(s,'none',{p.get('band') for p in P});continue
        b,q=best;d=np.unique(np.round(q[:,0]*2)/2);m=np.array([np.median(q[np.round(q[:,0]*2)/2==x,1]) for x in d])
        g=np.arange(.25,120,.5);f=10**(-.4*(np.interp(g,d,m)-m.min()));f[g<d[0]-1]=0
        K=[f[(g>=a)&(g<a+15)].mean() for a in range(0,105,15)];print(s,ty,b,len(q),'first %.1f last %.0f'%(d[0],d[-1]),np.round(np.array(K)/max(K),2));out[s]=dict(type=ty,band=b,t=list(map(float,d)),mag=list(map(float,m)),t0=t0)
    json.dump(out,open('templates.json','w'))
