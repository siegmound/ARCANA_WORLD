"""Seal three independent measured outcomes after all running jobs have stopped."""
import argparse,json,os,subprocess
from pathlib import Path
import arcana_g47_program as p
BASELINE='20e8dd90af187c98847179274877f4a5902334e1'

def guards():
 for lane in p.ROOTS:p.check(lane)
 verified={}
 for name,pin in p.read(p.CODE/'program_contract.json')['parents'].items():
  m=p.previous.prior.old.g38.verified_bundle(p.EV/name,pin);verified[name]={'manifest_sha256':pin,'files':len(m['files'])};print('FINAL_PARENT',name,flush=True)
 for row in p.read(p.CODE/'g15r_realization_contract.json')['file_bindings']:p.need(p.sha(Path(row['path']))==row['sha256'],'REGIONAL_BINDING_DRIFT')
 # Additional original C10 parent, whose older manifest uses nested hash/size rows.
 import sys
 sys.path.insert(0,str(p.CODE));import g15r_adapter as a
 cm=p.read(a.c10.OUT/'MANIFEST.json');p.need(p.sha(a.c10.OUT/'MANIFEST.json')==a.a.PIN,'C10_MANIFEST_DRIFT')
 for name,row in cm['files'].items():p.need(p.sha(a.c10.OUT/name)==(row['sha256'] if isinstance(row,dict) else row),'C10_MEMBER_DRIFT')
 _,container,*_=p.previous.prior.old.runtime();after=p.previous.prior.old.ar.tree_metadata(container)
 for root in p.ROOTS.values():p.need(p.read(root/'HISTORICAL_RUNTIME_METADATA_BEFORE.json')==after,'HISTORIC_METADATA_CHANGED')
 ri=p.read(p.previous.ROOT/'RUNTIME_READONLY_IDENTITY.json');runtime=p.EV/'R6_G45_DISTRIBUTED_AMR_CBF_20261128_NEW01/native_runtime/bin'
 for name,pin in ri['binary_sha256'].items():p.need(p.sha(runtime/name)==pin,'HISTORIC_NATIVE_BINARY_CHANGED')
 paths=subprocess.check_output(['git','ls-tree','-r','--name-only',BASELINE,'experiments/r6_thermo_provider_pilot_v1'],text=True).splitlines();protected=0
 for path in paths:
  if any(s in path for s in ['g46_','g46_constrained','g45_distributed','arcana_hpc_supervisor','arcana_g41_','arcana_g42_','arcana_g7_','arcana_g8_','arcana_g10','arcana_g11','arcana_g12','arcana_g13','arcana_g14','arcana_g15_','arcana_g17','arcana_g18','arcana_g30','arcana_g31','arcana_c11br1','c10_native','run_c10_']):
   old=subprocess.check_output(['git','show',BASELINE+':'+path]);p.need(Path(path).read_bytes()==old,'PROTECTED_CODE_CHANGED:'+path);protected+=1
 seen=set();runs=[]
 for lane,root in p.ROOTS.items():
  for file in sorted(root.rglob('RUN_EXIT.json')):
   d=p.read(file);p.need(not d['remaining'],'OWNED_JOB_REMAINS');runs.append({'lane':lane,'path':str(file.relative_to(root)),'exit_code':d['exit_code'],'wall_s':d['wall_s'],'peak_PSS_GiB':d['peak_aggregate_pss_observed_bytes']/2**30})
  for file in root.rglob('PROCESS_SAMPLES.jsonl'):
   for line in file.open():
    for row in json.loads(line)['processes']:seen.add((row['pid'],row['starttime']))
 for root in p.ROOTS.values():
  for f in root.glob('*COORDINATOR*json'):
   d=p.read(f)
   if 'pid' in d and 'starttime' in d:seen.add((d['pid'],d['starttime']))
 live=[]
 for pid,start in seen:
  try:
   s=Path('/proc',str(pid),'stat').read_text();s=s[s.rfind(')')+2:].split()
   if int(s[19])==start and s[0] not in ['Z','X']:live.append([pid,start])
  except (FileNotFoundError,ProcessLookupError):pass
 p.need(not live,'OBSERVED_PROCESS_STILL_LIVE');p.previous.prior.old.source_check()
 return {'screen_pass':True,'parents':verified,'additional_C10_members':len(cm['files']),'historic_metadata_entries_unchanged':len(after),'readonly_runtime_binary_checks':len(ri['binary_sha256']),'protected_code_files':protected,'all_15_G15_file_bindings_unchanged':True,'SOURCE_clean_unchanged':True,'observed_process_identities':len(seen),'observed_live_remaining':live,'supervised_runs':runs,**p.SCOPE}

def prepare(attempt):
 for lane in p.ROOTS:p.check(lane)
 a=p.read(p.ROOTS['A']/'GEOMETRY_REPORT.json');b=p.read(p.ROOTS['B']/('TRAJECTORY_REPORT_'+attempt+'.json'));c=p.read(p.ROOTS['C']/'REPORT.json')
 p.need(p.read(p.ROOTS['A']/'GEOMETRY_NEGATIVES_NEW01/REPORT.json')['screen_pass'],'GEOMETRY_NEGATIVES');p.need(p.read(p.ROOTS['B']/('REGIONAL_AUDIT_'+attempt+'.json'))['screen_pass'],'REGIONAL_AUDIT');p.need(p.read(p.ROOTS['B']/'ADAPTER_CONTENT_NEGATIVE_NEW01/REPORT.json')['screen_pass'],'ACTUAL_CHECKPOINT_CONTENT_NEGATIVE');p.need(p.read(p.ROOTS['A']/'MAP_JACOBIAN_NEW01/REPORT.json')['screen_pass'],'MAP_JACOBIANS');p.need(p.read(p.ROOTS['C']/'PORTABLE_ARCHIVE_FIXTURE_NEW01/REPORT.json')['screen_pass'],'PORTABLE_ARCHIVE_FIXTURE')
 tests=(p.ROOTS['C']/'FOCUSED_TESTS_NEW03.stdout').read_text();p.need('26 passed' in tests and 'failed' not in tests.lower(),'FOCUSED_TESTS')
 guard=guards()
 for lane,root in p.ROOTS.items():
  p.write(root/'FINAL_GUARDS.json',guard);p.write(root/'HARDWARE_AFTER.json',p.previous.prior.old.g44.host())
  dest=root/'COMMITTED_G47_CODE_SNAPSHOTS';dest.mkdir()
  commits=subprocess.check_output(['git','rev-list','--reverse',BASELINE+'..HEAD'],text=True).splitlines()
  for rev in commits:
   paths=subprocess.check_output(['git','ls-tree','-r','--name-only',rev,'experiments/r6_thermo_provider_pilot_v1','tests/test_g47_admission.py'],text=True).splitlines()
   for path in paths:
    if 'g47' not in path.lower():continue
    raw=subprocess.check_output(['git','show',rev+':'+path]);target=dest/rev/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
  report={'lane':lane,'status':{'A':a['status'],'B':b['status'],'C':c['status']}[lane],'completed_authorized_campaign':True,'all_three_scientific_gates_pass':False,'code_commit':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'geometry_native_cases':1,'regional_native_solves':b['native_regional_solves'],'accepted_regional_experimental_years':b['accepted_regional_experimental_years'],'G47_restart_variant_qualified':False,'G46_restart_scope_carried_unchanged':True,'original_tolerances_unchanged':True,'focused_tests_passed':26,'failure_preservation':'all preliminary failures, failed trials and raw data retained; later adjudications separate','delivery':'full independent inventories and LFS archive; publication receipt outside sealed roots',**p.SCOPE}
  p.write(root/'CAMPAIGN_CLOSURE_REPORT.json',report)
 print('G47_THREE_LANES_PREPARED',flush=True)

def seal():
 for lane,root in p.ROOTS.items():
  p.check(lane);report=p.read(root/'CAMPAIGN_CLOSURE_REPORT.json');files={};links={};cache={}
  for file in sorted(root.rglob('*')):
   if file==root/'MANIFEST.json':continue
   rel=str(file.relative_to(root))
   if file.is_symlink():links[rel]=os.readlink(file)
   if file.is_file():
    st=file.stat();key=(st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns)
    if key not in cache:cache[key]=p.sha(file)
    files[rel]=cache[key]
  p.write(root/'MANIFEST.json',{'status':report['status'],'source_sha':p.previous.prior.old.g25.SOURCE,'code_commit':report['code_commit'],'files':files,'symlink_targets':links,'closure_report_sha256':p.sha(root/'CAMPAIGN_CLOSURE_REPORT.json'),**p.SCOPE});print('SEALED',lane,p.sha(root/'MANIFEST.json'),len(files),flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('action',choices=['prepare','seal']);ap.add_argument('--attempt',default='NEW03');x=ap.parse_args();prepare(x.attempt) if x.action=='prepare' else seal()
