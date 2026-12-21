import subprocess,sys
from pathlib import Path
p=Path(__file__).parent.resolve()
def run(script,where=p):
 subprocess.run([sys.executable,script+'.py'],cwd=where,check=True)
if __name__=='__main__':
 if '--full' in sys.argv:
  run('runs',p.parent/'BHC88')
 if '--full' in sys.argv or '--metrics' in sys.argv:
  for s in ('horizon','birth','fold','energy','tube','closed'):run(s)
 run('verify')
