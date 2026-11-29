from common import *
bounded()
import numpy as np,traceback,time
from g48_geometry import *
from g48_operator import assemble,analyze
root=ROOTS['B'];out=root/'attempt01';out.mkdir(exist_ok=False);budget=Budget('B',{'operators':12});reports=[]
# Mapping/restriction and hanging constraints on all proposed meshes are S0 tests, no operators.
geom=[]
for n in [6,13,20]:
 cells=mesh(n);C,maps,pts,rel=constraints(cells,2);errors=[]
 for c in cells:
  for child in c.children():
   z=np.array([[.13,-.21,.37],[-.5,.5,0]]);X,_=child.map(z);lo=child.bounds[:,0];hi=child.bounds[:,1];r=(hi+lo)/2+z*(hi-lo)/2;u=2*(r-c.bounds[:,0])/(c.bounds[:,1]-c.bounds[:,0])-1;Y,_=c.map(u);errors.append(np.max(abs(X-Y)))
 geom.append({'cells':n,'restriction_absolute':max(errors),'C_constant_relative':float(np.max(abs(C.sum(axis=1)-1))),'hanging_nodes':len(rel),'independent_scalar_dofs':C.shape[1],'geometry_only_not_operator':True})
write(root/'S0_GEOMETRY.json',geom)
stop=False
for n in [6,13,20]:
 for q in [16,24]:
  if stop:break
  budget.reserve('operators',detail={'cells':n,'q':q});idx=budget.used['operators'];t=time.time();row={'operator':idx,'cells':n,'quadrature':q,'status':'FAILED'}
  try:
   data=assemble(mesh(n),q);metrics,state=analyze(data);row.update(metrics);row['status']='FINITE_OPERATOR_PASS' if metrics.get('finite_operator_qualified') else 'MATHEMATICAL_PREREQUISITE_FAILED';stop=row['status']!='FINITE_OPERATOR_PASS'
   np.savez_compressed(out/('operator_%02d.npz'%idx),**{k:data[k] for k in ['A','M','B','D','Mp','Ml','K','C','Cp','H','T','wf','XX','nn','F']},state=np.array([]) if state is None else state)
  except Exception as e:row['error']=repr(e);row['traceback']=traceback.format_exc();stop=True
  row['wall_s']=time.time()-t;reports.append(row);write(out/('operator_%02d.json'%idx),row);print(row,flush=True)
 if stop:break
write(root/'RESULT.json',{'operators':reports,'stopped_at_prerequisite':stop,'native_ASPECT_calls':0,'MPI_rank_expansion':False,'operators_reserved':budget.used['operators']})
