import json,time,sys
from pathlib import Path
import numpy as np
from provider import Provider,ROOT,CON,DomainError
out=ROOT/'qualification_attempt02';out.mkdir(exist_ok=False);start=time.time();result={'status':'FAILED','tests':[],'qualification_points':0}
try:
 for T in [300,1000,1500]:
  p=Provider(T);p.save(out/('tables_T'+str(T)));result['qualification_points']+=len(p.holdouts)
  for group in ['core','mantle']:
   for row in p.groups[group]:
    m=row['mineral'];P=30e9 if group=='mantle' else 200e9;dt=.01;dp=1e5
    m.set_state(P,T);V=m.molar_volume;S=m.molar_entropy;Cp=m.molar_heat_capacity_p;K=m.isothermal_bulk_modulus_reuss;M=m.params['molar_mass']
    m.set_state(P+dp,T);gp=m.molar_gibbs;vp=m.molar_volume
    m.set_state(P-dp,T);gm=m.molar_gibbs;vm=m.molar_volume
    m.set_state(P,T+dt);gtp=m.molar_gibbs;sp=m.molar_entropy
    m.set_state(P,T-dt);gtm=m.molar_gibbs;sm=m.molar_entropy
    result['qualification_points']+=5
    errors={'dGdP_vs_V':abs((gp-gm)/(2*dp)/V-1),'minus_dGdT_vs_S':abs(-(gtp-gtm)/(2*dt)/S-1),'TdSdT_vs_Cp':abs(T*(sp-sm)/(2*dt)/Cp-1),'minus_VdPdV_vs_K':abs(-V*(2*dp)/(vp-vm)/K-1)}
    result['tests'].append({'T':T,'phase':row['name'],'errors':errors,'pass':bool(max(errors.values())<=CON['tolerances']['thermodynamic_derivative_relative'])})
 for args in [(-1,'mantle'),(150e9+1,'mantle'),(365e9+1,'core')]:
  try:p.state(*args);raise AssertionError('NEGATIVE_NOT_REJECTED')
  except DomainError:pass
 assert result['qualification_points']<=4096
 result['status']='PASS' if all(t['pass'] for t in result['tests']) else 'FAILED_THERMODYNAMIC_DERIVATIVE'
except Exception as e:result['error']=repr(e)
result['wall_s']=time.time()-start;(out/'RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result));sys.exit(0 if result['status']=='PASS' else 1)
