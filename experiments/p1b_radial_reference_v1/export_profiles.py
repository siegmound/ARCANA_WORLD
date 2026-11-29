"""Enrich retained radial diagnostics with phase/element fractions and masks."""
import csv,json
from radial import ROOT
from provider import Provider
from fe_provider import FeProvider
from burnman.utils.chemistry import atomic_masses
out=ROOT/'annotated_profiles01';out.mkdir(exist_ok=False);records=[]
for label,source,eos in [('MgSi',ROOT/'radial_attempt01/profile_00.csv',Provider.load(1000)),('MgFeSi',ROOT/'radial_fe_attempt01/profile_01.csv',FeProvider.load(.2))]:
 target=out/(label+'.csv');rows=list(csv.DictReader(source.open()));fields=list(rows[0])+['phase_mass_fractions_json','element_mass_fractions_json','validity_mask_json']
 with target.open('x') as f:
  writer=csv.DictWriter(f,fields);writer.writeheader()
  for row in rows:
   state=eos.state(float(row['P_Pa']),row['group']);phases=eos.groups[row['group']];weights=state['weights'];mass=sum(w*r['mass'] for w,r in zip(weights,phases));fractions={r['name']:float(w*r['mass']/mass) for w,r in zip(weights,phases) if w>1e-12};elements={}
   for w,r in zip(weights,phases):
    for e,n in r['formula'].items():elements[e]=elements.get(e,0.)+float(w*n*atomic_masses[e]/mass)
   assert abs(sum(elements.values())-1)<1e-10 and abs(sum(fractions.values())-1)<1e-10
   row.update(phase_mass_fractions_json=json.dumps(fractions,sort_keys=True),element_mass_fractions_json=json.dumps(elements,sort_keys=True),validity_mask_json=json.dumps({'static_reduced_EOS_diagnostic':True,'full_T0_admitted':False,'R_g_closure':False,'phase_basis_complete_for_planet':False,'cp_K_alpha':'branch properties only, not derivatives across first-order transitions','Deep':None,'thermal_history':None,'alloy_properties':None},sort_keys=True));writer.writerow(row)
 records.append({'label':label,'source':str(source),'output':str(target),'rows':len(rows),'mass_fraction_tolerance':1e-10,'new_radial_integrations':0,'derived_from_retained_failed_boundary_closure':True})
(out/'PROVENANCE.json').write_text(json.dumps(records,indent=2))
