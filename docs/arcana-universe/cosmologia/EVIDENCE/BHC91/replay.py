from pathlib import Path
import subprocess,sys
here=Path(__file__).parent.resolve()
def run(path,script):subprocess.run([sys.executable,script+'.py'],cwd=path,check=True)
if __name__=='__main__':
 for script in ('spectrum','compact','pulse'):run(here,script)
 if '--full' in sys.argv:
  run(here.parent/'BHC88','runs')
  run(here,'collapse')
 run(here,'verify')
