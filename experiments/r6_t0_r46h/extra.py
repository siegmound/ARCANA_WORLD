from inventory import *
from arcana_g47_archive import verify,sha
def g47():
 d=BASE/'ARCANA_G47_DELIVERY_NEW02'; a=d/'G47_G15R_T0_FULL_EVIDENCE.tar.zst'
 assert sha(a)=='d91c40a3e982dd643a1dbd14a5d05bdb8ce75f60885db04a26848595e62c3bdb'
 src=d/'LOCAL_EXTRACTED_FULL';keep=d/'FRESH_REMOTE_EXTRACTED_NEW01'
 candidates=[]
 for pin in read(d/'LOCAL_EXTRACTED_INVENTORIES.json')['roots']:
  root=pin['root'];p=src/root
  if any(x.is_symlink() for x in p.rglob('*')):continue
  assert verify(p)==verify(keep/root)==pin
  candidates.append(dict(path=str(p),source=str(keep/root),archive=str(a),pin=pin,files=pin['files'],recovery=f'cp -a -- {keep/root} {p}',reason='exact G47 local vs remote extraction'))
  print('G47',root,flush=True)
 put('proof-G47.json',dict(plan=candidates))
def r45():
 d=BASE/'ARCANA_R45C';r=read('experiments/r6_t0_r45c/receipt.json')
 for k in ['fair','github']:
  a=r['archives'][k]
  assert sha(d/('r45c-'+k+'.tar.zst'))==a['archive_sha256']
  assert verify(d/(k+'-restore')/r['campaign'])['manifest_sha256']==a['manifest_sha256']
 for name,h in r['cleanup_metrics']['receipts'].items():assert sha(d/'work'/name)==h
 print('R45C PASS',flush=True)
if __name__=='__main__':r45();g47()
