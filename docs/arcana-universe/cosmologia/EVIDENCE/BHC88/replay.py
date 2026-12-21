from pathlib import Path
import subprocess,sys
def execute(script):subprocess.run([sys.executable,script+'.py'],cwd=Path(__file__).parent,check=True)
if __name__=='__main__':
 if '--full' in sys.argv:
  for script in ('runs','extend','series'):execute(script)
 for script in ('analyze','principal','planes','plot'):execute(script)
