from match import *
subprocess.run(['g++','-std=c++17','-O3','check.cpp','-o','extend'],check=True)
with open('extended.csv','w') as stream:
 w=csv.writer(stream);w.writerow(['k','branch','Z','tLastAccepted','tLastVisible','firstBelow'])
 for r in csv.DictReader(open('matched.csv')):
  if r['ref']!=r['gamma'] or r['ref']!='1':continue
  for Z in (1.4,1.5):
   path='ext_%s_%s_%s.csv'%(r['k'],r['branch'],Z)
   subprocess.run(['./extend',r['k'],r['k'],'flow','1',r['w'],'0',r['kick'],path,str(Z)],env=dict(os.environ,GAM='1'),capture_output=True,check=True)
   d=np.genfromtxt(path,delimiter=',',names=True)
   d=d[:np.logical_and.accumulate((d['massResidual']<.01)&(d['axisError']<.01)&(d['nullResidual']<.01)&(d['energy']<100)&(d['maxS']<2.5)).sum()]
   t=d['tau'][(d['outer']>.90)&(d['core']<1/np.sqrt(1.25))]
   w.writerow([r['k'],r['branch'],Z,d['tau'][-1],d['tau'][d['outer']>.90][-1],t[0] if t.size else ''])
Path('extend').unlink()
