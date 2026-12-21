from pathlib import Path
import sys,subprocess
here=Path(__file__).parent.resolve()
base=here.parent/'BHC86'
if not base.exists():base=here.parent/'v86'
def run(folder,*args):subprocess.run([sys.executable,*args],cwd=folder,check=True)
if __name__=='__main__':
 if '--full' in sys.argv:
  run(base,'runs.py')
  run(here,'flow.py')
 run(here,'control.py')
 run(here,'plot.py')
