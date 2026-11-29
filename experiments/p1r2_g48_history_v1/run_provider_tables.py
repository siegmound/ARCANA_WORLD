from common import *
bounded()
import numpy as np,time,traceback
from scipy.interpolate import CubicSpline
from thermo_provider import Pool,FIELDS,ADD
root=ROOTS['A'];out=root/'tables_attempt01';out.mkdir(exist_ok=False);budget=Budget('A',CON['A']['budgets']);report=[]
for version in ['SLB_2011','SLB_2024']:
 pool=Pool(version,budget);write(out/(version+'_INVENTORY.json'),pool.inventory())
 for name,m in pool.endmembers.items():
  for T in ADD['table_T_K']:
   row={'version':version,'endmember':name,'T_K':T,'status':'FAILED'};attempts=[]
   try:
    for nodes in ADD['table_pressure_nodes']:
     budget.reserve('construction_states',nodes,{'version':version,'phase':name,'T':T,'nodes':nodes});grid=np.expm1(np.linspace(np.log1p(1),np.log1p(150),nodes))*1e9;vals=[];inverse=[]
     for P in grid:
      m.set_state(float(P),T);vals.append([float(getattr(m,f)) for f in FIELDS]);v=m.method.volume(P,T,m.params);inverse.append(float(abs(m.method.pressure(T,v,m.params)-P)/max(abs(P),m.params['K_0'])))
     vals=np.array(vals);assert np.isfinite(vals).all() and np.all(vals[:,1]>0) and np.all(vals[:,4:6]>0),'NONPOSITIVE_OR_NONFINITE_STATE';assert max(inverse)<=1e-10,'VOLUME_ROOT_GATE'
     spline=CubicSpline(grid,vals,axis=0,extrapolate=False);budget.reserve('qualification_states',9);hold=[]
     for P in np.expm1(np.linspace(np.log1p(1)+.017,np.log1p(150)-.019,9))*1e9:
      m.set_state(float(P),T);direct=np.array([float(getattr(m,f)) for f in FIELDS]);pred=spline(P);hold.append({'P_Pa':P,'rho_relative':abs(pred[1]/direct[1]-1),'G_scaled_relative':abs(pred[0]-direct[0])/max(abs(direct[0]),8.314462618*T)})
     err=max(max(x['rho_relative'],x['G_scaled_relative']) for x in hold);attempts.append({'nodes':nodes,'max_error':err,'holdouts':hold,'max_inverse_residual':max(inverse)})
     np.savez_compressed(out/(version+'_'+name+'_T'+str(T)+'_N'+str(nodes)+'.npz'),P=grid,properties=vals)
     if err<=1e-6:row['status']='FINITE_TABLE_PASS';break
    row['attempts']=attempts
   except Exception as e:row['error']=repr(e);row['attempts']=attempts;row['invalid_domain_mask']=True
   report.append(row);write(out/(version+'_'+name+'_T'+str(T)+'.json'),row)
 write(out/(version+'_SUMMARY.json'),[r for r in report if r['version']==version]);print(version,'table states',len([r for r in report if r['version']==version]),'failed',len([r for r in report if r['version']==version and r['status']!='FINITE_TABLE_PASS']),flush=True)
write(root/'TABLE_QUALIFICATION.json',{'tables':report,'all_table_cells_valid':all(x['status']=='FINITE_TABLE_PASS' for x in report),'complete_planet_provider':False,'state_counts':budget.used,'validity':'finitePTtable holdouts only, no phase stability or melt coverage inferred'})
