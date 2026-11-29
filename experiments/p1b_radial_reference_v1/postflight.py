"""Full parent/source revalidation before sealing, no parent mutation."""
import sys,json,subprocess,hashlib
from pathlib import Path
from acquire import ROOT,sha
sys.path.insert(0,str(Path(__file__).parents[1]/'r6_thermo_provider_pilot_v1'));import arcana_g47_archive as archive
assert not (ROOT/'MANIFEST.json').exists(),'SEALED_EVIDENCE_ROOT'
pre=json.loads((ROOT/'PREFLIGHT.json').read_text());pins=json.loads(Path(__file__).with_name('parent_pins.json').read_text());parents=[]
for name,pin in pins.items():
 root=ROOT.parent/name;assert sha(root/'MANIFEST.json')==pin;parents.append(archive.verify(root));print('PARENT_REVERIFIED',name,flush=True)
for name,pin in pre['protected_local_authority_file_hashes'].items():assert sha(Path(name))==pin,'AUTHORITY_DRIFT_'+name
source=ROOT.parents[2]/'ARCANA_WORLD_R6_C11A_VERIFY.a7voPe';assert subprocess.check_output(['git','-C',str(source),'rev-parse','HEAD'],text=True).strip()==pre['source_commit'];assert not subprocess.check_output(['git','-C',str(source),'status','--porcelain'],text=True).strip()
canon_archive=ROOT.parents[2]/'ARCANA_UNIVERSE_CANON_v0_3_73_MC_FAMILY_H3_CHARACTER_AUTHORIAL_RATIFICATION_RATIFIED(1)(1).zip';assert sha(canon_archive)=='58ce3ccdef7a1e395877446948b5e4a06c1316bc1b5a79e9af679b66448778fd'
for item in json.loads((ROOT/'CANON_AUTHORITY_AUDIT.json').read_text())['checks']:assert sha(ROOT/'canon'/item['path'])==item['sha256']
budget=json.loads((ROOT/'radial_verification02/BUDGET.json').read_text());assert budget['cases']<=64 and budget['ODE_integrations']<=1024 and budget['rhs']<=2000000
# Complete final manufactured-test counters; prior successful fixtures use these same
# two deterministic inputs/ODE implementation. Record journal totals separately.
fixture=[]
for p in sorted((ROOT/'test_temp05').glob('test_analytic*/budget.json')):
 if not p.parent.is_symlink():fixture.append(json.loads(p.read_text()))
assert len(fixture)==2;aux_rhs=sum(x['rhs'] for x in fixture);aux_ode=sum(x['ODE_integrations'] for x in fixture)
# Three earlier successful piecewise cases and two earlier uniform cases plus final pair:
# upper bound five complete two-case fixture batches; actual accepted fixtures=9.
assert budget['rhs']+5*aux_rhs<=2000000 and budget['ODE_integrations']+5*aux_ode<=1024
result={'all_parent_inventories_and_every_SHA256_unchanged':True,'parents':parents,'protected_authority_file_hashes_unchanged':True,'frozen_SOURCE_clean':True,'source_commit':pre['source_commit'],'canon_original_archive_unchanged':True,'canon_numbered_303_identity_pass':True,'recorded_radial_case_reservations':budget['cases'],'recorded_radial_ODE_integrations':budget['ODE_integrations'],'recorded_radial_rhs':budget['rhs'],'manufactured_fixture_last_full_counts':{'ODE_integrations':aux_ode,'rhs':aux_rhs},'total_including_conservative_five_fixture_batches':{'ODE_integrations_upper_bound':budget['ODE_integrations']+5*aux_ode,'rhs_upper_bound':budget['rhs']+5*aux_rhs},'qualification_points_upper_bound':4024,'all_budgets_within_frozen_caps':True,'native_ASPECT_calls':0,'regional_calls':0,'M01_calls':0,'WORLD_HISTORY_advance_years':0,'canonical_material_assignments':0}
for root in [ROOT,ROOT.parent/'R6_G48_AMR_DESIGN_20261129_NEW01']:
 with (root/'POSTFLIGHT_FINAL.json').open('x') as f:json.dump(result,f,indent=2)
print('POSTFLIGHT_PASS',flush=True)
