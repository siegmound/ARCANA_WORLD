"""Conditional matched G15-R trajectories; fixed limits, native parity, no WORLD_HISTORY."""
import argparse,json,os,subprocess,sys,traceback
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parents[1]));import arcana_g47_program as p
sys.path.insert(0,str(p.CODE));import g15r_adapter as a
from g15r_adapter import g15,g11,g14,g8,g7
ROOT=p.ROOTS['B'];DETAIL_PIN='c17306a2050fdf004ef6eb92db7f88d2208244f917d2e28b96f05bfd3e72cf8c'
SUPPLEMENT_PINS={'same_state_reuse_contract.json': '5d5cbb4e6df21b050ab2a4f3499817edf80df9200639c7ebd7a9564b5ed88081', 'checkpoint_adjudication_contract.json': '8c4b4d42fef92a6f0eb32b5171c46a11d54c0d28cc153593ed9f5a205cdb6c8c', 'parallel_branches_contract.json': '0656daa820d35ff9b50aa94f352a909789533bda552c1744e86444727f7812ad'}

def gates():
 for name,pin in SUPPLEMENT_PINS.items():p.need(p.sha(p.CODE/name)==pin and p.sha(ROOT/name)==pin,'FROZEN_SUPPLEMENT_DRIFT:'+name)
 p.check('B');p.need(p.sha(p.CODE/'g15r_trajectory_details_contract.json')==DETAIL_PIN and p.sha(ROOT/'g15r_trajectory_details_contract.json')==DETAIL_PIN,'TRAJECTORY_CONTRACT_DRIFT');p.need(p.read(ROOT/'T0_GATE.json')['screen_pass'] and p.read(ROOT/'ADAPTER_NEGATIVE_GATE.json')['screen_pass'],'T0_AND_NEGATIVES_REQUIRED')

def configure(provider):
 g15.MAX_SOLVES=288
 def correct(folder,deck,cp,vals,rows,*ignored):return a.mechanics(folder,deck,provider)
 g11.mechanical=correct

def step(folder,cp,pin,years,steps,provider):
 a.admit_checkpoint(cp,pin,provider);configure(provider);return g15.step(folder,cp,pin,years,steps,None,None,None,None,None,None,{'native_solves_attempted':0})

def trial(folder,cp,pin,years,factor,provider):
 folder.mkdir();start=g11.load(cp,pin);current=cp;curpin=pin;rows=[];result={'screen_pass':False,'provider':provider,'years':years,'factor':factor,'start_year':start[1]['elapsed_years']}
 cached=parallel_chains(folder,cp,pin,years,factor,provider) if os.environ.get('ARCANA_G15R_PARALLEL_BRANCHES')=='1' else None
 for label,source,sourcepin,dt,n in [('coarse',cp,pin,years,8*factor),('half_1',cp,pin,years/2,4*factor),('half_2',None,None,years/2,4*factor)]:
  if label=='half_2':source,sourcepin=current,curpin
  if cached is None:row,end,endpin=step(folder/label,source,sourcepin,dt,n,provider)
  else:
   entry=cached[label];row=entry['row'];end=Path(entry['checkpoint']) if entry['checkpoint'] else None;endpin=entry['pin']
  result[label]=row
  if not row['screen_pass']:result['reason']=label+':'+row['reason'];p.write(folder/'TRIAL_REPORT.json',result);return result
  if label=='coarse':coarse,coarsepin=end,endpin
  else:current,curpin=end,endpin;rows.append(row)
 comparison=g11.compare(start,g11.load(coarse,coarsepin),g11.load(current,curpin));fields=g11.field_compare(cp,coarse,current);ledger=g15.ledger(start,g11.load(current,curpin),rows)
 result.update(comparison=comparison,mechanical_fields=fields,energy_ledger=ledger,accepted_checkpoint=str(current),accepted_pin=curpin,accepted_year=start[1]['elapsed_years']+years,half_checkpoints=[{'path':str(folder/('half_'+str(i))/'checkpoint_endpoint'),'pin':result['half_'+str(i)]['checkpoint_sha256']} for i in [1,2]])
 result['screen_pass']=bool(comparison['screen_pass'] and ledger['screen_pass'] and all(r['screen_pass'] for r in fields.values()));result['reason']=None if result['screen_pass'] else 'COUPLING_REFINEMENT';p.write(folder/'TRIAL_REPORT.json',result);return result

def parallel_chains(folder,cp,pin,years,factor,provider):
 contract=p.CODE/'parallel_branches_contract.json';p.need(p.sha(contract)==p.sha(ROOT/contract.name),'PARALLEL_SCHEDULE_DRIFT');allocation=p.read(contract)[provider];jobs=[]
 for branch,cpu in [('coarse',allocation['coarse_cpu']),('halves',allocation['halves_cpu'])]:
  spec={'branch':branch,'folder':str(folder),'checkpoint':str(cp),'pin':pin,'years':years,'factor':factor,'provider':provider,'cpu':cpu};path=folder/(branch+'_chain_spec.json');p.write(path,spec);env=os.environ.copy();env['ARCANA_G15R_JOB_CPU']=str(cpu)
  so=(folder/(branch+'_chain.stdout')).open('x');se=(folder/(branch+'_chain.stderr')).open('x');job=subprocess.Popen(['/usr/bin/taskset','-c',str(cpu),sys.executable,str(Path(__file__).resolve()),'--chain-spec',str(path)],env=env,stdout=so,stderr=se);jobs.append((branch,job,so,se))
 entries={};failures=[]
 for branch,job,so,se in jobs:
  rc=job.wait();so.close();se.close();path=folder/(branch+'_chain_result.json')
  if rc!=0 or not path.exists():failures.append({'branch':branch,'exit_code':rc})
  else:entries.update(p.read(path))
 p.need(not failures,'INDEPENDENT_CHAIN_PROCESS:'+str(failures));return entries

def chain(spec):
 gates();folder=Path(spec['folder']);cp=Path(spec['checkpoint']);pin=spec['pin'];provider=spec['provider'];years=spec['years'];factor=spec['factor'];rows={}
 stages=[('coarse',years,8*factor)] if spec['branch']=='coarse' else [('half_1',years/2,4*factor),('half_2',years/2,4*factor)]
 for label,dt,n in stages:
  row,end,endpin=step(folder/label,cp,pin,dt,n,provider);rows[label]={'row':row,'checkpoint':str(end) if end else None,'pin':endpin}
  if not row['screen_pass']:break
  cp,pin=end,endpin
 p.write(folder/(spec['branch']+'_chain_result.json'),rows)

def provider_trial(spec):
 gates();folder=Path(spec['folder']);folder.mkdir();cp=Path(spec['checkpoint']);pin=spec['pin'];provider=spec['provider'];result={'screen_pass':False,'spec':spec}
 try:
  base=trial(folder/'baseline',cp,pin,spec['years'],1,provider);result['baseline']=base
  if not base['screen_pass']:result['reason']='BASELINE:'+str(base.get('reason'))
  else:
   fine=trial(folder/'doubled',cp,pin,spec['years'],2,provider);result['doubled']=fine
   if fine['screen_pass']:
    cmp=g11.compare(g11.load(cp,pin),g11.load(Path(base['accepted_checkpoint']),base['accepted_pin']),g11.load(Path(fine['accepted_checkpoint']),fine['accepted_pin']));fields=g11.field_compare(cp,Path(base['accepted_checkpoint']),Path(fine['accepted_checkpoint']));result.update(double_resolution=cmp,double_fields=fields,screen_pass=bool(cmp['screen_pass'] and all(v['screen_pass'] for v in fields.values())),accepted_checkpoint=base['accepted_checkpoint'],accepted_pin=base['accepted_pin'],accepted_year=base['accepted_year'])
   if not result['screen_pass']:result['reason']='DOUBLED_RESOLUTION_REFINEMENT'
 except Exception as e:result.update(reason=repr(e),traceback=traceback.format_exc())
 p.write(folder/'PROVIDER_TRIAL_REPORT.json',result);return result

def companion(cp,pin,provider,accepted):
 st=g11.load(cp,pin);source=p.read(cp/'MANIFEST.json');payload={'checkpoint':str(cp),'checkpoint_manifest_sha256':pin,'regional_clock_years':st[1]['elapsed_years'],'provider':provider,'metric':'FB2_slopey_divided_by_sinA','source_and_ABI':p.read(ROOT/'providers'/provider/'BUILD_IDENTITY.json'),'accepted':accepted,'predictor':False,'pressure_reference':'relative vertically integrated normal traction from original PRE/runtime; no absolute EOS admitted','field_bindings':{'geometry':'geometry.json','mass_heat_capacity_temperature_energy':'thermal.npz','velocity_stress_relative_dissipation':'mechanical.npz:velocity,strain_rate,tau_relative,quadrature_area; relative power recomputable, not asserted thermodynamic heating','boundary_contact_masks':'controlled.bcs,regional.feg,regional_reporting_plates.dat + initial source parent IDs','frame_gauge':'package.json:frame and original kinematically controlled perimeter','clock_lineage':'MANIFEST.json,geometry.json','source_law':'initial.json,original_PRE.dat,regional_PRE.dat,runtime.control,regional.in,thermal sidecar'},'complete_checkpoint_file_hashes':source['files'],**p.SCOPE};out=ROOT/'CHECKPOINT_COMPANIONS';out.mkdir(exist_ok=True);name=__import__('hashlib').sha256(str(cp).encode()).hexdigest()+'.json';p.need(p.read(out/name)==payload,'COMPANION_REUSE_DRIFT') if (out/name).exists() else p.write(out/name,payload);return {'path':str(cp),'pin':pin,'companion':str(out/name),'companion_sha256':p.sha(out/name),'regional_years':st[1]['elapsed_years']}

def compare_checkpoints(left,right,limit,scope="independent_provider"):
 lm=p.read(left/'MANIFEST.json');rm=p.read(right/'MANIFEST.json');p.need(lm['elapsed_years']==rm['elapsed_years'],'MATCHED_CLOCK');fields={}
 for filename in ['thermal.npz','mechanical.npz']:
  with np.load(left/filename) as x,np.load(right/filename) as y:
   p.need(set(x.files)==set(y.files),'RESTART_FIELD_INVENTORY')
   for key in x.files:
    p.need(x[key].shape==y[key].shape,'RESTART_SHAPE');fields[filename+':'+key]=a.g30.rel(y[key],x[key])
 z=g11.g4.unseal(left/'geometry.json');w=g11.g4.unseal(right/'geometry.json');distance=g11.distance(z,w)
 # free_residual is roundoff-level solver error, not a prognostic state field.
 # Compare physical fields and assemblies against their original independent
 # tolerances; require each native backward-error/work gate independently.
 selected={k:v for k,v in fields.items() if scope=='same_provider_restart' or k!='mechanical.npz:free_residual'}
 assembly={k:v for k,v in selected.items() if k in ['mechanical.npz:'+n for n in ['A_pre','A_post','b_pre','b_post']]}
 passed=max(selected.values())<=limit and distance<=1e-5
 if scope=='independent_provider':passed=passed and max(assembly.values())<=1e-12
 return {'screen_pass':bool(passed),'fields_relative':selected,'all_numeric_diagnostics_relative':fields,'residual_diagnostic_not_physical_field':scope=='independent_provider','scope':scope,'position_m':distance,'limit':limit,'clock_years':lm['elapsed_years']}

def main(attempt,reuse_first=None):
 gates();directory=ROOT/('TRAJECTORY_'+attempt);directory.mkdir();current={name:p.read(ROOT/('T0_CHECKPOINT_'+name+'.json')) for name in a.PROVIDERS};history={name:[companion(Path(row['path']),row['pin'],name,True)] for name,row in current.items()};attempts=[];regional_year=0.;restart_specs=[];failure=None
 def paired(dt,label):
  out=directory/label;out.mkdir();jobs=[];specs={}
  for provider,cpu in [('band',60),('CSR',61)]:
   if reuse_first is not None and label==f'macro_01_{attempt}':
    retained=p.read(reuse_first/provider/'PROVIDER_TRIAL_REPORT.json');spec=retained['spec']
    p.need(retained['screen_pass'] and spec['years']==dt==1. and spec['pin']==current[provider]['pin'] and spec['checkpoint']==current[provider]['path'],'REUSE_TRIAL_BINDING')
    for cp in retained['baseline']['half_checkpoints']:g11.load(Path(cp['path']),cp['pin'])
    specs[provider]=spec;p.write(out/(provider+'_REUSED_TRIAL.json'),{'report':str(reuse_first/provider/'PROVIDER_TRIAL_REPORT.json'),'sha256':p.sha(reuse_first/provider/'PROVIDER_TRIAL_REPORT.json'),'original_numeric_source_and_inputs_unchanged':True});continue
   spec={'provider':provider,'checkpoint':current[provider]['path'],'pin':current[provider]['pin'],'years':dt,'folder':str(out/provider)};specs[provider]=spec;p.write(out/(provider+'_spec.json'),spec)
   so=(out/(provider+'.stdout')).open('x');se=(out/(provider+'.stderr')).open('x');proc=subprocess.Popen(['/usr/bin/taskset','-c',str(cpu),sys.executable,str(Path(__file__).resolve()),'--trial',str(out/(provider+'_spec.json'))],stdout=so,stderr=se);jobs.append((provider,proc,so,se))
  reports={provider:p.read(reuse_first/provider/'PROVIDER_TRIAL_REPORT.json') for provider in a.PROVIDERS} if reuse_first is not None and label==f'macro_01_{attempt}' else {}
  for provider,proc,so,se in jobs:
   rc=proc.wait();so.close();se.close();path=out/provider/'PROVIDER_TRIAL_REPORT.json';reports[provider]=p.read(path) if path.exists() else {'screen_pass':False,'reason':'PROVIDER_PROCESS_FAILED','exit_code':rc}
  passed=all(v['screen_pass'] for v in reports.values());parities=[]
  if passed:
   for i in [1,2]:
    l=Path(reports['band']['baseline']['half_checkpoints'][i-1]['path']);r=Path(reports['CSR']['baseline']['half_checkpoints'][i-1]['path']);x=compare_checkpoints(l,r,1e-10);parities.append(x);passed=passed and x['screen_pass']
  p.write(out/'MATCHED_TRIAL.json',{'screen_pass':bool(passed),'providers':reports,'independent_trajectory_parity':parities});attempts.append({'label':label,'years':dt,'screen_pass':bool(passed),'start_year':regional_year});return passed,reports,specs
 try:
  for macro,dt in enumerate(a.CON['macrostep_years'],1):
   print('G15R_MACRO_BEGIN',macro,regional_year,dt,'native_so_far',len(list((ROOT/'NATIVE_SOLVE_LEDGER').glob('*.json'))),flush=True)
   ok,reports,specs=paired(dt,f'macro_{macro:02d}_{attempt}')
   segments=[(reports,specs)] if ok else []
   if not ok:
    print('G15R_COMMON_BACKOFF',macro,flush=True)
    for half in [1,2]:
     ok,r,s=paired(dt/2,f'macro_{macro:02d}_BACKOFF_half_{half}_{attempt}')
     if not ok:raise RuntimeError('ONE_BACKOFF_EXHAUSTED:'+str(macro))
     segments.append((r,s))
     # Accept first split so the second begins from the matching state; history populated below.
     if half==1:
      for name in current:current[name]={'path':r[name]['accepted_checkpoint'],'pin':r[name]['accepted_pin']}
   for results,inputs in segments:
    # Same-state assembly comparison on each accepted band half endpoint.
    for i in [1,2]:
     base=Path(results['band']['spec']['folder'])/'baseline'/('half_'+str(i));target=ROOT/('SAME_STATE_PARITY_'+attempt)/('macro'+str(macro)+'_'+str(len(history['band']))+'_'+str(i));target.parent.mkdir(exist_ok=True)
     right=Path(results['CSR']['spec']['folder'])/'baseline'/('half_'+str(i));names=p.read(p.CODE/'same_state_reuse_contract.json')['native_inputs'];hashes={n:{'band':p.sha(base/'corrector_deck'/n),'CSR':p.sha(right/'corrector_deck'/n)} for n in names};identical=all(v['band']==v['CSR'] for v in hashes.values())
     if identical:
      p.need(all((base/'corrector_deck'/n).read_bytes()==(right/'corrector_deck'/n).read_bytes() for n in names),'HASH_BYTE_IDENTITY');target.mkdir();cmp=a.parity(base/'corrector_mechanics',right/'corrector_mechanics');cmp.update(exact_native_input_reused=True,existing_CSR_work=str(right/'corrector_mechanics'),all_native_input_hashes=hashes)
     else:
      a.mechanics(target,base/'corrector_deck','CSR');cmp=a.parity(base/'corrector_mechanics',target);cmp.update(exact_native_input_reused=False,all_native_input_hashes=hashes)
     cmp['band_source_work']=str(base/'corrector_mechanics');a.enforce_parity(cmp);p.write(target/'SAME_STATE_PARITY.json',cmp)
    for name in current:
     for row in results[name]['baseline']['half_checkpoints']:history[name].append(companion(Path(row['path']),row['pin'],name,True))
     current[name]={'path':results[name]['accepted_checkpoint'],'pin':results[name]['accepted_pin']}
    if macro==2:restart_specs.extend([{'provider':name,'checkpoint':inputs[name]['checkpoint'],'pin':inputs[name]['pin'],'years':inputs[name]['years'],'reference':str(Path(results[name]['spec']['folder'])/'baseline/coarse/checkpoint_endpoint')} for name in current])
   regional_year=float(g11.load(Path(current['band']['path']),current['band']['pin'])[1]['elapsed_years']);p.need(regional_year<=162,'REGIONAL_TIME_CAP');print('G15R_ACCEPTED_NOMINAL',macro,regional_year,flush=True)
  p.need(regional_year==162,'REGIONAL_TARGET_NOT_REACHED')
  restart_results=[]
  for spec in restart_specs:
   provider=spec['provider'];out=ROOT/('REGIONAL_RESTART_'+attempt+'_'+provider);p.write(ROOT/('RESTART_SPEC_'+attempt+'_'+provider+'.json'),{**spec,'folder':str(out)})
   with (ROOT/('RESTART_'+attempt+'_'+provider+'.stdout')).open('x') as so,(ROOT/('RESTART_'+attempt+'_'+provider+'.stderr')).open('x') as se:rc=subprocess.run(['/usr/bin/taskset','-c','60' if provider=='band' else '61',sys.executable,str(Path(__file__).resolve()),'--restart-step',str(ROOT/('RESTART_SPEC_'+attempt+'_'+provider+'.json'))],stdout=so,stderr=se).returncode
   p.need(rc==0,'REGIONAL_RESTART_PROCESS');row=compare_checkpoints(Path(spec['reference']),out/'checkpoint_endpoint',1e-12,scope='same_provider_restart');p.need(row['screen_pass'],'REGIONAL_RESTART_PARITY');restart_results.append(row)
  status='G15_CORRECTED_REGIONAL_162YR_QUALIFICATION_PASS';qualified=True
 except Exception as e:status='G15_CORRECTED_REGIONAL_QUALIFICATION_BLOCKED';qualified=False;failure={'error':repr(e),'traceback':traceback.format_exc()};restart_results=[];print('G15R_RETAINED_BLOCK',repr(e),flush=True)
 # Actual accepted clock from history, even if stopped before reaching nominal endpoint.
 accepted_year=max(x['regional_years'] for x in history['band']);energies={}
 for name in current:
  first=g11.load(Path(history[name][0]['path']),history[name][0]['pin']);last=g11.load(Path(history[name][-1]['path']),history[name][-1]['pin']);energies[name]={'accepted_accumulated_energy_change_J':float((last[2]['two_half_energy_increment_J']-first[2]['two_half_energy_increment_J']).sum()),'predictor_counted':False,'accepted_clock_years':last[1]['elapsed_years']}
 p.write(ROOT/('ACCEPTED_REGIONAL_CHECKPOINT_INDEX_'+attempt+'.json'),{'providers':history,'not_WORLD_HISTORY':True,'predictor_states_excluded':True,**p.SCOPE});p.write(ROOT/('TRAJECTORY_REPORT_'+attempt+'.json'),{'status':status,'screen_pass':qualified,'accepted_regional_experimental_years':accepted_year,'native_regional_solves':len(list((ROOT/'NATIVE_SOLVE_LEDGER').glob('*.json'))),'native_budget':288,'attempts':attempts,'restart_results':restart_results,'accepted_energy_summary':energies,'failure':failure,'legacy_additional_time_advance_years':accepted_year,'legacy_flag_interpretation':'regional experimental elapsed time only; WORLD_HISTORY advance remains0; not a global physical run',**p.SCOPE});print('G15R_TRAJECTORY_COMPLETE',status,accepted_year,flush=True)

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--attempt',default='NEW03');ap.add_argument('--chain-spec',type=Path);ap.add_argument('--reuse-first-trials',type=Path);ap.add_argument('--trial',type=Path);ap.add_argument('--restart-step',type=Path);x=ap.parse_args()
 if x.chain_spec:chain(p.read(x.chain_spec))
 elif x.trial:provider_trial(p.read(x.trial))
 elif x.restart_step:
  spec=p.read(x.restart_step);gates();row,cp,pin=step(Path(spec['folder']),Path(spec['checkpoint']),spec['pin'],spec['years'],8,spec['provider']);p.need(row['screen_pass'],'RESTART_STEP_GATE')
 else:main(x.attempt,x.reuse_first_trials)
