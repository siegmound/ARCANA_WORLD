"""Independent audits on already-built operators/stores; no additional FE assembly."""
from common import *
bounded()
import numpy as np,csv,sqlite3
from g48_geometry import *
from history_store import Store
br=ROOTS['B'];reports=[]
for first,second in [(1,2),(3,4),(5,6)]:
 d=np.load(br/'attempt01'/('operator_%02d.npz'%first));e=np.load(br/'attempt01'/('operator_%02d.npz'%second));errors={k:float(np.linalg.norm(d[k]-e[k])/max(np.linalg.norm(e[k]),1)) for k in ['A','B','D','M','Mp','Ml','F']};reports.append({'pair':[first,second],'relative_errors':errors,'pass':max(errors.values())<=1e-10})
traces=[]
for n in [6,13,20]:
 cells=mesh(n);C,maps,points,rel=constraints(cells,2);coeff=np.sin(np.arange(C.shape[1])+.31);errors=[];gaps=[];orient=[]
 z2=np.array([[.137,-.321],[-.531,.273]])
 for i,c in enumerate(cells):
  for axis in range(3):
   for side in [-1,1]:
    if axis==2 and abs(c.bounds[2,0 if side<0 else 1]-(0 if side<0 else 1))<1e-12:continue
    z=np.empty((len(z2),3));z[:,axis]=side;z[:,[k for k in range(3) if k!=axis]]=z2;X,J=c.map(z);N,_=basis(z,2);a=N@C[maps[i]]@coeff
    for q,x in enumerate(X):
     for j,other in enumerate(cells):
      if i==j:continue
      u=other.inverse(x)
      if u is None or np.min(abs(abs(u)-1))>1e-9:continue
      nn,JJ=other.map(u[None,:]);Q,_=basis(u[None,:],2);errors.append(abs(a[q]-(Q@C[maps[j]]@coeff).item()));gaps.append(np.linalg.norm(x-nn[0]));break
 traces.append({'cells':n,'interfaces_sampled':len(errors),'C_trace_continuity_max_absolute':float(max(errors,default=0)),'mapping_gap_absolute':float(max(gaps,default=0)),'pass':max(errors+gaps,default=0)<=1e-10})
write(br/'INDEPENDENT_QUADRATURE_TRACE_AUDIT.json',{'quadrature_comparisons':reports,'traces':traces,'all_pass':all(x['pass'] for x in reports+traces),'native_or_MPI_qualification':False})
cr=ROOTS['C'];checkpoint=EV/'R6_G15R_CORRECTED_REGIONAL_20261128_NEW01/REGIONAL_RESTART_NEW03_band/checkpoint_endpoint';rows=[]
for folder in sorted((cr/'benchmark01').iterdir()):
 if not (folder/'catalog.sqlite').exists():continue
 store=Store(folder);errors=[]
 for source in checkpoint.glob('*.npz'):
  with np.load(source,allow_pickle=False) as data:
   for key in data.files:
    raw,meta=store.get('array/'+source.name+'/'+key);actual=data[key];errors.append({'file':source.name,'field':key,'shape_exact':meta['shape']==list(actual.shape),'dtype_exact':meta['dtype']==actual.dtype.str,'bytes_exact':raw==np.array(actual,copy=True,order='C').tobytes()})
 rows.append({'layout':folder.name,'arrays':errors,'all_pass':all(x['shape_exact'] and x['dtype_exact'] and x['bytes_exact'] for x in errors)});store.db.close()
write(cr/'INDEPENDENT_ARRAY_AUDIT.json',{'layouts':rows,'all_pass':all(x['all_pass'] for x in rows),'raw_native_engine_restart_executed':False,'source_checkpoint_adapter_not_ASPECT':True,'process_cold_query_latency':'not measured inside sixlayout querybudget; OS cache was not flushed'})
print('INDEPENDENT_AUDITS',all(x['pass'] for x in reports+traces),all(x['all_pass'] for x in rows))
