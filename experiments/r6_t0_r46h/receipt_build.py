from inventory import W,read
from pathlib import Path
import json
from arcana_g47_archive import sha
home=W.parent;d=Path(__file__).parent
def load(name):return read(W/(name+'.json'))
def main():
 perf=load('performance')
 windows={}
 for m in ['nominal','lower_viscosity','upper_viscosity']:
  rows=[json.loads(l[6:]) for l in (home/'cold-window'/(m+'.log')).read_text().splitlines() if l.startswith('QUERY ')]
  assert len(rows)==2 and all(r['authority']=='REPLAY_VERIFIED' and r['interval']==[1,2] for r in rows)
  windows[m]=rows
 r=dict(campaign='R6_T0_P1R46H_20261220_NEW01',parent='b323cb9d20c35f38b947cc9394337ac5bbc9d58e',evidence_commit='d64138f99340baafb80f35ada63409494278009c',checkpoint=load('freeze')['checkpoint'],clock_s=1047434469304.6006,physical_advances=0,WORLD_HISTORY_advances=0,M01=0,CANON_R_G_SCOPE='PASS',T0_R_D='CLOSED_1_OF_8',production='NOT_AUTHORIZED',gates=dict(G0='PASS',GA='PARTIAL_SHARED_HOLDS',GB='PASS_SAME_ABI_NUMERIC',GC='NO_GAIN_NATIVE_DELTA',GD='PASS_RECORDED_SCHEDULE_PARTIAL_CONTROLLER',GE='PASS_MEASURED_COVERAGE',GF='CONDITIONAL_ONLY',GG='PASS_LOCAL_RESTORE'),cleanup=load('cleanup_summary'),campaign_clean=load('custody_clean')['campaign'],tree_clean=load('custody_clean')['allocated_unique'],storage={k:v for k,v in load('compression').items() if k!='column_probe'},tests=load('test_summary'),performance=perf,cold_restore=windows,archives={k:read(home/(k+'-receipt.json')) for k in ['fair','github']},published_inventory={k:sha(W/k) for k in (d/'public.txt').read_text().splitlines()},limits=dict(wall_s=14400,RAM_B=500000000000,campaign_B=500000000000),open_issues=['shared and unclassified legacy holdings','no rejection rerun','raw custody required','210 Ma over budget','physical continuation requires new authority'])
 (d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':main()
