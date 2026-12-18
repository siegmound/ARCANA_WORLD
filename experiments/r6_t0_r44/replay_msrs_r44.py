"""Independent continuation from a materialized R44 MSRS Morton anchor."""
from pathlib import Path
import sys,time,multiprocessing as mp,os
from concurrent.futures import ProcessPoolExecutor
from run_r44 import unpack
from restart_writer import RestartWriter
from run_r41 import read,write,MODES,step_twice
from guard_audit import paths
from zero_increment_endpoint import ZeroIncrementProjectedCentennial
from replay_msrs import bits_state
from native_return import install
from extended_kernel import load
from causal_archive import CausalArchive
from msrs import reconstruct
import zero_increment_endpoint as endpoint
MODEL=None;BEFORE=None;AFTER=None;DT=None

def setup(double,extended):
    cpus=sorted(os.sched_getaffinity(0));slot=(mp.current_process()._identity[-1]-1)%3
    os.sched_setaffinity(0,set(cpus[slot*4:(slot+1)*4]))
    install(double,4);endpoint.reference=load(extended,4)

def one(mode):
    t=time.monotonic();state,reports=step_twice(MODEL,BEFORE[mode],DT,MODES[mode])
    return {"mode":mode,"numeric_bits_exact":bits_state(state)==bits_state(AFTER[mode]),"wall_s":time.monotonic()-t}

def main(root,coupon,report,extended,out):
    global MODEL,BEFORE,AFTER,DT
    r=read(root/"result.json");cr=read(report)
    assert cr["verdict"]=="PASS_R44_MSRS_MORTON_RESTART_COUPON"
    idx=next(i for i,row in enumerate(r["checkpoints"]) if row["checkpoint"]==cr["checkpoint"])
    if idx+1>=len(r["checkpoints"]):raise RuntimeError("no actual accepted successor yet")
    next_row=r["checkpoints"][idx+1];accepted=r["accepted"][idx+1]
    assert accepted["operator_kind"]=="STABLE_GPE_ZERO_INCREMENT_NATIVE_EXTENDED"
    DT=accepted["dt_s"]
    r40,_=paths("R40_CONTINUATION","R6_T0_P1R40_CONTINUATION_20261218_NEW01","r40-continuation-fair.tar.zst")
    r42,_=paths("R42","R6_T0_P1R42_20261218_NEW01","r42-fair.tar.zst")
    MODEL=ZeroIncrementProjectedCentennial(r40/"phase_reference",r40/"prestress_volume16")
    writer=RestartWriter(root/"archive",readonly=True);sparse=CausalArchive(coupon,readonly=True,max_depth=0)
    BEFORE={};AFTER={}
    for mode in MODES:
        row=next(x for x in cr["rows"] if x["mode"]==mode);key=row["manifest"]
        manifest=sparse.manifest(key)
        state={k:sparse.read_field(key,k) for k in manifest if not k.startswith("geo/") and k!="restart_envelope"}
        state["clock"]=float(state["clock"])
        state["geo"]={k:sparse.read_field(key,"geo/"+k) for k in ("b","sea","mass")}
        BEFORE[mode]=reconstruct(state,MODEL.m.columns)
        assert bits_state(BEFORE[mode])==bits_state(unpack(writer,cr["checkpoint"],mode))
        assert sparse.read_field(key,"restart_envelope").tobytes()==writer.query(cr["checkpoint"],mode,"restart_envelope").tobytes()
        AFTER[mode]=unpack(writer,next_row["checkpoint"],mode)
    writer.close();sparse.close()
    with ProcessPoolExecutor(max_workers=3,mp_context=mp.get_context("fork"),initializer=setup,initargs=(r42/"return_kernel.so",extended)) as pool:
        rows=list(pool.map(one,MODES))
    verdict="PASS_R44_MSRS_ACTUAL_SUCCESSOR_REPLAY" if all(x["numeric_bits_exact"] for x in rows) else "FAIL_R44_MSRS_ACTUAL_SUCCESSOR_REPLAY"
    write(out,{"verdict":verdict,"parent":cr["checkpoint"],"checkpoint":next_row["checkpoint"],"dt_s":DT,"branches":rows})
    print(verdict,flush=True)
    assert verdict.startswith("PASS")
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
