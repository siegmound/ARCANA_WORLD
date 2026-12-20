"""Reconcile receipt boundaries and retain reference edges without changing tracked authority."""
from custody import *
import re
r44=roots[-1]
receipt=read(Path('experiments/r6_t0_r44/receipt.json'))
f=Path(os.environ['F'])
assert sha(f/'launch_contract_v7.json')==receipt['runtime_contract_sha256']
assert sha(f/'final_verification.json')==receipt['verification_sha256']
rows=read(f/'catalog.json')
assert len(rows)==len(set(r['checkpoint'] for r in rows))==149
assert rows[-1]['checkpoint']==receipt['final_checkpoint']
assert all(a['checkpoint']==b['parent_checkpoint'] and a['clock_s']<b['clock_s'] and len(b['modes'])==3 for a,b in zip(rows,rows[1:]))
r=read(f/'guard-transfer/result.json')
assert r['clock_s']==receipt['clock_s'] and len(r['events'])==163
print(r.keys())
assert len(r['rejected'])==8 and not r['WORLD_HISTORY_advances'] and not r['M01']
pinned=read(r44/'github-remote-restore'/f.name/'science_source_sha256.json')
for k,h in pinned.items():
 assert hashlib.sha256(subprocess.check_output(["git","show","541a281dfdfda3c02c8518921230e791a9adabfb:"+k])).hexdigest()==sha(f/"source_snapshot"/Path(k).name)==h
 assert sha(Path(k))==h or k in ("experiments/r6_t0_r44/receipt.json","experiments/r6_t0_r44/RESTORE.md")
graph={'R44': ['R43S causal_archive','R42 return_kernel.so','R40 continuation phase_reference/prestress_volume16','R44 return_extended.so','guard-transfer/history','SOURCE mesh','all contracts & events'],'R43S':['R42 chunks','R41 campaign','R40 physical_campaign'],'Viewer 4180':['R40/41/42 fresh FAIR','SOURCE','R42 checkout'],'Viewer 4182':['Viewer 4180 inputs','R43S causal_archive'],'git':['shared worktree metadata in ARCANA_WORLD_EVIDENCE','alternate ARCANA_WORLD objects and LFS','evidence remote branches'],'stage':['finished assembly only'],'conda arcana-r6-linux':['R44 and Viewer ABI','pytest','R43-S Python paths']}
write('dependencies.json',graph)
write('viewer.json',dict(scope='native parity 105 via two Viewers, R44 via separate provider',catalog_sha256=sha(f/'catalog.json'),manifest_sha256=sha(f/'viewer_delivery_manifest.json'),last=rows[-1],time_count=len(rows),history=receipt['history_id'],branch=receipt['branch_id'],clock_s=receipt['clock_s'],source_hashes=pinned))
pins={}
for stage in ('40','40_continuation','41','42','43s','44'):
 rec=read(Path(f'experiments/r6_t0_r{stage}/receipt.json'))
 d=next(x for x in roots if read(x/'fair-inventory.json')[0]['root']==rec['campaign'])
 for domain in ('fair','github'):
  pin=rec['archives'][domain]
  assert pin['archive_sha256']==read(d/(domain+'-pack.json'))['sha256']
  assert pin['manifest_sha256']==read(d/(domain+'-inventory.json'))[0]['manifest_sha256']
 pins[stage]=rec['archives']
write('pins.json',pins)
