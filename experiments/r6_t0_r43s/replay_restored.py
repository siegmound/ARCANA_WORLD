"""Replay the final actual R42 slab from a restored causal archive."""
from qualify_sparse_replay import *
def main(source,parent,archive,r41,library,out):
    r=read(source/"result.json");last=len(r["accepted"])-1
    with ProcessPoolExecutor(max_workers=3,mp_context=mp.get_context("fork"),initializer=setup,initargs=(parent,source,archive,r41,library,3,8)) as pool:
        rows=list(pool.map(segment,[(last-1,last,k) for k in MODES]))
    assert all(v["records"][0]["numeric_bits_exact"] for v in rows)
    write(out,{"verdict":"PASS_MSRS_REPLAY","checkpoint":r["final_checkpoint"],"branches":{v["mode"]:True for v in rows},"parent_checkpoint":r["checkpoints"][last-1]["checkpoint"],"segments":rows})
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
