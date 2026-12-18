"""Combine minimum restart anchors with reversible geographic stress layout."""
from sparse_archive import *
from msrs import field
from spatial_query import morton
from arcana_worldsim.r6.shellset_mesh.adapter import load_canonical_mesh
from global_initialization import SOURCE
def main(source,parent,plan,out,report):
    r=read(source/"result.json");p=read(plan);chosen=p["R42_Pareto"][-1]
    wanted={x["checkpoint"] for x in chosen["anchors"]}
    archive=CausalArchive(out,max_depth=0);original=source/"chunks";c=FiniteColumns(parent/"phase_reference");rows=[];start=time.monotonic()
    mesh=load_canonical_mesh(SOURCE);faces=np.asarray(mesh.triangles)-1
    lat,lon=np.deg2rad(mesh.vertices_lat_lon).T
    nodes=np.stack((np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)),axis=1)
    centres=nodes[faces].mean(axis=1);centres/=np.linalg.norm(centres,axis=1)[:,None]
    order=morton(centres).astype(np.int64)
    with archive.db:permutation,permutation_bytes=archive.put(order.tobytes(),8,(("raw",1),("shuffle",6)))
    prev=None
    for i,row in enumerate(r["checkpoints"]):
        if row["checkpoint"] not in wanted:continue
        parent_cp=r["checkpoints"][i-1]["checkpoint"] if i else read(source/"contract_v1.json")["parent_checkpoint"]
        with archive.db:
            for mode in MODES:
                original_key=row["payloads"][mode]["manifest"]
                fields=manifest(original,original_key);selected={};packed=0
                for name in sorted(KEEP):
                    meta=fields[name];refs=[]
                    if name=="stress":
                        original_array=field(original,meta)
                        spatial=np.ascontiguousarray(original_array.transpose(1,0,2)[order])
                        raw=spatial.tobytes();stride=spatial.shape[1]*spatial.shape[2]*8
                        block_size=(8*1024*1024//stride)*stride
                        for offset in range(0,len(raw),block_size):
                            chunk=raw[offset:offset+block_size];key,size=archive.put(chunk,8,(("raw",1),("shuffle",6)))
                            refs.append({"sha256":key,"bytes":len(chunk)});packed+=size
                        selected[name]={**meta,"chunks":refs,"layout":{"kind":"face_major_morton","permutation_sha256":permutation,"mesh_sha256":mesh.normalized_sha256,"storage_shape":list(spatial.shape)}}
                    else:
                        for ref in meta["chunks"]:
                            raw,_=block(original,ref);key,size=archive.put(raw,np.dtype(meta["dtype"]).itemsize,(("raw",1),("shuffle",6)))
                            assert key==ref["sha256"];refs.append(ref);packed+=size
                        selected[name]={**meta,"chunks":refs}
                identity=(r["history_id"],r["branch_id"],mode,str(row["clock_s"]),row["clock_s"])
                key=archive.publish(identity,selected,row["checkpoint"],parent_cp,"EXACT_RECONSTRUCTED_STATE")
                state={k:archive.read_field(key,k) for k in KEEP if not k.startswith("geo/")};state["clock"]=float(state["clock"])
                state["geo"]={k:archive.read_field(key,"geo/"+k) for k in ("b","sea","mass")}
                reconstructed=reconstruct(state,c);expected=load_original(original,original_key)
                assert bits_state(reconstructed)==bits_state(expected)
                assert state["stress"].tobytes()==expected["stress"].tobytes()
                indices=np.array([0,2,1000,1234567,expected["stress"].size-1],dtype=np.int64)
                assert archive.read_field(key,"stress",indices).tobytes()==expected["stress"].ravel()[indices].tobytes()
                rows.append({"checkpoint":row["checkpoint"],"clock_s":row["clock_s"],"mode":mode,"source_manifest":original_key,"manifest":key,"original_parent_checkpoint":parent_cp,"preceding_sparse_anchor":prev,"new_bytes":packed,"numeric_bits_exact":True,"stress_raw_bytes_exact":True,"selective_query_exact":True})
        prev=row["checkpoint"];print("MORTON_ANCHOR",row["clock_s"],"bytes",sum(x["new_bytes"] for x in rows)+permutation_bytes,flush=True)
    write(report,{"verdict":"PASS_SPARSE_MORTON_MSRS","selected_time_anchors":len(wanted),"branch_anchors":len(rows),"packed_bytes":sum(x["new_bytes"] for x in rows)+permutation_bytes,"permutation_sha256":permutation,"permutation_bytes":permutation_bytes,"rows":rows,"elapsed_s":time.monotonic()-start,"raw_originals_preserved":True})
    archive.close()
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
