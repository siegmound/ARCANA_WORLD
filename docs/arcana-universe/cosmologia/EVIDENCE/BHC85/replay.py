from refine import *
subprocess.run(['g++','-std=c++17','-O3','-march=native','gh.cpp','-o','gh'],check=True)
for n in (128,192,256,320):repeat(8,n,.35,26)
repeat(8,192,0,26)
repeat(8,192,.35,20,2)
for c in (0,7.6,8.4):repeat(c,192,.35,19)
for script in ('refine.py','zoom.py','audit.py','plot.py'):
 subprocess.run([sys.executable,script],check=True)
