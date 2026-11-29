"""Full direct-parent inventory and canonical/source binding, read-only parents."""
import json,sys,hashlib,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]/'r6_thermo_provider_pilot_v1'))
import arcana_g47_archive as archive
CODE=Path(__file__).parent;BASE=Path('/home/jlpfritas/HPC-POMDP/Arcana');ROOT=BASE/'ARCANA_WORLD_EVIDENCE/R6/R6_T0_P1B_RADIAL_REFERENCE_20261129_NEW01';G48=ROOT.parent/'R6_G48_AMR_DESIGN_20261129_NEW01';PINS=json.loads((CODE/'parent_pins.json').read_text())
def write(p,d):
 with p.open('x') as f:json.dump(d,f,indent=2,sort_keys=True);f.write('\n')
source=BASE/'ARCANA_WORLD_R6_C11A_VERIFY.a7voPe';assert subprocess.check_output(['git','-C',str(source),'rev-parse','HEAD'],text=True).strip()=='901cbb4a38916190df6a881bb561b6558dd997dd';assert not subprocess.check_output(['git','-C',str(source),'status','--porcelain'],text=True).strip()
parents=[]
for name,pin in PINS.items():
 root=ROOT.parent/name;assert archive.sha(root/'MANIFEST.json')==pin;row=archive.verify(root);parents.append(row);print('PARENT_FULL_VERIFIED',name,row['files'],flush=True)
files=['R6_INITIAL_WORLD_MATERIALIZATION_MANIFEST.json','R6_INITIAL_WORLD_PHYSICAL_SPECIFICATION.json','R6_INITIAL_WORLD_PHYSICAL_SPECIFICATION.md','R6_PRE_ORBDATA_MATERIAL_REFERENCE_COLUMN_V1.json','R6_GEODYNAMIC_LAW_AUTHORITY_MATRIX.json','HISTORICAL_DEEP_COUPLING_BRIDGE_CONTRACT_v0_6D.md','docs/arcana/TECTONIC_DEEP_CANON_GUIDED_PILOT.md','experiments/r6_thermo_provider_pilot_v1/g47_fair_receipt_v1.json','experiments/r6_thermo_provider_pilot_v1/g47_geometry_g15r_t0_v1/CURVED_SPACE_DESIGN.md','experiments/r6_thermo_provider_pilot_v1/m01_research_selection_v1.json',*map(str,Path('experiments/t0_geochemical_reference_v1/data').glob('*'))]
bindings={p:archive.sha(Path(p)) for p in files};scope=json.loads((CODE/'execution_contract.json').read_text())['scope']
for root in [ROOT,G48]:write(root/'PREFLIGHT.json',{'screen_pass':True,'full_parents':parents,'protected_local_authority_file_hashes':bindings,'frozen_SOURCE_clean':True,'source_commit':'901cbb4a38916190df6a881bb561b6558dd997dd','old_g15r_and_g47_g43_evidence_unchanged':True,'code_commit':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),**scope})
print('P1B_PREFLIGHT_PASS',flush=True)
