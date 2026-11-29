"""One-sided endpoint probes; no external P/T query outside frozen envelope."""
import json
from provider import ROOT,ADD,SLB_2011,SE_2015
from fe_provider import FE
checks=[]
for T in [300.,1000.,1500.]:
 names=[(SLB_2011,n,30e9) for n in ADD['mantle']['endmembers']]+[(SE_2015,n,200e9) for n in ['bcc_iron','fcc_iron','hcp_iron','liquid_iron']]
 if T==1000:names += [(SLB_2011,n,30e9) for n in FE['new_endmembers']]
 for module,name,P in names:
  m=getattr(module,name)();m.set_state(P,T);V=m.molar_volume;S=m.molar_entropy;Cp=m.molar_heat_capacity_p;K=m.isothermal_bulk_modulus_reuss;g=m.molar_gibbs;dt=.01;dp=1e5
  m.set_state(P+dp,T);gp=m.molar_gibbs;vp=m.molar_volume
  m.set_state(P-dp,T);gm=m.molar_gibbs;vm=m.molar_volume
  temps=[T+dt,T+2*dt] if T==300 else ([T-dt,T-2*dt] if T==1500 else [T-dt,T+dt]);vals=[]
  for t in temps:
   assert 300<=t<=1500;m.set_state(P,t);vals.append((m.molar_gibbs,m.molar_entropy))
  if T==300:dg=(-3*g+4*vals[0][0]-vals[1][0])/(2*dt);ds=(-3*S+4*vals[0][1]-vals[1][1])/(2*dt)
  elif T==1500:dg=(3*g-4*vals[0][0]+vals[1][0])/(2*dt);ds=(3*S-4*vals[0][1]+vals[1][1])/(2*dt)
  else:dg=(vals[1][0]-vals[0][0])/(2*dt);ds=(vals[1][1]-vals[0][1])/(2*dt)
  errors={'G_P':float(abs((gp-gm)/(2*dp)/V-1)),'minus_G_T':float(abs(-dg/S-1)),'Cp':float(abs(T*ds/Cp-1)),'K':float(abs(-V*2*dp/(vp-vm)/K-1))};checks.append({'phase':name,'P':P,'T':T,'external_probe_T':temps,'errors':errors,'pass':max(errors.values())<=1e-4})
r={'status':'PASS' if all(c['pass'] for c in checks) else 'FAILED','checks':checks,'qualification_points_upper_bound_including_prior':2779+5*len(checks),'supersedes':'endpoint centered external probes in earlier qualification logs; those logs retained','scope':'external EOS state queries bounded by frozen P/T envelope; internal library differentiation is an evaluated constitutive algorithm, not a new physical state trajectory'};assert r['qualification_points_upper_bound_including_prior']<=4096
with (ROOT/'BOUNDARY_SAFE_DERIVATIVES.json').open('x') as f:json.dump(r,f,indent=2)
print({k:v for k,v in r.items() if k!='checks'})
