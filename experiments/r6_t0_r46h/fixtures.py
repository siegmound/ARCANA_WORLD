from inventory import *
def fixtures():
 for n in range(27,40):
  d=BASE/f'ARCANA_R6_T0_R{n}_DELIVERY_NEW01'
  if not d.exists():continue
  for rel in ['pytest-restored','pytest-publication-remote','pytest-remote','pytest-bound','pytest','work/pytest-temp','work/pytest']:
   p=d/rel
   if not p.is_dir() or p.is_symlink():continue
   if not all(x.name.startswith('test_') and (not x.is_symlink() or x.resolve().parent==p) for x in p.iterdir()):continue
   if any(x.is_symlink() and not x.resolve().is_relative_to(p) for x in p.rglob('*')):continue
   if not (W/'regression-before.log').is_file() or '156 passed' not in (W/'regression-before.log').read_text():raise ValueError()
   yield dict(path=str(p),source='regression-before.log',pin=hashlib.sha256((W/'regression-before.log').read_bytes()).hexdigest(),recovery=f'bash ../ARCANA_R6_T0_R40_CONTINUATION_NEW01/work/regress.sh {p}',reason='rebuildable pytest fixtures, preserved regression result')
if __name__=='__main__':print(len(list(fixtures())))
