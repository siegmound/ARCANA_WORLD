import os,subprocess,concurrent.futures as cf
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
subprocess.run('g++ -O3 -std=c++17 dn.cpp -o dn'.split(),check=True)
cases={'ds':('ds',0,.8,0,0),'flat':('pulse',0,.8,0,0)}
for name,kind,A,w in [('wide','pulse',.3,.75),('b50','pulse',.5,.75),('s','seed',1,.8),('e','expand',1,.8)]:
 for j,med in enumerate([0,.05,.15,.3]):
  cases[name+str(j)]=(kind,A,w,med,0)
for k in [-1,1]:
 for j,med in enumerate([0,.15]):cases['wall'+str(k)+'m'+str(j)]=('seed',1,.8,med,k*.25)
for tag,A in [("wide",.3),("b50",.5)]:
 for j,med in enumerate([.05,.15,.2]):cases["equal"+tag+str(j)]=("pulse",(A*A-2*med**2)**.5,.75,med,0)
for j,kick in enumerate([.75,1.5,2.25,3.]):
 for l,med in enumerate([0,.15]):cases["push"+str(j)+str(l)]=("seed",1,.8,med,kick)
for j,kick in enumerate([.35,.7,.95]):
 for l,med in enumerate([0,.15]):cases["flow"+str(j)+str(l)]=("flow",1,.8,med,kick)
def go(pair):
 n,(k,cap)=pair
 subprocess.run(['./dn',str(k),str(cap),*map(str,cases[n]),f'{n}_{k}_{cap}.csv'],check=True)
with cf.ThreadPoolExecutor(5) as pool:list(pool.map(go,[(n,k) for k in [(80,80),(160,160),(80,320),(320,320)] for n in cases]))
with cf.ThreadPoolExecutor(4) as pool:list(pool.map(go,[(n,(640,640)) for n in ["wide0","wide1","s0","push00","equalwide0","flow20"]]))
os.remove('dn')
