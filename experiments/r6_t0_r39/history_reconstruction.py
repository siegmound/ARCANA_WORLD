"""Conservative manufactured event anchors and multiresolution reconstruction."""
from scaling import *
def main(work):
    mesh=load_canonical_mesh(SOURCE)
    # Authentic parent-face ownership, integer extensive stock for exact
    # manufactured conservation. A localized event changes the transfer law.
    parents=np.asarray(mesh.triangle_parent_face)
    ids,owner=np.unique(parents,return_inverse=True)
    fine=np.arange(len(owner),dtype=np.int64)%251+1000
    event=17;count=33
    transfer=np.zeros_like(fine);transfer[0]=1;transfer[1]=-1
    other=np.zeros_like(fine);other[2]=2;other[3]=-2
    snapshots=[fine+min(i,event)*transfer+max(i-event,0)*other for i in range(count)]
    anchor_times=sorted(set(range(0,count,8))|{event,count-1})
    anchors={i:snapshots[i] for i in anchor_times}
    anchor_bytes=sum(len(zlib.compress(v.tobytes(),3)) for v in anchors.values())
    originals=sum(len(zlib.compress(v.tobytes(),3)) for v in snapshots)
    t=time.perf_counter();max_error=0
    for i,actual in enumerate(snapshots):
        previous=max(a for a in anchor_times if a<=i)
        recipe=transfer if previous<event else other
        reconstructed=anchors[previous]+(i-previous)*recipe
        assert np.array_equal(reconstructed,actual)
        assert np.sum(reconstructed)==np.sum(fine)
    temporal_s=time.perf_counter()-t
    values=snapshots[-1]
    coarse=np.zeros(len(ids),dtype=np.int64);np.add.at(coarse,owner,values)
    n=np.bincount(owner)
    approximate=(coarse//n)[owner]
    residual=values-approximate
    assert np.array_equal(approximate+residual,values)
    remainder=coarse-n*(coarse//n)
    assert np.sum(approximate)+np.sum(remainder)==np.sum(values)
    exact_bytes=len(zlib.compress(coarse.tobytes(),3))+len(zlib.compress(residual.tobytes(),3))
    write(work/"history_reconstruction.json",{"scope":"manufactured extensive stock","source_triangles":len(owner),"parent_faces":len(ids),
        "temporal":{"snapshots":count,"anchors":anchor_times,"event":event,"all_reconstructions_exact":True,"mass_residual":0,
            "anchor_bytes":anchor_bytes,"recipe_bytes":len(zlib.compress(transfer.tobytes(),3))+len(zlib.compress(other.tobytes(),3)),
            "full_snapshot_bytes":originals,"reconstruction_s":temporal_s},
        "multiresolution":{"coarse_stock_sum":int(coarse.sum()),"fine_stock_sum":int(values.sum()),"coarse_only_relative_L2":float(np.linalg.norm(values-approximate)/np.linalg.norm(values)),
            "coarse_plus_residual_exact":True,"coarse_plus_residual_compressed_bytes":exact_bytes,
            "fine_compressed_bytes":len(zlib.compress(values.tobytes(),3)),"integer_remainder_stock":int(remainder.sum())}})
if __name__=="__main__":
    main(Path(sys.argv[1]))
