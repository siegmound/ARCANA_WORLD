from pathlib import Path
import subprocess,sys
if __name__=='__main__':
 for script in ('evolve','extend','analyze','verify'):
  subprocess.run([sys.executable,script+'.py'],cwd=Path(__file__).parent,check=True)
