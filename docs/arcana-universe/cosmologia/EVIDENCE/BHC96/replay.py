import subprocess,sys
from pathlib import Path
root=Path(__file__).parent.resolve()
def run(script,where=root):
 subprocess.run([sys.executable,script+'.py'],cwd=where,check=True)
if __name__=='__main__':
 if '--full' in sys.argv:
  run('runs',root.parent/'BHC88')
  run('runs94',root.parent/'BHC94')
  for s in ('coupled','diagnostics','shell','sphere','cross'):run(s)
 run('verify')
