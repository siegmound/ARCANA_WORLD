"""Measure exact spatial stress queries with a reversible SOURCE Morton layout."""
from pathlib import Path
import json,time,sys
import numpy as np
from codec_probe import manifest,block
from codec import digest,encode,decode
from causal_archive import durable_install
from run_r41 import read,write
from arcana_worldsim.r6.shellset_mesh.adapter import load_canonical_mesh
from global_initialization import SOURCE

def morton(points):
    q=np.clip(np.rint((points+1)*32767.5),0,65535).astype(np.uint64)
    keys=np.zeros(len(q),dtype=np.uint64)
    for bit in range(16):
        for axis in range(3):keys|=((q[:,axis]>>bit)&1)<<(3*bit+axis)
    return np.argsort(keys,kind="stable")
def query(meta,indices,loader):
    dtype=np.dtype(meta["dtype"])
    offsets=np.cumsum([0]+[v["bytes"] for v in meta["chunks"]],dtype=np.int64)
    i=np.asarray(indices,dtype=np.int64).ravel()
    which=np.searchsorted(offsets,i*dtype.itemsize,side="right")-1
    result=np.empty(len(i),dtype=dtype);bytes_read=0
    for k in np.unique(which):
        mask=which==k;raw=loader(meta["chunks"][int(k)])
        bytes_read+=len(raw);result[mask]=np.frombuffer(raw,dtype=dtype)[(i[mask]*dtype.itemsize-offsets[k])//dtype.itemsize]
    return result,bytes_read
def main(source,out):
    out.mkdir();r=read(source/"result.json")
    key=r["checkpoints"][-1]["payloads"]["nominal"]["manifest"];root=source/"chunks"
    meta=manifest(root,key)["stress"]
    raw=b"".join(block(root,ref)[0] for ref in meta["chunks"]);stress=np.frombuffer(raw,dtype=np.dtype(meta["dtype"])).reshape(meta["shape"])
    mesh=load_canonical_mesh(SOURCE); faces=np.asarray(mesh.triangles)-1
    ll=np.deg2rad(mesh.vertices_lat_lon);lat,lon=ll.T
    nodes=np.stack((np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)),axis=1)
    centres=nodes[faces].mean(axis=1);centres/=np.linalg.norm(centres,axis=1)[:,None]
    order=morton(centres);back=np.empty_like(order);back[order]=np.arange(len(order))
    reordered=np.ascontiguousarray(stress.transpose(1,0,2)[order])
    assert reordered[back].transpose(1,0,2).tobytes()==raw
    np.save(out/"permutation.npy",order)
    a=reordered.tobytes();stride=reordered.shape[1]*reordered.shape[2]*8
    block_size=(8*1024*1024//stride)*stride;refs=[];packed_bytes=0
    for i in range(0,len(a),block_size):
        raw_chunk=a[i:i+block_size];key=digest(raw_chunk);packed=encode(raw_chunk,8,"shuffle",6)
        durable_install(out/"objects"/(key+".zst"),packed);refs.append({"sha256":key,"bytes":len(raw_chunk),"packed_sha256":digest(packed)});packed_bytes+=len(packed)
    spatial={"dtype":reordered.dtype.str,"shape":list(reordered.shape),"chunks":refs}
    write(out/"manifest.json",{"source_manifest":r["checkpoints"][-1]["payloads"]["nominal"]["manifest"],"mesh_sha256":mesh.normalized_sha256,"permutation_sha256":digest(order.tobytes()),"field":"stress","layout":"Morton spherical Cartesian face-major","original_raw_sha256":digest(raw),"field_meta":spatial})
    def spatial_loader(ref):
        data=(out/"objects"/(ref["sha256"]+".zst")).read_bytes();assert digest(data)==ref["packed_sha256"]
        raw=decode(data,ref["bytes"],8,"shuffle");assert digest(raw)==ref["sha256"];return raw
    rows=[]
    for i in np.linspace(0,len(centres)-1,16,dtype=int):
        for radius in (2,10,25):
            face_ids=np.flatnonzero(centres@centres[i]>=np.cos(np.deg2rad(radius)))
            original_indices=(np.arange(stress.shape[0])[:,None,None]*stress.shape[1]*3+face_ids[None,:,None]*3+np.arange(3)[None,None,:])
            spatial_indices=(back[face_ids][None,:,None]*stress.shape[0]*3+np.arange(stress.shape[0])[:,None,None]*3+np.arange(3)[None,None,:])
            t=time.perf_counter();old,oldbytes=query(meta,original_indices,lambda ref:block(root,ref)[0]);oldtime=time.perf_counter()-t
            t=time.perf_counter();new,newbytes=query(spatial,spatial_indices,spatial_loader);newtime=time.perf_counter()-t
            assert np.array_equal(old,new) and old.tobytes()==new.tobytes()
            rows.append({"centre_face":int(i),"radius_deg":radius,"faces":len(face_ids),"baseline_bytes_read":oldbytes,"Morton_bytes_read":newbytes,"baseline_s":oldtime,"Morton_s":newtime,"exact":True})
    write(out/"query_benchmarks.json",{"verdict":"PASS_EXACT_SPATIAL_READ","source_checkpoint":r["final_checkpoint"],"original_field_raw_bytes":len(raw),"spatial_packed_bytes":packed_bytes,"baseline_packed_bytes":sum((root/"objects"/v["sha256"][:2]/(v["sha256"]+".zst")).stat().st_size for v in meta["chunks"]),"queries":rows})
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
