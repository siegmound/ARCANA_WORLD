from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parent
def run(path,script):
 subprocess.run([sys.executable,script+'.py'],cwd=path,check=True)
if __name__=='__main__':
 if '--full' in sys.argv:
  run(root.parent/'BHC88','runs')
  for script in ('runs94','fine','core'):run(root,script)
 subprocess.run([sys.executable,'rays.py']+(['--raw'] if '--full' in sys.argv else []),cwd=root,check=True)
 for script in ('deviation','verify'):run(root,script)
