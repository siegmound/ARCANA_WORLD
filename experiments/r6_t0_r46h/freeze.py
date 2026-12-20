from migrate import *
from inventory import put,read
import platform,hashlib
from arcana_g47_archive import sha
def freeze():
 assert __debug__
 fp80()
 cat=read(F/'catalog.json')
 assert len(cat)==149 and cat[-1]['checkpoint']==R['final_checkpoint'] and all(a['checkpoint']==b['parent_checkpoint'] for a,b in zip(cat,cat[1:]))
 assert len((W/'oracle.jsonl').read_text().splitlines())==132
 assert [len(R[x]) for x in ('accepted','rejected','events')]==[44,8,163]
 assert read(W/'replay-before.json')['verified_new_branch_states']==132
 put('abi_manifest.json',dict(arch=platform.machine(),python=sys.version,numpy=np.__version__,byteorder=sys.byteorder,mantissa=np.finfo(np.longdouble).nmant,slot=16,significant=10,blas=os.environ.get('OPENBLAS_NUM_THREADS'),kernel=sha(R42/'return_kernel.so'),extended=sha(F/'return_extended.so'),python_binary=sha(Path(sys.executable))))
 put('scope.json',dict(root='Arcana',holding=read(W/'custody_before.json')['campaign'],historical_scan='same device, no symlink traversal, inode union',excluded=['other projects','shared tools','unresolved external targets'],production=False,authoritative=R['final_checkpoint'],plan=read(W/'resource_plan.json')))
 put('dependency_graph.json',read(W/'dependencies.json'))
 put('freeze.json',dict(oracle=sha(W/'oracle.jsonl'),catalog=sha(F/'catalog.json'),schedule=sha(ROOT/'result.json'),abi=sha(W/'abi_manifest.json'),contract=sha(Path(__file__).with_name('RESTART_MINIMUM_CONTRACT.md')),replay=sha(Path(__file__).with_name('replay_window.py')),contracts={p.name:sha(p) for p in F.glob('launch_contract*.json')},checkpoint=R['final_checkpoint'],physical_advances=0))
if __name__=='__main__':freeze()
