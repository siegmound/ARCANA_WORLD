from pathlib import Path
import os,subprocess,csv,concurrent.futures as cf
os.chdir(Path(__file__).resolve().parent)
subprocess.run(['g++','-std=c++17','-O3','kk.cpp','-o','kk'],check=True)
jobs=[(k,g,F,A,Z,'wall') for k in (320,640) for g in (1,8) for F in (-1,-.5,0,.5,1) for A in (0,.1) for Z in (1.24,1.3)]
jobs+=[(k,1,F,0,1.3,name) for k in (320,640) for F,name in [(0,'flat'),(-1,'ds')]]
jobs+=[(k,g,F,.1,Z,'wall') for k in (640,960) for g in (1,8) for F in (-1,0,1) for Z in (1.20,1.22)]
jobs+=[(960,g,F,A,1.24,'wall') for g in (1,8) for F in (-1,0,1) for A in (0,.1)]
jobs+=[(k,g,F,.1,1.24,'shell') for k in (320,640,960) for g in (1,8) for F in (-2,-1,1,2)]
def run(args):
 fn='_'.join(map(str,args))+'.csv'
 subprocess.run(list(map(str,['./kk',*args,fn])),check=True)
 return [*args,fn]
with cf.ThreadPoolExecutor(4) as pool,open('index.csv','w') as stream:
 w=csv.writer(stream);w.writerow('k gamma F A Z case file'.split())
 for r in pool.map(run,jobs):w.writerow(r);stream.flush()
Path('kk').unlink()
