"""Independently verify the recorded GAMG hierarchy, including the coarse level."""
import json
from pathlib import Path
import re
import sys

import numpy as np
from scipy.sparse import csr_matrix


def matrix(path):
    with path.open("rb") as f:
        tag,n,m,z=np.fromfile(f,">i4",4)
        if tag!=1211216 or min(n,m,z)<=0:
            raise ValueError("MATRIX_HEADER")
        lengths=np.fromfile(f,">i4",n)
        indices=np.fromfile(f,">i4",z).astype(int)
        data=np.fromfile(f,">f8",z).astype(float)
        if f.read(1) or len(data)!=z or lengths.sum()!=z or not np.isfinite(data).all():
            raise ValueError("MATRIX_PAYLOAD")
    return csr_matrix((data,indices,np.r_[0,np.cumsum(lengths,dtype=np.int64)]),shape=(n,m))


def norm(a):
    return float(np.linalg.norm(a.data))


def certify(folder):
    contract=json.loads(Path(__file__).with_name("g49_hierarchy_contract.json").read_text())["verification"]
    tol=contract["max_normalized_galerkin_difference"]
    prefix="bounded_exact.probe"
    A=[matrix(folder/f"{prefix}.A{i}") for i in (0,1,2)]
    P={i:matrix(folder/f"{prefix}.P{i}") for i in (1,2)}
    log=(folder/f"{prefix}.log").read_text()
    recorded={int(i):float(q) for i,q in re.findall(r"^spectrum level (\d+) down row_bound (\S+)",log,re.M)}
    recorded[0]=float(re.search(r"^coarse spectrum row_bound (\S+)",log,re.M)[1])
    levels=[]
    for i,a in enumerate(A):
        d=a.diagonal()
        upper=float(np.max(np.asarray(abs(a).sum(axis=1)).ravel()/d))
        sym=norm(a-a.T)/norm(a)
        if d.min()<=0 or sym>contract["max_normalized_symmetry_defect"] or not np.isclose(upper,recorded[i],rtol=tol,atol=0.):
            raise ValueError(f"HIERARCHY_BOUND_OR_SYMMETRY:{i}")
        levels.append(dict(level=i,dofs=a.shape[0],symmetric_defect= sym,minimum_diagonal=float(d.min()),
                           row_bound_recorded=recorded[i],row_bound_independent=upper))
    for i,p in P.items():
        g=P[i].T @ A[i] @ P[i]
        error=norm(g-A[i-1])/norm(A[i-1])
        singular_squared=np.linalg.eigvalsh((p.T@p).toarray())
        if error>tol or singular_squared[0]<=tol*singular_squared[-1]:
            raise ValueError(f"HIERARCHY_GALERKIN_OR_RANK:{i}")
        levels[i].update(galerkin_relative=error,sigma_min_interpolation=float(np.sqrt(singular_squared[0])),
                         sigma_max_interpolation=float(np.sqrt(singular_squared[-1])))
    levels[0]["minimum_coarse_eigenvalue"]=float(np.linalg.eigvalsh(A[0].toarray())[0])
    if levels[0]["minimum_coarse_eigenvalue"]<=0:
        raise ValueError("HIERARCHY_COARSE_SPD")
    probe=json.loads((folder/f"{prefix}.json").read_text())
    if probe["iterations"] or probe["reason"] or probe["positivity_min_sample"]<=0:
        raise ValueError("HIERARCHY_PROBE_ONLY")
    return dict(levels=levels,positive_Galerkin_certificate_scope="finite-element coercive stiffness-plus-mass nodal parent with independently full-rank transfers",
                extra_MINRES=0, sample_action=probe["positivity_min_sample"])


if __name__=="__main__":
    with Path(sys.argv[1]).open("x") as handle:
        json.dump(certify(Path(sys.argv[2])),handle,indent=2,allow_nan=False)
        handle.write("\n")
