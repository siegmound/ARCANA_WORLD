"""Reconstruct two intermediate accepted anchors without loading their state."""
from replay_msrs import *
def main(source,parent,library,out):
    r=read(source/"result.json");root=source/"chunks";c.LIBRARY=library;c.THREADS=8
    model=Centennial(parent/"phase_reference",parent/"prestress_volume16");c.MODEL=model
    prior=r["checkpoints"][0]
    c.STATES={k:reconstruct(minimal(load_original(root,v["manifest"])),model.m.columns) for k,v in prior["payloads"].items()}
    rows=[];start=time.monotonic()
    for i in (1,2,3):
        row=r["accepted"][i]
        model.__class__=ProjectedCentennial if row.get("endpoint_projected") else ConservativeCentennial if row.get("thermal_corrected") else Centennial
        with ProcessPoolExecutor(max_workers=3,mp_context=mp.get_context("fork"),initializer=init_worker) as pool:
            result=list(pool.map(trial,[(k,"half",row["dt_s"]) for k in MODES]))
        parity={};next_states={}
        for (k,tag),actual,report,error,elapsed in result:
            assert error is None,error
            expected=load_original(root,row["payloads"][k]["manifest"])
            parity[k]=bits_state(expected)==bits_state(actual);assert parity[k]
            next_states[k]=actual
        c.STATES=next_states
        rows.append({"checkpoint":row["checkpoint"],"operator":model.__class__.__name__,"numeric_bit_identity":parity,"cumulative_wall_s":time.monotonic()-start})
        write(out,{"verdict":"PASS_MULTI_SLAB_REPLAY" if len(rows)==3 else "RUNNING","starting_anchor":prior["checkpoint"],"reconstructed":rows})
        print(rows[-1],flush=True)
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
