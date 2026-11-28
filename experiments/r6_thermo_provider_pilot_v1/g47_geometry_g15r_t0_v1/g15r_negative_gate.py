"""Real adapter admission predicates before any regional advance."""
import sys,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]));import arcana_g47_program as p
sys.path.insert(0,str(p.CODE));import g15r_adapter as a

def main():
 p.check('B');p.need(p.read(a.ROOT/'T0_GATE.json')['screen_pass'],'T0_REQUIRED');base=p.read(a.ROOT/'T0_CHECKPOINT_band.json')['metadata'];a.source_and_seed_gate(base);q=p.read(a.ROOT/'T0_PARITY_REPORT.json');a.enforce_parity(q);rows=[]
 changes=[('legacy112_seed','seed_elapsed_years',112,'CONTAMINATED_LEGACY_SEED'),('wrong_metric','metric','old_metric','WRONG_FB2_METRIC'),('predictor_double_count','predictor_in_accepted_ledger',True,'PREDICTOR_DOUBLE_COUNT'),('dropped_mask','mask_sha256','0'*64,'D12_OR_BOUNDARY_MASK_DROPPED'),('missing_checkpoint_field','complete_fields',base['complete_fields'][:-1],'RESTART_FIELDS_MISSING'),('inconsistent_clock','clock_years',1,'RESTART_CLOCK_MISMATCH')]
 for name,key,value,error in changes:
  d=copy.deepcopy(base);d[key]=value
  try:a.source_and_seed_gate(d);passed=False;actual=None
  except RuntimeError as e:actual=str(e);passed=error in actual
  rows.append({'name':name,'production_gate':error,'screen_pass':passed,'actual':actual})
 d=copy.deepcopy(q);d['assembly'][0]['A']=1e-6
 try:a.enforce_parity(d);passed=False
 except RuntimeError as e:passed='CSR_BAND_MISMATCH' in str(e)
 rows.append({'name':'CSR_band_mismatch','screen_pass':passed,'production_gate':'enforce_parity on real T0 report with injected assembly mismatch'})
 p.need(all(x['screen_pass'] for x in rows),'ADAPTER_NEGATIVE_GATE');p.write(a.ROOT/'ADAPTER_NEGATIVE_GATE.json',{'screen_pass':True,'tests':rows,'actual_fresh_T0_metadata_and_parity_used':True,'new_native_solves':0,'zero_time_advance':True,**p.SCOPE});print('G15R_ADAPTER_NEGATIVES_PASS',len(rows),flush=True)
if __name__=='__main__':main()
