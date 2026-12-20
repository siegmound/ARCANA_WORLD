"""Remove only the two regenerable R46 pilots after validation."""
from comparator import *
from inventory import processes
from optimizer import lines as data
def main():
 assert __debug__ and len(data('comparison'))==len(data('materialization'))==44 and len(data('parity'))==56
 p=read(W/'pivots.json')
 assert all(sha(W/'pivots'/k)==v for k,v in p['files'].items())
 assert (W/'compression.json').exists() and (W/'closures.json').exists() and (W/'reference_closures.json').exists()
 d=DEST.resolve();x=FILE.resolve()
 assert d==W.resolve().parent/'comparison' and x==W.resolve().parent/'pilot.sqlite'
 assert not any(Path(f).is_relative_to(d) or Path(f)==x for t in processes().values() for f in t['paths'])
 expected={'writer.lock','catalog.sqlite','manifests'}|{'manifests/'+k+'.json' for row in data('comparison') for k in row['refs'].values()}
 assert {str(f.relative_to(d)) for f in d.rglob('*')}==expected
 assert x.stat().st_size==read(W/'cas.json')['bytes']
 files=[x,*sorted(d.rglob('*'),reverse=True),d]
 assert all(not f.is_symlink() and (f.is_dir() or f.stat().st_nlink==1) for f in files)
 receipt={str(f.relative_to(d.parent)):dict(blocks=f.stat().st_blocks,sha=sha(f) if f.is_file() else None) for f in files}
 save('drop_scratch.json',dict(total=sum(v['blocks']*512 for v in receipt.values()),files=receipt))
 for f in files:
  if f.is_file():f.unlink()
  else:f.rmdir()
if __name__=='__main__':main()
