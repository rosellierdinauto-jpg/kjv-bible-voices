import json,numpy as np
R={int(k):v for k,v in json.load(open('/tmp/fc/m.json')).items()}
P=[('james',2,9,0),('marco',8,7,6),('samuel',4,3,1),('grace',11,5,10),('ruth',22,19,14),('sina',17,20,29),('joy',21,16,18),('naomi',15,24,13),('noah',25,27,28),('luke',23,26,12)]
def runs(b):
    o=[];s=None
    for i,x in enumerate(list(b)+[None]):
        if s is None or x!=b[s]:
            if s is not None:o.append((s,i,b[s]))
            s=i
    return o
for n,t,l,p in P:
    for w,i in (('look',l),('pray',p)):
        f=R[i]; g=[x for x in f if x and .36<x['yaw']<.64][:3]; h=np.median([x['h'] for x in g]); nose=np.median([x['nose'] for x in g])
        fr=[bool(x and .38<x['yaw']<.62 and abs(x['nose']-nose)<.12*h and abs(x['h']-h)<.12*h) for x in f]
        print(n,w,len(f),[(a,b) for a,b,v in runs(fr) if v],'smile end wide %.2f start %.2f'%(f[-1]['wide'] if f[-1] else 0,f[0]['wide'] if f[0] else 0),'openend',['%.3f'%x['open'] if x else None for x in f[-3:]])
