import json,time,traceback
from radial import Planet,Budget,ROOT
from fe_provider import FeProvider
from provider import Provider
out=ROOT/'radial_verification02';out.mkdir(exist_ok=False);b=Budget(out/'BUDGET.json');rows=[]
for label,fe in [('MgSi',None),('MgFeSi',.2)]:
 nominal=None
 for tol,center in [(1e-8,100.),(1e-7,100.),(1e-9,100.),(1e-8,50.)]:
  b.reserve('cases',{'fixed_domain_cap_diagnostic':label,'tol':tol,'center':center});p=Planet(Provider.load(1000) if fe is None else FeProvider.load(fe),b,tol,center=center);r={'label':label,'rtol':tol,'center_m':center,'status':'FAILED','target_closure_pass':False,'purpose':'numerical conservation/refinement of rejected-boundary static profile, never ARCANA nominal T0'}
  try:
   p.integrate([3.65,1.5]);d=p.last;r.update(R_m=d['radius'],mass_kg=d['mass'],g_m_s2=d['g'],Rc_m=d['Rc']);r['conservation']=p.independent(16);q=r['conservation'];r['conservation_pass']=bool(q['mass_relative']<=1e-6 and q['hydrostatic_relative']<=1e-5)
   if nominal is None:nominal=dict(r)
   r['relative_refinement']={k:abs(r[k]/nominal[k]-1) for k in ['R_m','mass_kg','g_m_s2','Rc_m']};r['refinement_pass']=bool(max(r['relative_refinement'].values())<=1e-5);r['status']='NUMERICAL_CHECK_PASS' if r['conservation_pass'] and r['refinement_pass'] else 'NUMERICAL_CHECK_FAILED'
  except Exception as e:r['error']=repr(e);r['traceback']=traceback.format_exc()
  rows.append(r);b.flush();(out/'RESULT.json').write_text(json.dumps(rows,indent=2));print(json.dumps(r),flush=True)
