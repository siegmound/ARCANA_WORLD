"""Independent native holdouts of interpolated Gibbs energies; no new planet run."""
import json
import numpy as np
from provider import Provider,ROOT
from fe_provider import FeProvider,FE
checks=[]
for T in [300,1000,1500]:
 p=Provider.load(T)
 for group,rows in p.groups.items():
  for row in rows:
   for P in np.expm1(np.linspace(.023,np.log1p((150e9 if group=='mantle' else 365e9)/1e9)-.017,9))*1e9:
    m=row['mineral'];m.set_state(float(P),T);g=m.molar_gibbs;pred=row['spline'](P)[0];scale=max(abs(g),8.31446261815324*T);error=abs(pred-g)/scale;checks.append({'phase':row['name'],'T':T,'P':float(P),'G_absolute_error_J_mol':float(abs(pred-g)),'G_relative_scaled':float(error),'pass':bool(error<=1e-6)})
p=FeProvider.load()
for row in p.groups['mantle']:
 if row['name'] not in FE['new_endmembers']:continue
 for P in np.expm1(np.linspace(.023,np.log1p(150)-.017,9))*1e9:
  m=row['mineral'];m.set_state(float(P),1000);g=m.molar_gibbs;pred=row['spline'](P)[0];error=abs(pred-g)/max(abs(g),8.31446261815324*1000);checks.append({'phase':row['name'],'T':1000,'P':float(P),'G_absolute_error_J_mol':float(abs(pred-g)),'G_relative_scaled':float(error),'pass':bool(error<=1e-6)})
r={'status':'PASS' if all(x['pass'] for x in checks) else 'FAILED','checks':checks,'qualification_points_upper_bound_including_prior':2212+len(checks),'max_G_absolute_error_J_mol':max(x['G_absolute_error_J_mol'] for x in checks),'max_G_relative_scaled':max(x['G_relative_scaled'] for x in checks),'full_phase_coverage_certified':False,'qualification_scope':'finite holdouts only, not continuum/transition-point certification'};assert r['qualification_points_upper_bound_including_prior']<=4096
with (ROOT/'GIBBS_HOLDOUTS.json').open('x') as f:json.dump(r,f,indent=2)
print({k:v for k,v in r.items() if k!='checks'})
