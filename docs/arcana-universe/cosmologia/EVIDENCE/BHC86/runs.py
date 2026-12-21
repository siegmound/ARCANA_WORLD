from solve import *
from concurrent.futures import ProcessPoolExecutor
jobs=[(320,.35,8,20),(256,.55,8,20),(192,.35,8,15),(192,.35,7.6,14),(192,.35,8.4,16)]
if __name__=='__main__':
 subprocess.run(['g++','-O3','-march=native','-std=c++17','gh.cpp','-o','gh'],check=True)
 with ProcessPoolExecutor(4) as pool:list(pool.map(run,*zip(*jobs)))
