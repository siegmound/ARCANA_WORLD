"""Materialize the sparse minimum-restart anchor candidate without deleting originals."""
from pathlib import Path
import sys,time
import numpy as np
from causal_archive import CausalArchive
from codec_probe import manifest,block
from msrs import load_original,reconstruct,numeric_bits
from replay_msrs import bits_state
from vertical import FiniteColumns
from run_r41 import read,write,MODES
KEEP={"u","v","stress","basal","heat","prestrain","ledger","clock","geo/b","geo/sea","geo/mass"}
def main(source,parent,plan,out,report):
    r=read(source/"result.json");p=read(plan);chosen=p["R42_Pareto"][-1]
    wanted={x["checkpoint"] for x in chosen["anchors"]}
    archive=CausalArchive(out,max_depth=0);original=source/"chunks";c=FiniteColumns(parent/"phase_reference");rows=[];start=time.monotonic()
    prev=None
    for i,row in enumerate(r["checkpoints"]):
        if row["checkpoint"] not in wanted:continue
        actual_parent=r["checkpoints"][i-1]["checkpoint"] if i else read(source/"contract_v1.json")["parent_checkpoint"]
        with archive.db:
            for mode in MODES:
                original_key=row["payloads"][mode]["manifest"]
                fields=manifest(original,original_key);selected={};packed=0
                for name in sorted(KEEP):
                    meta=fields[name];refs=[]
                    for ref in meta["chunks"]:
                        raw,_=block(original,ref);key,size=archive.put(raw,np.dtype(meta["dtype"]).itemsize,(("raw",1),("shuffle",6)))
                        assert key==ref["sha256"];refs.append(ref);packed+=size
                    selected[name]={**meta,"chunks":refs}
                identity=(r["history_id"],r["branch_id"],mode,str(row["clock_s"]),row["clock_s"])
                key=archive.publish(identity,selected,row["checkpoint"],actual_parent,"EXACT_RECONSTRUCTED_STATE")
                state={k:archive.read_field(key,k) for k in KEEP if not k.startswith("geo/")};state["clock"]=float(state["clock"])
                state["geo"]={k:archive.read_field(key,"geo/"+k) for k in ("b","sea","mass")}
                reconstructed=reconstruct(state,c);expected=load_original(original,original_key)
                assert bits_state(reconstructed)==bits_state(expected)
                rows.append({"checkpoint":row["checkpoint"],"clock_s":row["clock_s"],"mode":mode,"source_manifest":original_key,"manifest":key,"original_parent_checkpoint":actual_parent,"preceding_sparse_anchor":prev,"new_bytes":packed,"numeric_bits_exact":True})
        prev=row["checkpoint"]
        print("SPARSE_ANCHOR",row["clock_s"],"bytes",sum(x["new_bytes"] for x in rows),flush=True)
    write(report,{"verdict":"PASS_SPARSE_MSRS_ANCHORS","selected_time_anchors":len(wanted),"branch_anchors":len(rows),"packed_bytes":sum(x["new_bytes"] for x in rows),"rows":rows,"elapsed_s":time.monotonic()-start,"raw_originals_preserved":True,"authority":"numeric-bit reconstruction; regenerated long-double padding differs; original raw manifests preserved separately","policy_replay_bound_s":chosen["worst_conservative_replay_s"]})
    archive.close()
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
