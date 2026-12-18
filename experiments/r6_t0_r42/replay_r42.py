"""Bitwise replay from the actual preceding R42 or R41 physical anchor."""
from run_r42 import *
import run_r42 as campaign42
def main(root,parent,r41,library,out):
    r=read(root/"result.json");assert r["accepted"]
    row=r["accepted"][-1]
    chunks=ChunkStore(root/"chunks")
    profile.setup(parent,r41);campaign42.MODEL=profile.MODEL;campaign42.LIBRARY=library;campaign42.THREADS=read(root/"contract.json")["threads_per_job"]
    if row.get("thermal_corrected"):
        from thermal_corrected import ConservativeCentennial
        campaign42.MODEL.__class__=ConservativeCentennial
    if row.get("endpoint_projected"):
        from endpoint_projection import ProjectedCentennial
        campaign42.MODEL.__class__=ProjectedCentennial
    if len(r["checkpoints"])>1:
        prior=r["checkpoints"][-2]
        campaign42.STATES={k:chunks.load(v["manifest"]) for k,v in prior["payloads"].items()}
    else:
        prior=read(r41/"result.json")["checkpoints"][-1];campaign42.STATES=profile.STATES
    with ProcessPoolExecutor(max_workers=3,mp_context=mp.get_context("fork"),initializer=init_worker) as pool:
        results=list(pool.map(trial,[(k,"half",row["dt_s"]) for k in MODES]))
    parity={}
    for (k,tag),state,report,error,elapsed in results:
        assert error is None
        parity[k]=equal(state,chunks.load(row["payloads"][k]["manifest"]))
    assert all(parity.values())
    write(out,{"checkpoint":row["checkpoint"],"parent_checkpoint":prior["checkpoint"],"clock_s":row["clock_s"],"dt_s":row["dt_s"],"branches_bitwise_equal":parity,"restart_vs_uninterrupted_exact":True})
if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
