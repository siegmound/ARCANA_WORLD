import csv, numpy as np
from collections import Counter
import sys
def load(fn):
 rows=list(csv.DictReader(open(fn)))
 print(Counter(r['status'] for r in rows))
 return [{k:float(v) for k,v in r.items() if k!='status'} for r in rows if r['status']=='reached']
if __name__=='__main__':
 rows=load(sys.argv[1])
 for key in 'maxH maxTheta maxV minQ windingErr Ham Mom balI balJ'.split():
  print(key,min(r[key] for r in rows),max(r[key] for r in rows))
 for k,rh in [(12,1),(.01,1),(.01,10)]:
  rr=[r for r in rows if r['target']==.01 and r['n']==129 and r['k']==k and r['rh']==rh]
  for key in 'circle rmax area amplification Kmax'.split():
   if rr:print(k,rh,key,min(r[key] for r in rr),max(r[key] for r in rr))
