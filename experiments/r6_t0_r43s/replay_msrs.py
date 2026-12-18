"""Reconstruct the minimum candidate and replay actual accepted transitions."""
from msrs import *
from run_r42 import *
import run_r42 as c
from concurrent.futures import ProcessPoolExecutor
from thermal_corrected import ConservativeCentennial
from endpoint_projection import ProjectedCentennial

def bits_state(state):
    fields={}
    for k,v in state.items():
        if k=="geo":
            for j,a in v.items():
                if isinstance(a,tuple):
                    for i,b in enumerate(a):fields[f"geo/{j}/{i}"]=digest(numeric_bits(b))
                else:fields[f"geo/{j}"]=digest(numeric_bits(a))
        else:fields[k]=digest(numeric_bits(v))
    return fields

def main(source,parent,library,out,indices=(2,24,54)):
    r=read(source/"result.json");root=source/"chunks"
    c.LIBRARY=library;c.THREADS=8
    model=Centennial(parent/"phase_reference",parent/"prestress_volume16")
    c.MODEL=model
    rows=[]
    for i in indices:
        row=r["accepted"][i];prior=r["checkpoints"][i-1]
        model.__class__=ProjectedCentennial if row.get("endpoint_projected") else ConservativeCentennial if row.get("thermal_corrected") else Centennial
        c.STATES={}
        for mode,ref in prior["payloads"].items():
            original=load_original(root,ref["manifest"])
            reconstructed=reconstruct(minimal(original),model.m.columns)
            assert bits_state(reconstructed)==bits_state(original)
            c.STATES[mode]=reconstructed
        started=time.monotonic()
        with ProcessPoolExecutor(max_workers=3,mp_context=mp.get_context("fork"),initializer=init_worker) as pool:
            result=list(pool.map(trial,[(k,"half",row["dt_s"]) for k in MODES]))
        parity={}
        for (mode,tag),actual,report,error,elapsed in result:
            assert error is None,error
            expected=load_original(root,row["payloads"][mode]["manifest"])
            parity[mode]=bits_state(expected)==bits_state(actual)
            assert parity[mode]
        rows.append({"parent_checkpoint":prior["checkpoint"],"checkpoint":row["checkpoint"],"dt_s":row["dt_s"],"operator":model.__class__.__name__,"numeric_bit_identity":parity,"wall_s":time.monotonic()-started,"physical_gates":"PASS"})
        write(out,{"verdict":"PASS_MSRS_REPLAY" if len(rows)==len(indices) else "RUNNING","transitions":rows})
        print(rows[-1],flush=True)
if __name__=="__main__":main(*map(Path,sys.argv[1:5]),indices=(54,) if "--last-only" in sys.argv[5:] else (2,24,54))
