import subprocess,sys
from pathlib import Path
here=Path(__file__).resolve().parent
def run(path,name):
 subprocess.run([sys.executable,name+'.py'],cwd=path,check=True)
if __name__=='__main__':
 run(here,'curved')
 if '--full' in sys.argv:
  run(here.parent/'BHC88','runs')
  run(here,'radial')
 run(here,'verify')
