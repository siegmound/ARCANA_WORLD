from pathlib import Path
import subprocess,sys
here=Path(__file__).parent.resolve()
def run(path,script):subprocess.run([sys.executable,script+'.py'],cwd=path,check=True)
if __name__=='__main__':
 if '--full' in sys.argv:
  run(here.parent/'BHC88','runs')
  for script in ('stress','force','thin','cross'):run(here,script)
 run(here,'verify')
