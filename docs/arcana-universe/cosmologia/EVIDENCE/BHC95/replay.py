from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parent
def run(script,where=root):
 subprocess.run([sys.executable,script+'.py'],cwd=where,check=True)
if __name__=='__main__':
 if '--full' in sys.argv:
  run('runs94',root.parent/'BHC94')
  for s in ('export94','run','opposite','patch'):run(s)
 for s in ('analyze','vertices','verify'):run(s)
