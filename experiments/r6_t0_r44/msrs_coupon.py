"""Qualify minimum restart and Morton stress layout on a real R44 anchor."""
from pathlib import Path
import sys,time,json
import numpy as np
from run_r41 import read,write,MODES
from run_r44 import unpack
from restart_writer import RestartWriter
from guard_audit import paths
from causal_archive import CausalArchive
from msrs import minimal,reconstruct,numeric_bits
from replay_msrs import bits_state
from chunks import flatten
from spatial_query import morton
from vertical import FiniteColumns

def main(root,out,report):
    if out.exists():raise FileExistsError(out)
    r=read(root/"result.json");checkpoint=r["final_checkpoint"]
    assert r["new_physical_times"]>0
    writer=RestartWriter(root/"archive",readonly=True);commit=writer.committed(checkpoint)
    r40,_=paths("R40_CONTINUATION","R6_T0_P1R40_CONTINUATION_20261218_NEW01","r40-continuation-fair.tar.zst")
    columns=FiniteColumns(r40/"phase_reference")
    mesh=columns.mesh;faces=np.asarray(mesh.triangles)-1
    centres=columns.radial[faces].mean(axis=1);centres/=np.linalg.norm(centres,axis=1)[:,None]
    order=morton(np.asarray(centres,float)).astype(np.int64)
    archive=CausalArchive(out,max_depth=0);start=time.monotonic();rows=[]
    with archive.db:
        permutation,size=archive.put(order.tobytes(),8,(("raw",1),("shuffle",6)))
        for mode in MODES:
            original=unpack(writer,checkpoint,mode)
            reduced=minimal(original)
            assert bits_state(reconstruct(reduced,columns))==bits_state(original)
            arrays=dict(flatten(reduced))
            arrays["restart_envelope"]=writer.query(checkpoint,mode,"restart_envelope")
            fields={};packed=0;raw_total=0
            for name,value in sorted(arrays.items()):
                arr=np.asarray(value);width=arr.dtype.itemsize
                layout=None
                if name=="stress":
                    spatial=np.ascontiguousarray(arr.transpose(1,0,2)[order])
                    raw=spatial.tobytes();stride=spatial.shape[1]*spatial.shape[2]*width
                    layout={"kind":"face_major_morton","permutation_sha256":permutation,"mesh_sha256":mesh.normalized_sha256,"storage_shape":list(spatial.shape)}
                else:
                    raw=arr.tobytes();stride=width
                raw_total+=len(raw);block_size=max(stride,8*1024*1024//stride*stride)
                refs=[]
                for offset in range(0,len(raw),block_size):
                    block=raw[offset:offset+block_size]
                    key,n=archive.put(block,width,(("raw",1),("shuffle",6)))
                    refs.append({"sha256":key,"bytes":len(block)});packed+=n
                fields[name]={"dtype":arr.dtype.str,"shape":list(arr.shape),"chunks":refs}
                if layout:fields[name]["layout"]=layout
            identity=(r["history_id"],r["branch_id"],mode,str(commit["clock_s"]),commit["clock_s"])
            key=archive.publish(identity,fields,checkpoint,commit["parent_checkpoint"],"EXACT_RECONSTRUCTED_STATE")
            state={name:archive.read_field(key,name) for name in reduced if name!="geo"}
            state["clock"]=float(state["clock"])
            state["geo"]={name:archive.read_field(key,"geo/"+name) for name in ("b","sea","mass")}
            actual=reconstruct(state,columns)
            assert bits_state(actual)==bits_state(original)
            assert archive.read_field(key,"stress").tobytes()==original["stress"].tobytes()
            assert archive.read_field(key,"restart_envelope").tobytes()==arrays["restart_envelope"].tobytes()
            rows.append({"mode":mode,"manifest":key,"numeric_bits_exact":True,"stress_raw_bytes_exact":True,"restart_envelope_raw_exact":True,"packed_bytes":packed,"raw_bytes":raw_total,"stress_dtype":original["stress"].dtype.str})
    writer.close();archive.close()
    write(report,{"verdict":"PASS_R44_MSRS_MORTON_RESTART_COUPON","checkpoint":checkpoint,"clock_s":commit["clock_s"],"rows":rows,"packed_bytes":sum(x["packed_bytes"] for x in rows)+size,"raw_bytes":sum(x["raw_bytes"] for x in rows),"permutation_sha256":permutation,"elapsed_s":time.monotonic()-start,"new_physical_times":0})
    print("R44_MSRS_COUPON_PASS",checkpoint,flush=True)
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
