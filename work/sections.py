import numpy as np
from collections import defaultdict
import sys
v=np.load('work/headsrc.npy')*1000
fs=np.load('work/faces.npy',allow_pickle=True)
xx=float(sys.argv[1]) if len(sys.argv)>1 else 26
points={};links=defaultdict(set)
for f in fs:
    cut=[]
    for ii,j in enumerate(f):
        i=f[ii-1]
        if (v[j,0]<xx)==(v[i,0]<xx):continue
        t=(xx-v[i,0])/(v[j,0]-v[i,0])
        co=v[i]+(v[j]-v[i])*t
        key=tuple(sorted((i,j)));points[key]=co;cut.append(key)
    if len(cut)==2:
        a,b=cut;links[a].add(b);links[b].add(a)
start=min(points,key=lambda k:np.linalg.norm(points[k]-[xx,-105,247]))
last=None;cur=start
for k in range(1000):
    x,y,z=points[cur]
    if y<-74 and 230<z<250:print(cur,round(y,2),round(z,2))
    nxt=next(iter(links[cur]-{last}),None)
    if nxt is None or nxt==start:break
    last,cur=cur,nxt
