"""Corrected regional adapter: fresh native solve for each geometry/thermal state."""
import argparse,copy,json,os,shutil,subprocess,sys,traceback,fcntl
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parents[1]));import arcana_g47_program as p
import arcana_g11_adaptive_pilot as g11
import arcana_g12_joint_profile_extended as g12
import arcana_g14_adaptive_trajectory as g14
import arcana_g15_midpoint_coupling as g15
import arcana_g18_direct_csr as g18
import arcana_g17_live_sparse_nonlinear as g17
import arcana_g30_regional_metric_regression as g30
import arcana_g4_controlled_transport as g4
import arcana_g5_column_heat as g5
import arcana_g8_staggered_restart as g8
import arcana_g7_paired_resolve as g7
import arcana_c11br1_convergence as r1
from experiments.r6_thermo_provider_pilot_v1 import run_c10_controlled_region as c10,c10_native as native
from arcana_worldsim.r6.shellset_mesh.feg import parse_feg
ROOT=p.ROOTS['B'];CON=p.read(p.CODE/'g15r_realization_contract.json');CON['checkpoint_fields']=p.read(Path(__file__).parents[1]/'g46_constrained_gauge_v1/g15_corrected_executable_contract.json')['checkpoint_fields'];a=g11.a
PROVIDERS={'band':'R6_THERMO_G30_REGIONAL_METRIC_REGRESSION_NEW01','CSR':'R6_THERMO_G31_CORRECTED_DIRECT_CSR_NEW01'}

def native_child(work,provider,exe):
 env=os.environ.copy();args=[sys.executable,str(Path(__file__).resolve()),'--worker-only',provider,'--work',str(work)]
 with (work/'worker.stdout').open('x') as out,(work/'worker.stderr').open('x') as err,(work/'run.log').open('x') as log:
  worker=subprocess.Popen(args,env=env,stdout=out,stderr=err)
  try:
   process=subprocess.run([str(exe)],cwd=work,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=120)
   if process.returncode==0:wrc=worker.wait(timeout=5)
   else:wrc=None
  finally:
   if worker.poll() is None:worker.terminate();worker.wait(timeout=5)
 p.need(process.returncode==0 and wrc==0,'NATIVE_OR_WORKER_EXIT');return 0

def source_and_seed_gate(meta):
 p.need(meta['seed_elapsed_years']==0 and meta['seed_kind']=='UNEVOLVED_GEOMETRY_THERMAL_CORRECTED_MECHANICS','CONTAMINATED_LEGACY_SEED')
 p.need(meta['metric']=='FB2_slopey_divided_by_sinA','WRONG_FB2_METRIC')
 p.need(meta['predictor_in_accepted_ledger'] is False,'PREDICTOR_DOUBLE_COUNT')
 p.need(meta['mask_sha256']==p.sha(c10.OUT/'controlled.bcs'),'D12_OR_BOUNDARY_MASK_DROPPED')
 p.need(set(meta['complete_fields'])==set(CON['checkpoint_fields']),'RESTART_FIELDS_MISSING')
 p.need(meta['clock_years']==meta['expected_clock_years'],'RESTART_CLOCK_MISMATCH')
 return True

def admit_checkpoint(cp,pin,provider):
 """Bind actual checkpoint contents to fresh corrected T0, not metadata labels."""
 p.need(provider in PROVIDERS,'UNKNOWN_REGIONAL_PROVIDER');state=g11.load(cp,pin);seed=ROOT/('checkpoint_t0_'+provider)
 p.need(p.sha(cp/'initial.json')==p.sha(seed/'initial.json'),'CONTAMINATED_OR_WRONG_METRIC_INITIAL_CONTENT')
 for name in ['package.json','controlled.bcs','runtime.control','regional_reporting_plates.dat','original.feg','original_PRE.dat','regional.in']:
  p.need(p.sha(cp/name)==p.sha(seed/name),'CHECKPOINT_SOURCE_MASK_OR_CONTROL_DRIFT:'+name)
 p.need(0<=state[1]['elapsed_years']<=162 and state[1]['elapsed_years']<state[1]['event_horizon_year'],'REGIONAL_CHECKPOINT_CLOCK_OR_EVENT')
 return state

def init_providers():
 out=ROOT/'providers';out.mkdir(exist_ok=True)
 for name,parentname in PROVIDERS.items():
  source=p.EV/parentname/'build';identity=p.read(source/'BUILD_IDENTITY.json');dest=out/name;dest.mkdir(exist_ok=True)
  p.need(p.sha(source/'solve.exe')==identity['exe_sha256'],'PROVIDER_BINARY_DRIFT')
  p.need('slopey = slopey + zA * dYSP(j, m, i) / sinA' in (source/'MOD_Shells.f90').read_text(),'WRONG_FB2_METRIC')
  for f,pin in identity['source_sha256'].items():p.need(p.sha(source/f)==pin,'PROVIDER_SOURCE_DRIFT:'+f);
  for f in identity['source_sha256']:
   if (dest/f).exists():p.need(p.sha(dest/f)==identity['source_sha256'][f],'RETRY_PROVIDER_COPY_DRIFT')
   else:shutil.copy2(source/f,dest/f)
  
  if not (dest/'solve.exe').exists():shutil.copy2(source/'solve.exe',dest/'solve.exe')
  if not (dest/'BUILD_IDENTITY.json').exists():p.write(dest/'BUILD_IDENTITY.json',identity)
 for file in g7.DECK:p.need((c10.OUT/file).exists(),'T0_NATIVE_DECK_MISSING')
 m=p.read(c10.OUT/'MANIFEST.json');p.need(p.sha(c10.OUT/'MANIFEST.json')==a.PIN,'C10_PIN')
 for name,pin in m['files'].items():p.need(p.sha(c10.OUT/name)==(pin['sha256'] if isinstance(pin,dict) else pin),'C10_FILE_DRIFT:'+name)
 p.write(ROOT/'C10_ADDITIONAL_PARENT_VERIFIED.json',{'path':str(c10.OUT),'manifest_sha256':a.PIN,'full_member_hashes_verified':True,'members':len(m['files'])})

def reserve_solve(work,provider):
 ledger=ROOT/'NATIVE_SOLVE_LEDGER';ledger.mkdir(exist_ok=True)
 with (ROOT/'NATIVE_SOLVE_BUDGET.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX);n=len(list(ledger.glob('*.json')))+1;p.need(n<=288,'NATIVE_SOLVE_BUDGET');p.write(ledger/f'{n:04d}.json',{'native_regional_solve':n,'provider':provider,'work':str(work),'global_solve':False})
 return n

def enforce_parity(row):
 p.need(all(max(x['A'],x['b'])<=1e-12 for x in row['assembly']) and max(row['fields'].values())<=1e-10,'CSR_BAND_MISMATCH');return True

def mechanics(folder,deck,provider,package=None):
 p.check('B');folder.mkdir();work=folder/'native';work.mkdir();ref=folder/'reference';ref.mkdir();viewdir=folder/g7.C10_NAME;viewdir.mkdir()
 meta=p.read(ROOT/'providers'/provider/'BUILD_IDENTITY.json');p.need(p.sha(ROOT/'providers'/provider/'solve.exe')==meta['exe_sha256'],'PROVIDER_BINARY_CHANGED');p.need(p.sha(ROOT/'providers'/provider/'MOD_Shells.f90')==meta['source_sha256']['MOD_Shells.f90'],'PROVIDER_SOURCE_CHANGED')
 # G12 projection decks omit runtime controls; replay the qualified T0 control bytes.
 if not (deck/'regional.in').exists():shutil.copy2(ROOT/'t0_deck/regional.in',deck/'regional.in')
 p.need(p.sha(deck/'regional.in')==p.sha(ROOT/'t0_deck/regional.in'),'CONTROL_REPLAY')
 for name in (*g7.DECK,'regional.in',g11.SIDE):shutil.copy2(deck/name,work/name)
 p.need(p.sha(work/'controlled.bcs')==p.sha(c10.OUT/'controlled.bcs'),'D12_OR_BOUNDARY_MASK_DROPPED')
 if provider=='CSR':g18.stage_graph(work)
 seq=reserve_solve(work,provider);env={'PATH':os.environ['PATH'],'HOME':os.environ.get('HOME','/home/jlpfritas'),'PYTHONPATH':os.environ['PYTHONPATH'],'PYTHONDONTWRITEBYTECODE':'1','OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1'}
 print('G15R_MECHANICS',seq,provider,folder.name,flush=True)
 run=p.supervise('B',work,[sys.executable,str(Path(__file__).resolve()),'--native-child',provider,'--work',str(work),'--exe',str(ROOT/'providers'/provider/'solve.exe')],env,cpu=int(os.environ.get('ARCANA_G15R_JOB_CPU',60 if provider=='band' else 61)),pss_gib=8,timeout=120)
 p.need(run['exit_code']==0 and (work/'C11B_FINAL_REQUEST').exists() and not (work/'G17_WORKER_FAILED').exists(),'NATIVE_OR_WORKER_FAILURE')
 log=(work/'run.log').read_text();p.need('C11B_FINAL_REASSEMBLY_STOP_BEFORE_EXTRA_SOLVER' in log,'NATIVE_FINAL_REFRESH');package=copy.deepcopy(package or p.read(c10.OUT/'COMPLETE_CANDIDATE_INPUT_PACKAGE.json'));mesh=parse_feg((deck/'regional.feg').read_text(),mode='SHELLS_READY')
 for item,node in zip(package['G4_mapping']['nodes'],mesh.nodes,strict=True):p.need(item['local_id']==node.node_id,'NODE_BINDING');item['runtime_lat_lon_deg']=[node.latitude_deg,node.longitude_deg]
 p.write(viewdir/'COMPLETE_CANDIDATE_INPUT_PACKAGE.json',package)
 # Boundary indices/targets are unchanged authorized kinematic controls, not old mechanical state.
 with np.load(p.EV/'R6_THERMO_G30_REGIONAL_METRIC_REGRESSION_NEW01/reference/C11_MATRICES.npz') as old:held=old['held'];free=old['free'];target=old['target']
 codec=a.matrix if provider=='band' else g18.dense_for_audit
 A,b=codec(work/'iter_001_pre.dat');B,d=codec(work/'iter_001_post.dat');np.savez(ref/'C11_MATRICES.npz',held=held,free=free,target=target,A_pre=A,A_post=B,b_pre=b,b_post=d)
 original=a.matrix;r1.MAX_ITER=g7.MAX_ITER;r1.NATIVE_TOL=g8.ULTRA;a.matrix=codec
 try:result=r1.analysis(work,ref,a)
 finally:a.matrix=original
 p.write(work/'MECHANICAL_ANALYSIS.json',result)
 p.need(result['screen_pass'] and max(result[k] for k in ['final_free_relative_residual','work_balance_relative_defect','stress_refresh_relative_max_component'])<=g7.FINE_SCREEN,'MECHANICAL_BALANCE_GATE')
 p.need(all(p.sha(work/n)==p.sha(deck/n) for n in (*g7.DECK,'regional.in',g11.SIDE)),'NATIVE_INPUT_CHANGED')
 result.update(provider=provider,native_regional_solve_index=seq,first_matrix_reference='current-state native assembly, boundary controls independently preserved; cross-provider assembly parity is separate independent gate',measured_relative_stress_power_not_silently_added_as_heat=True)
 p.write(folder/'MECHANICS_REPORT.json',result);return result,work/'C11B_FINAL_STATE.npz'

def parity(left,right):
 lw=left/'native';rw=right/'native';rows=[]
 pairs=[(f.name,f.name) for f in sorted([*lw.glob('iter_*_pre.dat'),*lw.glob('iter_*_post.dat')])]+[('final_pre.dat','final_pre.dat'),('final_post.dat','final_post.dat')]
 for name,_ in pairs:
  x,b=a.matrix(lw/name);y,c=g18.dense_for_audit(rw/name);rows.append({'file':name,'A':g30.rel(x,y),'b':g30.rel(b,c)})
 with np.load(lw/'C11B_FINAL_STATE.npz') as x,np.load(rw/'C11B_FINAL_STATE.npz') as y:fields={k:g30.rel(x[k],y[k]) for k in g7.FIELDS}
 return {'screen_pass':bool(max(max(x['A'],x['b']) for x in rows)<=1e-12 and max(fields.values())<=1e-10),'assembly':rows,'fields':fields}

def t0():
 p.check('B');init_providers();source=p.EV/'R6_THERMO_G4_CONTROLLED_TRANSPORT_NEW01/INITIAL_CHECKPOINT.json';s=g4.unseal(source);p.need(s['elapsed_years']==0,'LEGACY_SEED_TIME');p.need(p.sha(c10.OUT/'regional_PRE.dat')==s['PRE_source_sha256'],'INITIAL_PRE_BINDING')
 deck=ROOT/'t0_deck';deck.mkdir()
 for name in g7.DECK:shutil.copy2(c10.OUT/name,deck/name)
 ctl=dict(p.read(c10.OUT/'COMPLETE_CANDIDATE_INPUT_PACKAGE.json')['lr_native_parameters'],maxItr=g7.MAX_ITER,okToQt=g8.ULTRA);(deck/'regional.in').write_text(native.serialize_lr(ctl));(deck/g11.SIDE).write_text(g11.t10.sidecar(np.zeros((81,2,64))))
 results={}
 for name in PROVIDERS:results[name]=mechanics(ROOT/('t0_'+name),deck,name)
 q=parity(ROOT/'t0_band',ROOT/'t0_CSR');p.write(ROOT/'T0_PARITY_REPORT.json',q);p.need(q['screen_pass'],'T0_BAND_CSR_PARITY')
 complete_t0_seed(results)

def complete_t0_seed(results=None):
 p.check('B');source=p.EV/'R6_THERMO_G4_CONTROLLED_TRANSPORT_NEW01/INITIAL_CHECKPOINT.json';s=g4.unseal(source);deck=ROOT/'t0_deck'
 if results is None:
  results={name:(p.read(ROOT/('t0_'+name)/'MECHANICS_REPORT.json'),ROOT/('t0_'+name)/'native/C11B_FINAL_STATE.npz') for name in PROVIDERS}
  for name,(r,state) in results.items():p.need(r['screen_pass'] and p.read(state.parent/'RUN_EXIT.json')['exit_code']==0,'REUSED_T0_NATIVE_GATE')
 q=p.read(ROOT/'T0_PARITY_REPORT.json');p.need(q['screen_pass'],'REUSED_T0_PARITY')
 metadata={'seed_elapsed_years':0,'seed_kind':'UNEVOLVED_GEOMETRY_THERMAL_CORRECTED_MECHANICS','metric':'FB2_slopey_divided_by_sinA','predictor_in_accepted_ledger':False,'mask_sha256':p.sha(c10.OUT/'controlled.bcs'),'complete_fields':CON['checkpoint_fields'],'clock_years':0,'expected_clock_years':0};source_and_seed_gate(metadata)
 for name in PROVIDERS:
  cp=ROOT/('checkpoint_t0_'+name);cp.mkdir()
  for f in (*g7.DECK,'regional.in',g11.SIDE):shutil.copy2(deck/f,cp/f)
  shutil.copy2(c10.OUT/'regional.feg',cp/'original.feg');shutil.copy2(c10.OUT/'regional_PRE.dat',cp/'original_PRE.dat');shutil.copy2(c10.OUT/'COMPLETE_CANDIDATE_INPUT_PACKAGE.json',cp/'package.json');shutil.copy2(results[name][1],cp/'mechanical.npz')
  v=g8.velocity(s,(deck/'regional.feg').read_text(),np.load(results[name][1]));fresh=dict(s,frozen_canonical_velocity_m_s=v.tolist())
  with np.load(results[name][1]) as m:fresh['native_mean_horizontal_divergence_s_inv']=(np.sum(np.sum(m['strain_rate'][:,:,:2],axis=2)*m['quadrature_area'],axis=1)/np.sum(m['quadrature_area'],axis=1)).tolist()
  p.write(cp/'initial.json',g4.seal(fresh));p.write(cp/'geometry.json',g4.seal(fresh))
  with np.load(p.EV/'R6_THERMO_G5_COLUMN_HEAT_NEW01/columns_64.npz') as f:
   fields={k:f[k] for k in ['mass_kg','initial_energy_J','heat_capacity_J_K','initial_temperature_K','element_parent_ids','parcel_node_local_ids']};fields.update(two_half_energy_increment_J=np.zeros_like(f['initial_energy_J']),two_half_temperature_K=f['initial_temperature_K'].copy());np.savez(cp/'thermal.npz',**fields)
  pin=g11.seal(cp,0.,{'provider':name,'G15R_corrected_T0':True,'source_unevolved_geometry_sha256':p.sha(source),'no_legacy_velocity_admitted':True});g11.load(cp,pin);p.write(ROOT/('T0_CHECKPOINT_'+name+'.json'),{'path':str(cp),'pin':pin,'metadata':metadata,'original_G4_mechanical_metadata_replaced_with_corrected_T0':True})
 p.write(ROOT/'T0_GATE.json',{'screen_pass':True,'parity':q,'zero_trajectory_advance_before_this_gate':True,'fresh_corrected_native_regional_solves':2,'adapter_negative_gate_required_before_trajectory':True,**p.SCOPE});print('G15R_T0_GATE_PASS',flush=True)

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--worker-only',choices=['band','CSR']);ap.add_argument('--native-child',choices=['band','CSR']);ap.add_argument('--work',type=Path);ap.add_argument('--exe',type=Path);ap.add_argument('--complete-t0',action='store_true');args=ap.parse_args()
 if args.worker_only:
  if args.worker_only=='CSR':g17.read_sparse=g18.read_sparse
  sys.exit(g17.worker(args.work))
 elif args.native_child:sys.exit(native_child(args.work,args.native_child,args.exe))
 else:
  try:complete_t0_seed() if args.complete_t0 else t0()
  except Exception as e:
   i=1
   while (ROOT/f'T0_GATE_FAILURE_NEW{i:02d}.json').exists():i+=1
   p.write(ROOT/f'T0_GATE_FAILURE_NEW{i:02d}.json',{'screen_pass':False,'error':repr(e),'traceback':traceback.format_exc(),**p.SCOPE});raise
