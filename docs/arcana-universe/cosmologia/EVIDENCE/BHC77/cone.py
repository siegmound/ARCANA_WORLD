import os,subprocess
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
subprocess.run('g++ -O3 -std=c++17 cone.cpp -o cone'.split(),check=True)
for k in (160,320,640):
 for z in (1.14,1.18,1.22,1.26,1.28,1.30):
  for j,med in enumerate((0,.15)):
   subprocess.run(['./cone',str(k),str(k),'flow','1','.8',str(med),'.95',f'cone{int(z*100+.5)}m{j}_{k}_{k}.csv',str(z)],check=True)
os.remove('cone')
