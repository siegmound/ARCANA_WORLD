"""Read-only audit of actual corrected regional trajectory and failed trials."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parents[1]));import arcana_g47_program as p
sys.path.insert(0,str(p.CODE));import g15r_adapter as a
ROOT=p.ROOTS['B']

def main(attempt='NEW02'):
 p.check('B');trajectory=p.read(ROOT/('TRAJECTORY_REPORT_'+attempt+'.json'));native=list((ROOT/'NATIVE_SOLVE_LEDGER').glob('*.json'));p.need(len(native)<=288,'NATIVE_SOLVE_BUDGET');p.need(trajectory['accepted_regional_experimental_years']<=162,'TIME_BUDGET')
 with np.load(p.EV/'R6_THERMO_G5_COLUMN_HEAT_NEW01/columns_64.npz') as src:
  for provider in a.PROVIDERS:
   cp=ROOT/('checkpoint_t0_'+provider)
   with np.load(cp/'thermal.npz') as seed:
    for k in a.CON['seed']['thermal_initial_arrays']:p.need(np.array_equal(src[k],seed[k]),'INITIAL_ARRAY_CHANGED:'+k)
    p.need(np.array_equal(seed['two_half_temperature_K'],src['initial_temperature_K']) and np.count_nonzero(seed['two_half_energy_increment_J'])==0,'EVOLVED_INITIAL_THERMAL_STATE')
   p.need(a.g4.unseal(cp/'geometry.json')['elapsed_years']==0,'EVOLVED_INITIAL_GEOMETRY')
 mechanics=[]
 for f in sorted(ROOT.rglob('MECHANICS_REPORT.json')):
  d=p.read(f);w=f.parent/'native';provider=d['provider'];p.need(d['screen_pass'],'NATIVE_MECHANICAL_GATE')
  for name in ['controlled.bcs','runtime.control','regional_reporting_plates.dat']:p.need(p.sha(w/name)==p.sha(ROOT/'t0_deck'/name),'MASK_OR_RUNTIME_CHANGED:'+name)
  p.need(p.sha(w/'regional.in')==p.sha(ROOT/'t0_deck/regional.in'),'NATIVE_CONTROL_CHANGED')
  mechanics.append({'path':str(f.relative_to(ROOT)),'provider':provider,'iterations':len(d['iterations']),'free_residual':d['final_free_relative_residual'],'weak_force_relative':d['force_balance_weak_form_relative_defect'],'weak_torque_relative':d['torque_balance_weak_form_relative_defect'],'work_balance_relative':d['work_balance_relative_defect'],'relative_stress_power_W':d['quadrature_power_W'],'stress_refresh_relative':d['stress_refresh_relative_max_component'],'native_convergence':d['native_convergence']})
 checkpoint_count=0;step_gates=[];feedback=[]
 for f in sorted((ROOT/('TRAJECTORY_'+attempt)).rglob('checkpoint_endpoint/MANIFEST.json')):
  a.admit_checkpoint(f.parent,p.sha(f),'band' if '/band/' in str(f) else 'CSR');checkpoint_count+=1
 for f in sorted((ROOT/('TRAJECTORY_'+attempt)).rglob('STEP_REPORT.json')):
  d=p.read(f);step_gates.append({'path':str(f.relative_to(ROOT)),'screen_pass':d['screen_pass'],'reason':d.get('reason'),'years':d['years'],'start_year':d['start_year'],'predictor':d.get('predictor'),'corrector':d.get('corrector'),'energy_ledger':d.get('energy_ledger')})
  if 'midpoint_velocity_max_change_m_s' in d:feedback.append({'path':str(f.relative_to(ROOT)),'midpoint_velocity_change_m_s':d['midpoint_velocity_max_change_m_s'],'predictor_projection':d.get('predictor_projection'),'corrector_projection':d.get('corrector_projection')})
 index=p.read(ROOT/('ACCEPTED_REGIONAL_CHECKPOINT_INDEX_'+attempt+'.json'))
 for provider,rows in index['providers'].items():
  prev=-1.
  for row in rows:
   cp=Path(row['path']);p.need(p.sha(cp/'package.json')==p.sha(a.c10.OUT/'COMPLETE_CANDIDATE_INPUT_PACKAGE.json'),'SOURCE_MASK_OR_PACKAGE_CHANGED');st=a.admit_checkpoint(cp,row['pin'],provider);p.need(st[1]['elapsed_years']==row['regional_years'] and prev<row['regional_years']<st[1]['event_horizon_year'],'ACCEPTED_EVENT_OR_CLOCK');prev=row['regional_years'];p.need(p.sha(Path(row['companion']))==row['companion_sha256'],'COMPANION_DRIFT')
   with np.load(cp/'thermal.npz') as state,np.load(ROOT/('checkpoint_t0_'+provider)/'thermal.npz') as seed:
    for k in a.CON['seed']['thermal_initial_arrays']:p.need(np.array_equal(seed[k],state[k]),'ACCEPTED_STOCK_CHANGED')
 import g15r_trajectory as controller
 parity=[]
 left=index['providers']['band'];right=index['providers']['CSR'];p.need(len(left)==len(right),'ACCEPTED_MATCHED_INVENTORY')
 for l,r in zip(left,right):
  row=controller.compare_checkpoints(Path(l['path']),Path(r['path']),1e-10);p.need(row['screen_pass'],'FINAL_TRUE_RELATIVE_PARITY');parity.append(row)
 full_matrix_parity=[]
 pair=a.parity(ROOT/'t0_band',ROOT/'t0_CSR');a.enforce_parity(pair);full_matrix_parity.append({'pair':'T0','result':pair})
 for file in sorted(ROOT.glob('SAME_STATE_PARITY_'+attempt+'/*/SAME_STATE_PARITY.json')):
  old=p.read(file)
  if old.get('exact_native_input_reused'):
   right=Path(old['existing_CSR_work']);base=Path(str(right).replace('/CSR/','/band/'))
  else:
   right=file.parent
   # Locate the deck bound by the actual supervised native work's original controls.
   if old.get('band_source_work'):base=Path(old['band_source_work'])
   else:
    # Earlier loaded coordinator did not record the direct source pointer.
    # Bind solely by all exact native input hashes, never by response values.
    candidates=[]
    for attempt_dir in [ROOT/'TRAJECTORY_NEW02',ROOT/('TRAJECTORY_'+attempt)]:
     for deck in attempt_dir.glob('**/band/baseline/half_*/corrector_deck'):
      if all(p.sha(deck/n)==pins['band'] for n,pins in old['all_native_input_hashes'].items()):candidates.append(deck.parent/'corrector_mechanics')
    p.need(bool(candidates),'NO_EXACT_INPUT_SOURCE_FOR_RETAINED_PARITY');base=sorted(candidates)[0]
    for candidate in candidates:a.enforce_parity(a.parity(candidate,right))
  pair=a.parity(base,right);a.enforce_parity(pair);full_matrix_parity.append({'pair':str(file.relative_to(ROOT)),'result':pair})
 report={'screen_pass':True,'scope':'input/lineage/conservation diagnostic audit, NOT override of trajectory qualification','trajectory_verdict':trajectory['status'],'accepted_regional_years':trajectory['accepted_regional_experimental_years'],'native_regional_solves_reserved':len(native),'complete_generated_checkpoints_verified':checkpoint_count,'fresh_T0_array_identity_verified':True,'D12_boundary_mask_runtime_and_reporting_identity_verified':True,'event_horizons_preserved_in_accepted_states':True,'all_pre_and_post_iteration_matrix_parity':full_matrix_parity,'independent_provider_true_relative_parity':parity,'mechanical_audits':mechanics,'thermal_geometry_step_gates':step_gates,'feedback_diagnostics':feedback,'relative_stress_power_is_not_thermodynamic_heat':True,'failed_trials_not_accepted':True,**p.SCOPE}
 p.write(ROOT/('REGIONAL_AUDIT_'+attempt+'.json'),report);print('G15R_INPUT_LINEAGE_AUDIT_PASS',len(mechanics),checkpoint_count,flush=True)
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else 'NEW02')
