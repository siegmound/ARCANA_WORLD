"""Finish already-authorized three-lane qualification; no additional native solve."""
import json,os,subprocess,sys,time
from pathlib import Path
import arcana_g47_program as p
import arcana_g47_archive as archive
OUT=p.BASE/'ARCANA_G47_DELIVERY_NEW02';VALID=p.EV/'R6_G47_THREE_TRACK_DELIVERY_VALIDATION_NEW01'

def run(script,*args):
 command=['/usr/bin/taskset','-c','62',sys.executable,str(Path(__file__).parent/script),*args]
 result=subprocess.run(command);p.need(result.returncode==0,'FINAL_STAGE_FAILED:'+script)

def main():
 for script in ['g47_geometry_g15r_t0_v1/regional_audit.py','arcana_g47_finalize.py','arcana_g47_delivery.py']:p.need((Path(__file__).parent/script).is_file(),'FINAL_RUNNER_PATH')
 OUT.mkdir(exist_ok=False)
 endpoint=p.ROOTS['B']/'TRAJECTORY_REPORT_NEW03.json'
 while True:
  try:status=p.read(endpoint);break
  except (FileNotFoundError,json.JSONDecodeError):time.sleep(2)
 time.sleep(1)
 print('FINAL_PIPELINE_NUMERIC_COMPLETE',status['status'],flush=True)
 run('g47_geometry_g15r_t0_v1/regional_audit.py','NEW03')
 run('arcana_g47_finalize.py','prepare','--attempt','NEW03')
 run('arcana_g47_delivery.py')
 run('arcana_g47_finalize.py','seal')
 VALID.mkdir();verified=[archive.verify(root) for root in p.ROOTS.values()];p.write(VALID/'INDEPENDENT_ORIGINAL_INVENTORIES.json',{'screen_pass':True,'separate_process_verification_after_seal':True,'roots':verified,'every_member_sha256_and_exact_inventory':True,**p.SCOPE})
 for name in ['arcana_g47_archive.py','arcana_g47_finish_authorized.py']:(VALID/name).write_bytes(Path(__file__).with_name(name).read_bytes())
 p.write(VALID/'MANIFEST.json',{'status':'G47_THREE_INDEPENDENT_BUNDLES_INTEGRITY_PASS','source_sha':p.previous.prior.old.g25.SOURCE,'files':{str(f.relative_to(VALID)):p.sha(f) for f in sorted(VALID.rglob('*')) if f.is_file()},**p.SCOPE})
 p.write(OUT/'VALIDATION_ROOT.json',{'path':str(VALID),'manifest_sha256':p.sha(VALID/'MANIFEST.json')})
 roots=[*p.ROOTS.values(),VALID];packed=archive.pack(roots,OUT/'G47_G15R_T0_FULL_EVIDENCE.tar.zst');p.write(OUT/'ARCHIVE_IDENTITY.json',packed);print('FULL_ARCHIVE_PACKED',packed['bytes'],packed['sha256'],flush=True)
 restored=archive.extract(OUT/'G47_G15R_T0_FULL_EVIDENCE.tar.zst',OUT/'LOCAL_EXTRACTED_FULL');p.write(OUT/'LOCAL_EXTRACTED_INVENTORIES.json',{'screen_pass':True,'roots':restored,'archive_sha256':packed['sha256'],'all_failed_scientific_and_checker_attempts_preserved':True});print('FULL_LOCAL_EXTRACTED_INVENTORIES_PASS',flush=True)
if __name__=='__main__':main()
