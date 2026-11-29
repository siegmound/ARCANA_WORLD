import json,time,traceback,sys
from pathlib import Path
from radial import Planet,Budget,Provider,ROOT,CON
out=ROOT/'radial_attempt01';out.mkdir(exist_ok=False);budget=Budget(out/'BUDGET.json');start=time.time();summary=[]
cases=[(1000,1.2,0.,1e-8,100.),(300,1.2,0.,1e-8,100.),(1500,1.2,0.,1e-8,100.),(1000,.9,0.,1e-8,100.),(1000,1.5,0.,1e-8,100.),(1000,1.2,100000.,1e-8,100.),(1000,1.2,0.,1e-7,100.),(1000,1.2,0.,1e-9,100.),(1000,1.2,0.,1e-8,50.)]
for i,(T,X,ps,rtol,r0) in enumerate(cases):
 budget.reserve('cases',{'T':T,'Mg_Si':X,'Psurface':ps,'rtol':rtol,'center_m':r0});p=None;row={'id':i,'T_K':T,'Mg_Si':X,'Psurface_Pa':ps,'rtol':rtol,'center_m':r0,'status':'FAILED'};t=time.time()
 try:
  p=Planet(Provider.load(T,X),budget,rtol,ps,r0);row.update(p.close());p.profile(out/('profile_%02d.csv'%i))
  if row['status']=='NUMERICAL_CLOSURE_PASS':
   row['independent_conservation']=p.independent(16);a=row['independent_conservation'];row['conservation_pass']=a['mass_relative']<=1e-6 and a['hydrostatic_relative']<=1e-5
 except Exception as e:row['error']=repr(e);row['traceback']=traceback.format_exc()
 row['wall_s']=time.time()-t;summary.append(row)
 if p:(out/('trials_%02d.json'%i)).write_text(json.dumps(p.trials,indent=2))
 budget.flush();(out/'SUMMARY.json').write_text(json.dumps(summary,indent=2));print(json.dumps(row),flush=True)
 if time.time()-start>570:break
(out/'EXECUTION.json').write_text(json.dumps({'wall_s':time.time()-start,'completed_cases':len(summary),'required_cases':len(cases),'within_scope':True,'native_ASPECT_calls':0,'regional_calls':0,'time_advance':0},indent=2))
