from solve import *
from concurrent.futures import ProcessPoolExecutor
def run(n,ext,c=8):
 e=.2;extra=ext*n//8;h=period/n;m=n//2+extra;ns=int(np.ceil(.05/(.22*h*(1-e))))
 path=base/f'n{n}_{ext}_{c:g}';path.mkdir(exist_ok=True)
 initial(n,e,c,extra).tofile(path/'input.bin')
 p=subprocess.run([str(base/'gh'),str(n),str(h),str(ns),'48',str(e),str(m)],cwd=path)
 print(path,p.returncode,(path/'states.bin').stat().st_size//(m*n*176),flush=True)
if __name__=='__main__':
 subprocess.run(['g++','-std=c++17','-O3','-march=native','gh.cpp','-o','gh'],check=True)
 with ProcessPoolExecutor(5) as pool:list(pool.map(run,[256,256,192,192,320],[0,1,1,0,0]))
