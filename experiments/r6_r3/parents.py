from base import *
import subprocess
sys.path.insert(0,str(CODE.parent/'r6_thermo_provider_pilot_v1'))
import arcana_g47_archive as archive
reports=[]
for name,h in CON['parents'].items():
    root=EV/name
    assert sha(root/'MANIFEST.json')==h
    reports.append(archive.verify(root))
    print(name,flush=True)
base=EV.parents[1]
assert sha(next(base.glob('ARCANA_UNIVERSE_CANON_v0_3_73*.zip')))=='58ce3ccdef7a1e395877446948b5e4a06c1316bc1b5a79e9af679b66448778fd'
source=base/'ARCANA_WORLD_R6_C11A_VERIFY.a7voPe'
assert subprocess.check_output(['git','-C',source,'rev-parse','HEAD'],text=True).strip()=='901cbb4a38916190df6a881bb561b6558dd997dd'
assert not subprocess.check_output(['git','-C',source,'status','--porcelain'])
report('PARENTS.json',dict(inventories=reports,canon_zip_verified=True,source_clean=True))
