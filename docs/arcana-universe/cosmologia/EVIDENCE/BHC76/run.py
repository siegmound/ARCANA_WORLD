import os,subprocess,concurrent.futures as cf
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
subprocess.run('g++ -O3 -std=c++17 pg.cpp -o pg'.split(),check=True)
cases={f'p{a}':(a/100,.5,0,2,0) for a in [5,15,20,25,30,40,50,70]}
cases.update(dict(wide=(.3,.75,0,2,0),thin=(.3,.35,0,2,0),s0=(1,.8,1.3,1,0),sm=(1,.8,1.3,1,-.03),sp=(1,.8,1.3,1,.03),sw=(1,1.0,1.4,1,0),st=(1,.6,1.2,1,0)))
cases.update({f"b{a}":(a/100,.75,0,2,0) for a in [50,60,70]})
def go(pair):
 n,k=pair
 subprocess.run(['./pg',str(k),*map(str,cases[n]),f'{n}_{k}.csv'],check=True)
with cf.ThreadPoolExecutor(5) as pool:list(pool.map(go,[(n,k) for k in (60,120,240,480) for n in cases if k!=480 or n in ("wide","s0","p40")]))
os.remove('pg')
