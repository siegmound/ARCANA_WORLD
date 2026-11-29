from common import *
bounded()
import time,traceback
from thermo_provider import Pool,ADD
root=ROOTS['A'];out=root/'equilibrium_attempt01';out.mkdir(exist_ok=False);budget=Budget('A',CON['A']['budgets']);rows=[]
for version in ['SLB_2011','SLB_2024']:
 pool=Pool(version,budget)
 for p in ADD['equilibrium_grid_P_GPa']:
  for t in ADD['equilibrium_grid_T_K']:
   start=time.time();row={'version':version,'P_Pa':p*1e9,'T_K':t,'status':'EQUILIBRIUM_FAILED'}
   try:row=pool.equilibrium(p*1e9,t,version+str(p)+str(t))
   except Exception as e:row.update(error=repr(e),traceback=traceback.format_exc())
   row['wall_s']=time.time()-start;rows.append(row);write(out/(version+'_P'+str(p)+'_T'+str(t)+'.json'),row);print(version,p,t,row['status'],row.get('stationarity_over_RT'),row.get('minimum_tangent_over_RT'),row.get('error'),flush=True)
write(root/'EQUILIBRIUM_RESULT.json',{'states':rows,'all_grid_states_pass':all(r['status']=='EQUILIBRIUM_PASS' for r in rows),'new_radial_calls':0,'budget_used':budget.used,'coverage':'sixcomponent ferrousbenchmark, fullnative nonideal solid solutions; no melt/redox fullplanet qualification'})
