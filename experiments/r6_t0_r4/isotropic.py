"""Retry the fine isotropic operator without importing the capped dense oracle."""
from manufactured import uniform, Executor, local, reduced, screen, Path, save
import sys
import time

if __name__=="__main__":
    target=Path(sys.argv[1])
    start=time.monotonic()
    cells=uniform((4,4,4))
    with Executor(local,16,3*len(cells),seconds=180) as ex:
        assembly=reduced(cells,16,ex)
    outcome=screen(assembly,cells)
    outcome["wall_seconds"]=time.monotonic()-start
    save(target,outcome)
