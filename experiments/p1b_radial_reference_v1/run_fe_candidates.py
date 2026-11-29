import json,time,traceback
from radial import Planet,Budget,ROOT
from fe_provider import FeProvider
out=ROOT/'radial_fe_attempt01';out.mkdir(exist_ok=False);budget=Budget(out/'BUDGET.json');start=time.time();summary=[];nominal=None
for i,fe in enumerate([.1,.2,.3]):
 budget.reserve('cases',{'Fe_MgFe':fe,'T':1000});p=Planet(FeProvider.load(fe),budget);row={'id':i,'Fe_MgFe':fe,'T_K':1000,'Mg_Si':1.2,'status':'FAILED'};t=time.time()
 try:
  row.update(p.close());p.profile(out/('profile_%02d.csv'%i))
  if row['status']=='NUMERICAL_CLOSURE_PASS':
   row['independent_conservation']=p.independent(16);q=row['independent_conservation'];row['conservation_pass']=q['mass_relative']<=1e-6 and q['hydrostatic_relative']<=1e-5
   if nominal is None and row['conservation_pass']:nominal=dict(row)
 except Exception as e:row['error']=repr(e);row['traceback']=traceback.format_exc()
 row['wall_s']=time.time()-t;summary.append(row);(out/('trials_%02d.json'%i)).write_text(json.dumps(p.trials,indent=2));budget.flush();(out/'SUMMARY.json').write_text(json.dumps(summary,indent=2));print(json.dumps(row),flush=True)
if nominal:
 for j,(tol,r0,ps) in enumerate([(1e-7,100.,0.),(1e-9,100.,0.),(1e-8,50.,0.),(1e-8,100.,100000.)],start=3):
  budget.reserve('cases',{'refinement':j,'rtol':tol,'r0':r0,'Psurface':ps});p=Planet(FeProvider.load(nominal['Fe_MgFe']),budget,tol,ps,r0);row={'id':j,'Fe_MgFe':nominal['Fe_MgFe'],'rtol':tol,'center_m':r0,'Psurface':ps,'status':'FAILED'}
  try:
   row['residual']=p.integrate(nominal['parameters']);d=p.last;row.update(status='REFINEMENT_EVALUATED',R_m=d['radius'],mass_kg=d['mass'],g_m_s2=d['g'],Rc_m=d['Rc'],Pc_Pa=d['Pc'],P_CMB_Pa=d['Pi']);row['independent_conservation']=p.independent(16);p.profile(out/('profile_%02d.csv'%j))
   row['relative_changes']={k:abs(row[k]/nominal[k]-1) for k in ['R_m','mass_kg','g_m_s2','Rc_m']};row['refinement_pass']=max(row['relative_changes'].values())<=1e-5
  except Exception as e:row['error']=repr(e);row['traceback']=traceback.format_exc()
  summary.append(row);budget.flush();(out/'SUMMARY.json').write_text(json.dumps(summary,indent=2));print(json.dumps(row),flush=True)
(out/'EXECUTION.json').write_text(json.dumps({'wall_s':time.time()-start,'nominal_case':nominal,'cases':len(summary),'native_ASPECT_calls':0,'M01_calls':0,'time_advance':0},indent=2))
