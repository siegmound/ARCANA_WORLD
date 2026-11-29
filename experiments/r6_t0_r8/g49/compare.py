"""Compare native output only after an independent solve has completed."""
import json
import math
from pathlib import Path
import sys

import numpy as np

def cases(paths, parent):
    reports=[]
    for base,ranks,path in paths:
        nv,npq=(1701,83) if base==2 else (12681,566)
        source=parent/("oracle" if base==2 else "oracle_full")
        a=np.loadtxt(path)
        expected={name:np.load(source/f"{base}_{name}.npy") for name in ("action","rhs","state")}
        ref=json.loads((source/f"{base}.json").read_text())
        relative=lambda x,y:float(np.linalg.norm(x-y)/max(1.,np.linalg.norm(y)))
        m=dict(action=relative(a[:,0],expected["action"]),rhs=relative(a[:,1],expected["rhs"]),
               augmented=float(np.linalg.norm(a[:,3])/np.linalg.norm(expected["rhs"])))
        bounds=(0,nv,nv+npq,len(a)-4,len(a))
        for name,i,j in zip(("velocity","pressure","reaction","gauge"),bounds[:-1],bounds[1:],strict=True):
            m[name]=relative(a[i:j,2],expected["state"][i:j])
        original,f,mom,w,net,dg,volume,inner,outer=np.loadtxt(path.with_name(path.name+".audit"))
        m.update(original=original,force=f,moment=mom,work=w,net_force=net,
                 dg=abs(dg-ref["DG_residual"]),volume=abs(volume/(28*math.pi/3)-1),
                 inner=abs(inner/(4*math.pi)-1),outer=abs(outer/(16*math.pi)-1))
        reports.append(dict(mesh=ref["cells"],ranks=ranks,passed=bool(max(m.values())<=1e-10),metrics=m))
    return reports

def run(native, parent, destination, distributed=False):
    paths=([(n,r,native/f"native_{n}_{r}.txt") for n in (2,4) for r in (2,4,8)] if distributed
           else [(n,1,native/f"native_{n}.txt") for n in (2,4)])
    reports=cases(paths,parent)
    with destination.open("x") as f:
        json.dump(reports,f,indent=2,allow_nan=False);f.write("\n")
    if not distributed and not all(r["passed"] for r in reports):
        raise ValueError("SERIAL_PARITY")
if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:4]),distributed=len(sys.argv)>4 and sys.argv[4]=="mpi")
