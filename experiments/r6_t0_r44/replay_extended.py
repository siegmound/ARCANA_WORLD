"""Bitwise replay of an actual qualified R44 extended endpoint transition."""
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
import zero_increment_endpoint as endpoint
MODEL=None;BEFORE=None;AFTER=None;DT=None

def setup(double,extended):
    cpus=sorted(os.sched_getaffinity(0));slot=(mp.current_process()._identity[-1]-1)%3
    os.sched_setaffinity(0,set(cpus[slot*4:(slot+1)*4]))
    install(double,4);endpoint.reference=load(extended,4)

def one(mode):
    t=time.monotonic();state,reports=step_twice(MODEL,BEFORE[mode],DT,MODES[mode])
    return {"mode":mode,"numeric_bits_exact":bits_state(state)==bits_state(AFTER[mode]),"wall_s":time.monotonic()-t}

def main(root,extended,out):
    global MODEL,BEFORE,AFTER,DT
    result=read(root/"result.json")
    idx=next(i for i,row in enumerate(result["accepted"]) if row.get("operator_kind")=="STABLE_GPE_ZERO_INCREMENT_ENDPOINT")
    prior=result["checkpoints"][idx-1]["checkpoint"];last=result["checkpoints"][idx]["checkpoint"];DT=result["accepted"][idx]["dt_s"]
    r40,_=paths("R40_CONTINUATION","R6_T0_P1R40_CONTINUATION_20261218_NEW01","r40-continuation-fair.tar.zst")
    r42,_=paths("R42","R6_T0_P1R42_20261218_NEW01","r42-fair.tar.zst")
    MODEL=ZeroIncrementProjectedCentennial(r40/"phase_reference",r40/"prestress_volume16")
    writer=RestartWriter(root/"archive",readonly=True)
    BEFORE={k:unpack(writer,prior,k) for k in MODES};AFTER={k:unpack(writer,last,k) for k in MODES};writer.close()
    with ProcessPoolExecutor(max_workers=3,mp_context=mp.get_context("fork"),initializer=setup,initargs=(r42/"return_kernel.so",extended)) as pool:
        rows=list(pool.map(one,MODES))
    verdict="PASS_NATIVE_EXTENDED_REPLAY" if all(x["numeric_bits_exact"] for x in rows) else "FAIL_NATIVE_EXTENDED_REPLAY"
    write(out,{"verdict":verdict,"parent":prior,"checkpoint":last,"dt_s":DT,"branches":rows})
    print(verdict,flush=True)
    assert verdict.startswith("PASS")
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
