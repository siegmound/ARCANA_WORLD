#!/usr/bin/env python3
"""Three independent authorized lanes. All historical parents are immutable."""
import argparse,json,os,shutil,subprocess
from pathlib import Path
import arcana_g46_campaign as previous
BASE=previous.BASE;EV=previous.EV;CODE=Path(__file__).with_name('g47_geometry_g15r_t0_v1')
ROOTS={'A':EV/'R6_G47_GEOMETRY_COMPATIBILITY_20261128_NEW01','B':EV/'R6_G15R_CORRECTED_REGIONAL_20261128_NEW01','C':EV/'R6_G47_T0_DECISION_PACKS_20261128_NEW01'}
PINS={'program_contract.json':'2cafffa6b66a7f4228ea8cf69ed49c3d0fd97e8e621555124676f6513da86fb0','g47_geometry_contract.json':'8a97043d13f9130cd9917dba0c4d5a37251a5b5de2390707880a01ae1fecd65b','g15r_realization_contract.json':'b892962c1f342fb4053331db1c441563ce2066e75a2514b6c905bbc9fec68f0a','t0_decision_packs_contract.json':'f1aa3bf8f58fa06817267075da8d94891bdea00a35313cd3f501ec5119a5fae7'}
sha,read,write,need=previous.sha,previous.read,previous.write,previous.need
SCOPE=read(CODE/'program_contract.json')['scope']

def check(track):
 previous.prior.old.source_check();need(not (ROOTS[track]/'MANIFEST.json').exists(),'SEALED_'+track)
 for name,pin in PINS.items():need(sha(CODE/name)==pin and sha(ROOTS[track]/name)==pin,'FROZEN_CONTRACT_DRIFT:'+name)

def preflight():
 check('A');parents=[]
 for name,pin in read(CODE/'program_contract.json')['parents'].items():
  m=previous.prior.old.g38.verified_bundle(EV/name,pin);parents.append({'path':name,'manifest_sha256':pin,'members':len(m['files'])});print('PARENT_FULL_INVENTORY',name,flush=True)
 for row in read(CODE/'g15r_realization_contract.json')['file_bindings']:need(sha(Path(row['path']))==row['sha256'],'G15_BINDING_DRIFT')
 h=previous.prior.old.g44.host();h['numa_nodes']={str(i):{'cpulist':(Path('/sys/devices/system/node')/f'node{i}/cpulist').read_text().strip()} for i in range(4)}
 need(set([0,16,32,48,1,17,33,49,60,61,62,63])<=os.sched_getaffinity(0),'CPU_ALLOCATION')
 _,container,*_=previous.prior.old.runtime();meta=previous.prior.old.ar.tree_metadata(container)
 for track,root in ROOTS.items():
  write(root/'PARENT_PREFLIGHT.json',{'screen_pass':True,'parents':parents,'full_inventories_verified':True,'aggregate_verification_reused_across_lanes':True,**SCOPE});write(root/'HARDWARE_BEFORE.json',h);write(root/'HISTORICAL_RUNTIME_METADATA_BEFORE.json',meta)
 write(ROOTS['B']/'G15_AUTHORIZATION_REALIZATION.json',{'author_explicit_T0_and_adapter':True,'author_conditional_max162yr':True,'max288native_solves':True,'old_proposal_not_changed':True,'regional_experimental_solve_counter_separate':True,'legacy_flag_semantics':'ARCANA_solves historically denotes ARCANA physical branch work, not ASPECT synthetic calls. New regional experimental calls and elapsed time explicitly recorded; global/WORLD_HISTORY remain zero.',**SCOPE})
 print('THREE_LANE_PREFLIGHT_PASS',len(parents),flush=True)

def supervise(track,case,argv,env,cpu=None,pss_gib=None,timeout=600):
 check(track);(case/'tmp').mkdir(exist_ok=True);root=ROOTS[track]
 args=(['/usr/bin/taskset','-c',str(cpu)] if cpu is not None else [])+list(argv)
 cfg={'case':str(case),'tag':sha(case/'JOB_IDENTITY.json') if (case/'JOB_IDENTITY.json').exists() else __import__('hashlib').sha256(str(case).encode()).hexdigest(),'argv':args,'environment':env,'timeout_s':timeout,'aggregate_pss_abort_bytes':(pss_gib or (8 if track=='B' else 16))*2**30,'host_available_floor_bytes':max(64*2**30,int(read(root/'HARDWARE_BEFORE.json')['memavailable_bytes']*.25)),'sample_interval_s':.5}
 write(case/'config.json',cfg);write(case/'G47_CODE_IDENTITY.json',{'git_head':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'runner_sha256':sha(Path(__file__)),'contracts':PINS,'track':track})
 with (case/'SUPERVISOR.stdout').open('x') as out,(case/'SUPERVISOR.stderr').open('x') as err:
  rc=subprocess.run(['/usr/bin/python3',str(Path(__file__).with_name('arcana_hpc_supervisor.py')),'--run',str(case/'config.json')],stdout=out,stderr=err).returncode
 need(rc==0,'SUPERVISOR_FAILURE');r=read(case/'RUN_EXIT.json');need(not r['remaining'],'OWNED_PROCESS_REMAINS');return r
if __name__=='__main__':preflight()
