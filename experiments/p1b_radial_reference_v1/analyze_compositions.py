"""Source-verified major-element scenarios, not canonical materials or EOS runs."""
import csv,json,hashlib
from pathlib import Path
from acquire import ROOT,sha
contract=json.loads(Path(__file__).with_name('composition_alternatives_contract.json').read_text());raw=ROOT/'sources/CI_Pyrolite_McDonough_Sun1995.csv';blob=hashlib.sha1(b'blob '+str(raw.stat().st_size).encode()+b'\0'+raw.read_bytes()).hexdigest();assert blob==contract['source_csv_blob']
M={}
for line in (ROOT/'vendor/burnman-2.1/burnman/data/input_masses/atomic_masses.dat').read_text().splitlines():
 if line and not line.startswith('%'):
  e,m=line.split();M[e]=float(m)
source={};ppb=False
for row in csv.DictReader(raw.open()):
 label=row['Element'];e=label.split()[0]
 if '(ppb)' in label:ppb=True
 factor=1e-2 if '(%)' in label else (1e-9 if ppb else 1e-6)
 source[e]={'CI':float(row['CI'])*factor,'Pyrolite':float(row['Pyrolite'])*factor,'raw_unit':'wt%' if '(%)' in label else ('ppb' if ppb else 'ppm')}
controls={}
for reservoir in ['CI','Pyrolite']:
 n={e:d[reservoir]/M[e] for e,d in source.items()};controls[reservoir]={'Mg_Si':n['Mg']/n['Si'],'Fe_MgFe':n['Fe']/(n['Mg']+n['Fe']),'Al_Si':n['Al']/n['Si'],'Ca_Si':n['Ca']/n['Si'],'Na_Si':n['Na']/n['Si'],'scope':'Earth/chondritic comparison only, not ARCANA bulk or differentiation proof'}
rows=[]
for alt in contract['alternatives']:
 n={'Mg':alt['Mg_Si'],'Fe':alt['Mg_Si']*alt['Fe_MgFe']/(1-alt['Fe_MgFe']),'Si':1.,'Al':alt['Al_Si'],'Ca':alt['Ca_Si'],'Na':alt['Na_Si']};n['O']=n['Mg']+n['Fe']+2*n['Si']+1.5*n['Al']+n['Ca']+.5*n['Na'];total=sum(M[e]*v for e,v in n.items());mantle={e:M[e]*v/total for e,v in n.items()};core=alt['core_mass_fractions'];assert abs(sum(core.values())-1)<1e-10
 oxides={'MgO':(n['Mg']*(M['Mg']+M['O']))/total,'FeO':(n['Fe']*(M['Fe']+M['O']))/total,'SiO2':(M['Si']+2*M['O'])/total,'Al2O3':n['Al']/2*(2*M['Al']+3*M['O'])/total,'CaO':n['Ca']*(M['Ca']+M['O'])/total,'Na2O':n['Na']/2*(2*M['Na']+M['O'])/total};assert abs(sum(oxides.values())-1)<1e-10
 for cmf in [.2,.3,.4]:
  elements=sorted(set(mantle)|set(core));planet={e:(1-cmf)*mantle.get(e,0)+cmf*core.get(e,0) for e in elements};error=abs(sum(planet.values())-1);assert error<=1e-10
  rows.append({'alternative':alt['id'],'core_mass_fraction_PRIOR':cmf,'planet_element_mass_fractions':planet,'mantle_element_mass_fractions':mantle,'mantle_oxide_mass_fractions':oxides,'core_element_mass_fractions':core,'element_reservoir_closure_error':error,'physical_partition_equilibrium_qualified':False,'alloy_EOS_qualified':False,'canonical':False})
result={'source_blob_verified':blob,'source_sha256':sha(raw),'source_unit_conversion':'pinned raw conversion.R followed; mixed wt%/ppm/ppb, no documentation/raw confusion','Earth_controls':controls,'candidate_stock_scenarios':rows,'candidate_ranges_interpretation':'designed priors, not calibrated posterior/confidence interval; no ARCANA stellar abundance dataset available','recommended_next_provider_case':'REFERENCE_METAL_CONTROL; author numerical selection still required','canonical_assignment':False}
with (ROOT/'COMPOSITION_ALTERNATIVES.json').open('x') as f:json.dump(result,f,indent=2)
print(json.dumps(controls))
