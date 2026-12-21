from pathlib import Path
import sys,os,subprocess
root=Path(__file__).resolve().parent
src=root.parent/('BHC88' if (root.parent/'BHC88').exists() else 'v88')
sys.path.insert(0,str(src))
from solve import *
os.chdir(root)
jobs=[(128,0,.60),(192,0,.60),(256,0,.60),(192,1,.60),(320,0,.60)]
def run(job):
 n,ext,e=job;extra=n*ext//8;m=n//2+extra
 path=root/f'g{n}_{ext}';path.mkdir(exist_ok=True)
 h=period/n;ns=int(np.ceil(.05/(.22*h*(1-e))))
 initial(n,e,8,extra).tofile(path/'input.bin')
 p=subprocess.run([str(root/'gh'),str(n),str(h),str(ns),'32',str(e),str(m)],cwd=path)
 print(path.name,p.returncode,(path/'states.bin').stat().st_size//(176*n*m),flush=True)
 if p.returncode not in (0,3):raise RuntimeError
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 subprocess.run(['g++','-std=c++17','-O3','-march=native',str(src/'gh.cpp'),'-o','gh'],check=True)
 with ProcessPoolExecutor(5) as pool:list(pool.map(run,jobs))
