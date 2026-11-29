"""Measure full associated G49 runs against immutable S5 and physical invariants."""
import hashlib
import json
from pathlib import Path
import re
import sys

import numpy as np

from accuracy import petsc,components
from amr import amr
from g48_sparse import restrictions,shapes


def physical(base,ref,states):
    cells=amr(base)
    C,maps,_=restrictions(cells,2)
    xi,w,N,_,_=shapes(12)
    num=C.shape[1]
    x=np.column_stack([ref]+[v-ref for v in states])
    nodes=x[:3*num].reshape(3*num,-1)
    rotation=x[3*num:3*num+3]
    norms=np.zeros(x.shape[1])
    for k,c in enumerate(cells):
        xyz,J=c.map(xi)
        E=C[maps[k]]
        local=(E@nodes.reshape(num,-1)).reshape(27,3,-1)
        rotations=np.moveaxis(np.cross(np.eye(3)[:,None,:],xyz),0,-1)
        val=np.einsum("qi,iad->qad",N,local)+rotations@rotation
        weights=w*np.linalg.det(J)
        norms+=np.einsum("qad,qad,q->d",val,val,weights)
    return np.sqrt(norms[1:]/norms[0]).tolist()


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def run(out,mpi,oracle):
    results=[]
    for base,mesh,nv,sub in ((2,62,1701,"oracle"),(4,496,12681,"oracle_full")):
        ref=np.load(oracle/sub/f"{base}_state.npy")
        archival=json.loads((oracle/sub/f"{base}.json").read_text())
        data=[np.loadtxt(mpi/f"state_{base}_{r}") for r in (1,2,4,8)]
        states=[x[:,2] for x in data]
        physical_deltas=physical(base,ref,states)
        A,b=petsc(mpi/f"state_{base}_1.petsc")
        frob=np.linalg.norm(A.data)
        primal=A[:nv,:nv]
        kernel=float(np.linalg.norm(primal[:,nv-3:nv].data)/frob)
        rows=[]
        sums=[]
        for r,state,spatial in zip((1,2,4,8),states,physical_deltas,strict=True):
            stem=f"state_{base}_{r}"
            sums.append(sha(mpi/f"{stem}.petsc"))
            stats=(mpi/f"mpi_{base}_{r}.log").read_text()
            match=re.search(r"assembled (\S+) solve (\S+) residual (\S+).*iterations (\d+) reason (\d+) aggregate_PSS_KiB (\S+)",stats)
            original,force,moment,work,net,dg,volume,inner,outer=np.loadtxt(mpi/f"{stem}.audit")
            coeff=components(state,ref,nv)
            gauge=np.linalg.norm((A@state)[-4:])/max(np.linalg.norm(b),1.)
            result=dict(rank=r,coefficients=coeff,physical_L2_relative=spatial,
                equation_residual=float(match[3]),iterations=int(match[4]),PSS_aggregate_KiB=float(match[6]),
                assembly_s=float(match[1]),solve_s=float(match[2]),total_assembly_solve_s=float(match[1])+float(match[2]),
                audit_original=original,force=force,moment=moment,work=work,net_force=net,
                DG_relative_to_frozen=abs(dg-archival["DG_residual"]),velocity_rigid_kernel=kernel,
                gauge=float(gauge),volume=volume,inner=inner,outer=outer)
            result["historical_velocity_pass"]=coeff["original_velocity"]<=1e-10
            result["mechanical_invariants_pass"]=bool(max(original,force,moment,work,net,result["DG_relative_to_frozen"],kernel,gauge)<=1e-10)
            rows.append(result)
        results.append(dict(cells=mesh,bitwise_all_rank_operators=len(set(sums))==1,operator_sha256_by_rank=sums,rows=rows))
    out.write_text(json.dumps(results,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    run(*(Path(v) for v in sys.argv[1:]))
