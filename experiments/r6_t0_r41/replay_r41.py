"""Recompute a retained R41 slab from its actual checkpoint, all three branches."""
from run_r41 import *
def main(root,parent,out):
    r=read(root/"result.json")
    assert r["accepted"]
    inherited=read(root/"inherited.json")
    row=r["accepted"][-1]
    prior=r["checkpoints"][-2] if len(r["checkpoints"])>1 else inherited["checkpoints"][-1]
    model=Centennial(parent/"phase_reference",parent/"prestress_volume16")
    def branch(k,factor):
        ref=prior["payloads"][k]
        initial=recover(root/"payloads"/ref["file"],ref) if "raw_sha256" in ref else restore(parent/"physical_campaign/payloads"/ref["file"],ref["sha256"])
        state,report=step_twice(model,initial,row["dt_s"],factor)
        ref=row["payloads"][k];expected=recover(root/"payloads"/ref["file"],ref)
        assert equal(state,expected)
        return True
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs={k:pool.submit(branch,k,factor) for k,factor in MODES.items()}
        result={k:j.result() for k,j in jobs.items()}
    write(out,{"checkpoint":row["checkpoint"],"parent_checkpoint":prior["checkpoint"],"clock_s":row["clock_s"],"dt_s":row["dt_s"],"branches_bitwise_equal":result,"restart_vs_uninterrupted_exact":all(result.values())})
if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
