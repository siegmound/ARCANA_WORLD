"""Refine the preserved R19 vector using only A, b and its original residual."""
import json
from pathlib import Path
import sys
import time

import numpy as np
from scipy.sparse.linalg import splu

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/x) for x in ("r6_t0_r18","r6_t0_r12","r6_t0_r13")]
from gravity import digest,load,sealed
from accuracy import petsc
from postflight import read_state
from activation import authorize

PIN=load(HERE/"correction_contract.json")
R12="f33ab30ea7acf2d5eed811f7858e994f535a0609580195665fd21c568d4dd243"
R19="5c8a0b805d523430bc96e381f5e55d549a98cf81f60713fba4cd9509ac61b297"


def solve(out,r12,r16,r19):
    source=sealed(r12,"mpi/state_4_1.petsc",R12)
    start=sealed(r19,"mpi/496_1/fgmres.state",R19)
    old=load(sealed(r19,"mpi/496_1/postflight.json",R19))
    if old["verdict"]!="FAIL_POSTFLIGHT":
        raise ValueError("R19_INPUT_VERDICT")
    authorize(r16,cells=496,rank=1,orders=(16,20,24),operator_sha256=digest(source))
    A,b=petsc(source)
    Awide=A.astype(np.longdouble)
    x=read_state(start,A.shape[0]).astype(np.longdouble)
    norm=np.linalg.norm(b)
    factor_start=time.monotonic()
    factor=splu(A.tocsc(),permc_spec=PIN["direct_factor_ordering"])
    setup_time=time.monotonic()-factor_start
    steps=[]
    corrected=x.astype(float)
    start_res=float(np.linalg.norm(b-Awide@x)/norm)
    solve_start=time.monotonic()
    for _ in range(PIN["max_corrections"]):
        r=b-Awide@x
        dx=factor.solve(r.astype(float))
        x+=dx.astype(np.longdouble)
        corrected=x.astype(float)
        value=float(np.linalg.norm(b-Awide@corrected.astype(np.longdouble))/norm)
        steps.append(dict(relative_residual=value,relative_correction=float(np.linalg.norm(dx)/np.linalg.norm(corrected))))
        if value <= PIN["original_residual_target"]:
            break
    with (out/"fgmres.state").open("xb") as stream:
        np.asarray([1211214,len(corrected)],dtype=">i4").tofile(stream)
        corrected.astype(">f8").tofile(stream)
    (out/"fgmres.json").write_text(json.dumps(dict(method="HYBRID_SUPERLU_REFINEMENT", setup_s=setup_time,
        correction_s=time.monotonic()-solve_start,reason=2,iterations=len(steps), steps=steps,
        initial_relative_residual=start_res,relative_original_residual=steps[-1]["relative_residual"],
        reference_vector_used=False,R19_FAIL_preserved=True,input_sha256=digest(start),basis_sha256=digest(source)),indent=2))


if __name__=="__main__":
    solve(*(Path(arg).resolve() for arg in sys.argv[1:]))
