"""Independent S4 assembly oracle, run outside the MPI campaign."""
from r6env import Path,Executor,save
from amr import amr,block_solve
from manufactured import local,screen
from g48_sparse import reduced
import numpy as np
from scipy.sparse.linalg import spsolve
import sys


def run(dest,strict=False):
    for base in ((4,) if strict else (2,4)):
        cells=amr(base)
        with Executor(local,16,3*len(cells),seconds=200) as ex:
            d=reduced(cells,16,ex)
        def capture(K,x,rhs):
            if base==2 or strict:
                x=spsolve(K,rhs)
            for name,v in (("state",x),("rhs",rhs),("action",K@np.sin(np.arange(K.shape[0])+.73))):
                np.save(dest/f"{base}_{name}.npy",v)
        verdict=screen(d,cells,block_solve({}),capture)
        save(dest/f"{base}.json",verdict)
        if not verdict.get("finite_pass"):
            raise ValueError("S4_ORACLE_STOP")
        print(base,len(cells),flush=True)


if __name__=="__main__":
    run(Path(sys.argv[1]),strict=len(sys.argv)>2 and sys.argv[2]=="strict")
