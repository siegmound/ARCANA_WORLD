import numpy as np
from pathlib import Path
base=Path(__file__).parent
def read(n):return np.genfromtxt(base/n,delimiter=',',names=True)
def analyze(a):
 q={(r['start'],r['index']):r for r in a if r['start']==r['j']}
 pairs=np.array([[q[r['start'],r['index']][k] for k in ('alphaReq','phi','v')]+[r[k] for k in ('alphaReq','phi','v')] for r in a if r['j']==r['start']+1])
 return pairs
D=[read('force_'+n+'.csv') for n in ('n320_0_8_4','n320_0_8_2','n256_0_8_2')]
p,q,r=map(analyze,D)
delta=p[:,3]-p[:,0];error=np.maximum(abs(q[:,3]-p[:,3])+abs(q[:,0]-p[:,0]),abs(r[:,3]-p[:,3])+abs(r[:,0]-p[:,0]))
print(len(p),max(abs(p[:,1]-p[:,4])),sum(abs(delta)>10*error),np.percentile(abs(delta/p[:,0]),[0,10,50,90,100]))
for cutoff in [1,.99,.95,.9]:
 s=np.max(abs(p[:,[2,5]]),axis=1)<cutoff
 print(cutoff,sum(s),sum((abs(delta)>10*error)&s),np.median(abs(delta[s]/p[s,0])))
a=read('n320_0_8_tube.csv')
v=a['energy'].reshape(-1,4)
print('tube',np.percentile(v[:,-1]/v[:,-2],[0,50,100]),a['deficit'].min(),a['anisotropy'].min())
print(a[(a['t']>.78)&(a['t']<.82)&(a['r']==1.)])
