import os
for var in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[var]='1'
from spectrum import *
import csv
with open('sensitivity.csv','w') as f:
 w=csv.writer(f);w.writerow(['g','status','L','h','lowest','residual','normalError','delta'])
 for g in [2,3,4,5,6,7,8,9,10,12]:
  s=solve(g,-2,1,1e-7)
  if not s.success or s.y[0,0]<.5:
   w.writerow([g,'not_converged']+['']*6);continue
  first=spec(s,g,-2,65)[0]
  b,res,rr,*_=spec(s,g,-2,129)
  w.writerow([g,'resolved',4*np.exp(s.p[0]),s.p[1],b[0],max(res),max(rr),max(abs(first-b))])
