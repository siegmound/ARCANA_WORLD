"""Audit checkpoint parity and matched native output clocks without postprocessing."""
from collections import Counter
import itertools
from pathlib import Path
import re
import struct
import sys

import numpy as np

from identity import CODE, WORK, read, sha, write

sys.path.insert(0,str(CODE.parent/"r6_t0_r21"))
from exo_audit import compare, restart, scalar

MARK=struct.Struct("<i")
HEADER=struct.Struct("<8i")


def record(stream):
    raw=stream.read(4)
    if not raw:
        return None
    size,=MARK.unpack(raw)
    if not 0<size<=2**25:
        raise ValueError(f"Bad Fortran record length: {size}")
    data=stream.read(size)
    if len(data)!=size or stream.read(4)!=raw:
        raise ValueError("Truncated or inconsistent Fortran record")
    return data


def series(path,start):
    with path.open("rb") as stream:
        first=HEADER.unpack(record(stream))
        grid=record(stream)
        assert first[:2]==(333,0) and first[4:]==(64,32,10,21)
        yield (first[4:],grid)
        while head:=record(stream):
            h=HEADER.unpack(head)
            field=record(stream)
            count=h[4]*h[5]
            assert len(field) in (4*count,8*count)
            yield ((h[0],h[1],h[2],h[3],h[4],h[5],start+h[6],h[7]),field)


def output_path(case,kind):
    if read(case/"CASE_SPEC.json")["wrapper"]:
        start=read(case/"CASE_SPEC.json")["native_steps"][0]
        suffix=f"{start//11520:05d}"
        return case/"model"/f"{'MOST' if kind=='regular' else 'MOST_SNAP'}.{suffix}"
    return case/"model"/("plasim_output" if kind=="regular" else "plasim_snapshot")


def output_comparison(ref,parts,kind,tol,floor):
    start=read(ref/"CASE_SPEC.json")["native_steps"][0]
    continuous=series(output_path(ref,kind),start)
    reference_grid=next(continuous)
    counts=Counter()
    first=None
    maxima={}
    native_steps=set()
    non_finite_equal=Counter()
    def segmented():
        for case in parts:
            origin=read(case/"CASE_SPEC.json")["native_steps"][0]
            stream=series(output_path(case,kind),origin)
            assert next(stream)==reference_grid
            yield from stream
    for a,b in itertools.zip_longest(continuous,segmented()):
        if a is None or b is None or a[0]!=b[0]:
            return {"verdict":"BLOCKED_OUTPUT_SUPPORT_MISMATCH","first_support_difference":[
                a[0] if a else None,b[0] if b else None],"records_compared":sum(counts.values())}
        header,x,y=a[0],a[1],b[1]
        code,level,_,_,n,m,step,_=header
        native_steps.add(step)
        counts[code]+=1
        if x==y:
            continue
        if len(x)!=len(y):
            raise ValueError("Native output precision drift")
        dtype="<f4" if len(x)==4*n*m else "<f8"
        xx,yy=(np.frombuffer(raw,dtype=dtype).astype(float) for raw in (x,y))
        good=np.isfinite(xx)&np.isfinite(yy)
        if not np.all(good):
            if not np.array_equal(xx[~good],yy[~good],equal_nan=True):
                relative=None
                passed=False
            else:
                non_finite_equal[code]+=1
                relative=0.
                passed=True
            xx,yy=xx[good],yy[good]
        else:
            passed=True
            relative=0.
        if len(xx) and passed:
            relative=float(np.linalg.norm(xx-yy)/max(np.linalg.norm(xx),floor))
            passed=relative<=tol
        if relative is not None:
            maxima[code]=max(maxima.get(code,0.),relative)
        if not passed and first is None:
            first={"absolute_step":step,"field":code,"level":level,"relative_l2":relative}
    return {"verdict":"FAIL" if first else "PASS","first_observed_difference":first,"records":dict(counts),
            "native_output_steps":sorted(native_steps),"max_field_relative_l2":maxima,
            "nonfinite_equal_in_differing_payloads":dict(non_finite_equal)}


def audit(parts):
    contract=read(CODE/"contract.json")
    g=contract["gates"]
    tol,floor=g["temporal_relative"],g["temporal_near_zero_absolute"]
    ref=WORK/"temporal_continuous"
    cases=[WORK/f"temporal_{arm}" for arm in parts]
    for case in (ref,*cases):
        assert read(case/"RUN_EXIT.json")["exit_code"]==0
        assert scalar(restart(case/"endpoint.bin"),"nstep")==read(case/"CASE_SPEC.json")["native_steps"][1]
    lineage=[sha(a/"endpoint.bin")==sha(b/"initial.bin") for a,b in zip(cases,cases[1:])]
    assert all(lineage) and sha(ref/"initial.bin")==sha(cases[0]/"initial.bin")
    endpoint=compare(restart(ref/"endpoint.bin"),restart(cases[-1]/"endpoint.bin"),tol,floor)
    outputs={k:output_comparison(ref,cases,k,tol,floor) for k in ("regular","snapshot")}
    failed=sorted(k for k,v in endpoint.items() if not v["pass"])
    def month_logs(case):
        matching=list((case/"model").glob("MOST_DIAG.*"))
        diag=matching[0] if matching else case/"model/plasim_diag"
        return re.findall(r"Completed month\s+(\d{2}-\d{4})",diag.read_text())
    months_ref=month_logs(ref)
    months_split=list(itertools.chain.from_iterable(map(month_logs,cases)))
    months_match=len(months_ref)==24 and months_ref==months_split
    outcome="PASS_ANNUAL_TESTED_BOUNDARY" if parts[0]=="annual1" else "PASS_SEMIANNUAL_TESTED_BOUNDARIES"
    if failed or not months_match or any(x["verdict"]!="PASS" for x in outputs.values()):
        outcome="FAIL_MATCHED_TEMPORAL_CONTINUITY"
    return {"verdict":outcome,"case_specs":[read(p/"CASE_SPEC.json") for p in (ref,*cases)],
            "historical_segmented_FAIL_preserved":True,"R29_short_window_PASS_preserved":True,
            "checkpoint_parent_exact":lineage,"months_reference":months_ref,"months_split":months_split,
            "same_complete_calendar":months_match,"threshold":tol,"denominator_floor":floor,
            "checkpoint_record_comparison":endpoint,"checkpoint_failed_fields":failed,"output_comparison":outputs,
            "observability":"Earliest matched stream posting only. Native checkpoint and all serialized current/previous prognostics compared; applied conservation is separate."}


if __name__=="__main__":
    write(Path(sys.argv[1]),audit(sys.argv[2:]))
