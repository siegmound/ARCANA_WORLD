import sys,json,subprocess,shutil
from pathlib import Path
from common import *
sys.path.insert(0,str(CODE.parent/'r6_thermo_provider_pilot_v1'));import arcana_g47_archive as a
reports=[]
for name,pin in {**CON['parent_manifests'],'R6_G15R_CORRECTED_REGIONAL_20261128_NEW01':CON['G15R_manifest']}.items():
 p=EV/name;assert sha(p/'MANIFEST.json')==pin;reports.append(a.verify(p));print('VERIFIED',name,flush=True)
base=EV.parents[1];source=base/'ARCANA_WORLD_R6_C11A_VERIFY.a7voPe';assert subprocess.check_output(['git','-C',str(source),'rev-parse','HEAD'],text=True).strip()=='901cbb4a38916190df6a881bb561b6558dd997dd';assert not subprocess.check_output(['git','-C',str(source),'status','--porcelain'],text=True).strip()
canon=next(base.glob('ARCANA_UNIVERSE_CANON_v0_3_73*.zip'));assert sha(canon)==CON['canon_zip_sha256'];audit=json.loads((OLD/'CANON_AUTHORITY_AUDIT.json').read_text());assert all(sha(OLD/'canon'/r['path'])==r['sha256'] for r in audit['checks'])
assert sha(Path(CON['source_runtime'])/'burnman/eos/slb.py')==CON['SLB_v2_sha256']
for root in ROOTS.values():write(root/'PREFLIGHT.json',{'parents':reports,'source_clean':True,'canon303_verified':True,'baseline':CON['baseline'],'contract_sha256':sha(CODE/'execution_contract.json'),'source_runtime_readonly':True})
# Private v2 source, original immutable; dependencies reused read-only.
shutil.copytree(Path(CON['source_runtime']),ROOTS['A']/'runtime/burnman-2.1');print('PREFLIGHT_PASS',flush=True)
