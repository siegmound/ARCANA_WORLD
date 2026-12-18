"""Isolated SOURCE geometry, manufactured spherical P1 performance campaign."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import math
import os
import resource
import sys
import time
import tracemalloc
import zlib
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import cg, LinearOperator
from scipy.spatial import ConvexHull
from arcana_worldsim.r6.shellset_mesh.adapter import load_canonical_mesh
from experiments.plate58_deforming_explore_v1.spherical_exterior import frames_and_cartesian, spherical_element_tangent
from experiments.plate58_deforming_explore_v1.exterior_variational import integrated_viscosity_tensor
from r34_physical import SOURCE

RADIUS=6371000.
D=integrated_viscosity_tensor(1.,1.)
def write(path,data):
    path.write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")
def mem():
    result={"peak_RSS_KiB":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    for line in Path("/proc/self/smaps_rollup").read_text().splitlines():
        if line.startswith(("Rss:","Pss:")):
            key,value,_=line.split()
            result[key[:-1]+"_KiB"]=int(value)
    return result

def io():
    return {k:int(v) for k,v in (line.split(": ") for line in Path("/proc/self/io").read_text().splitlines())}

def element_batch(ll,faces):
    xyz,radial,east,north=frames_and_cartesian(ll)
    x=xyz[faces];u=radial[faces];e=east[faces];n=north[faces]
    a=x[:,1]-x[:,0];b=x[:,2]-x[:,0]
    cross=np.cross(a,b);norm=np.linalg.norm(cross,axis=1)
    normal=cross/norm[:,None]
    normal*=np.where(np.einsum("ij,ij->i",normal,u.mean(axis=1))<0,-1.,1.)[:,None]
    e1=a/np.linalg.norm(a,axis=1)[:,None];e2=np.cross(normal,e1)
    off=x-x[:,0,None,:]
    X=np.einsum("tij,tj->ti",off,e1);Y=np.einsum("tij,tj->ti",off,e2)
    det=X[:,1]*Y[:,2]-X[:,2]*Y[:,1]
    gx=(np.roll(Y,-1,axis=1)-np.roll(Y,1,axis=1))/det[:,None]
    gy=(np.roll(X,1,axis=1)-np.roll(X,-1,axis=1))/det[:,None]
    B=np.zeros((len(faces),3,6))
    for j,direction in enumerate((e,n)):
        tx=np.einsum("tij,tj->ti",direction,e1);ty=np.einsum("tij,tj->ti",direction,e2)
        B[:,0,j::2]=gx*tx
        B[:,1,j::2]=gy*ty
        B[:,2,j::2]=gy*tx+gx*ty
    K=np.einsum("tki,kl,tlj->tij",B,D,B)*abs(det)[:,None,None]/2
    K=(K+K.transpose(0,2,1))/2
    den=1+np.einsum("ij,ij->i",u[:,0],u[:,1])+np.einsum("ij,ij->i",u[:,1],u[:,2])+np.einsum("ij,ij->i",u[:,2],u[:,0])
    area=2*np.arctan2(abs(np.einsum("ij,ij->i",u[:,0],np.cross(u[:,1],u[:,2]))),den)*RADIUS**2
    deficit=abs(abs(det)/2/area-1)
    assert np.all(area>0) and max(deficit)<.02
    return K,area,float(max(deficit))

def assemble(ll,faces,workers):
    chunks=np.array_split(faces,workers)
    start=time.perf_counter()
    if workers==1:
        result=[element_batch(ll,faces)]
    else:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            result=list(pool.map(lambda f:element_batch(ll,f),chunks))
    K=np.concatenate([x[0] for x in result]);area=np.concatenate([x[1] for x in result])
    element_s=time.perf_counter()-start
    start=time.perf_counter()
    dof=(2*faces[:,:,None]+np.arange(2)).reshape(-1,6)
    mat=sparse.coo_matrix((K.reshape(-1),(np.repeat(dof,6,axis=1).ravel(),np.tile(dof,(1,6)).ravel())),shape=(2*len(ll),)*2).tocsr()
    mat.sum_duplicates();mat.eliminate_zeros()
    scatter_s=time.perf_counter()-start
    return K,area,dof,mat,element_s,scatter_s,max(x[2] for x in result)

def compact(ll,faces):
    ids,index=np.unique(faces,return_inverse=True)
    return ll[ids],index.reshape(-1,3)
def domains(mesh):
    ll=mesh.vertices_lat_lon;faces=mesh.triangles-1
    # Nest exact SOURCE triangles by expanding across edge-adjacent faces.
    edge=np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1)
    owner=np.tile(np.arange(len(faces)),3)
    order=np.lexsort((edge[:,1],edge[:,0]))
    assert np.array_equal(edge[order[::2]],edge[order[1::2]])
    adj=[[] for _ in faces]
    for a,b in owner[order].reshape(-1,2):
        adj[a].append(b);adj[b].append(a)
    from collections import deque
    queue=deque([65940]);seen={65940};ordered=[]
    while queue and len(ordered)<8192:
        i=queue.popleft();ordered.append(i)
        for j in sorted(adj[i]):
            if j not in seen:seen.add(j);queue.append(j)
    for count in (32,128,512,1024,2048,8192):
        yield f"regional_{count}",*compact(ll,faces[ordered[:count]]),False
    # Global coarse triangulations use a subset of authentic SOURCE vertices,
    # with convex-hull topology independently checked for full sphere coverage.
    for stride,label in ((10,"global_coarse"),(4,"global_intermediate")):
        mask=((ll[:,0]+90)%stride==0)&((ll[:,1]+180)%stride==0)
        mask|=abs(ll[:,0])==90
        small=ll[mask]
        xyz=frames_and_cartesian(small)[1]
        tri=ConvexHull(xyz).simplices
        yield label,small,tri,True
    yield "global_SOURCE",ll,faces,True

def solve(A,b,M):
    its=0
    def callback(_):
        nonlocal its
        its+=1
    t=time.perf_counter()
    x,info=cg(A,b,M=M,rtol=1e-10,atol=0.,maxiter=500,callback=callback)
    elapsed=time.perf_counter()-t
    assert info==0
    return x,elapsed,its

def bench(name,ll,faces,global_domain,out,workers=1):
    start=time.perf_counter();before=io()
    K,area,dof,A,element_s,scatter_s,deficit=assemble(ll,faces,workers)
    assert len(np.unique(faces))==len(ll)
    if global_domain:
        assert abs(sum(area)/(4*np.pi*RADIUS**2)-1)<1e-10
        edges=np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1)
        _,counts=np.unique(edges,axis=0,return_counts=True)
        assert np.all(counts==2) and len(ll)-len(counts)+len(faces)==2
    parity=[]
    for i in np.linspace(0,len(faces)-1,min(17,len(faces)),dtype=int):
        ref,_=spherical_element_tangent(ll[faces[i]],1.,1.)
        parity.append(float(np.linalg.norm(K[i]-ref)/np.linalg.norm(ref)))
    assert max(parity)<1e-11
    # Manufactured SPD screened tangent. Diagonal similarity normalization
    # controls the numerical condition independently of resolution.
    d=A.diagonal()
    assert min(d)>0
    inv=1/np.sqrt(d)
    scale=sparse.diags(inv)
    normalized=(scale@A@scale).tocsr()
    H=(sparse.eye(len(d),format="csr")+.25*normalized).tocsr()
    t=time.perf_counter();M=sparse.diags(1/H.diagonal());pc=time.perf_counter()-t
    exact=np.sin(np.arange(len(d))*.017)+.2*np.cos(np.arange(len(d))*.049)
    rhs=H@exact
    x,solve_s,it=solve(H,rhs,M)
    rel=float(np.linalg.norm(x-exact)/np.linalg.norm(exact))
    res=float(np.linalg.norm(H@x-rhs)/np.linalg.norm(rhs))
    assert max(rel,res)<1e-9
    # Matrix-free element scatter reproduces the same normalized operator.
    def matvec(v):
        q=inv*v
        local=np.einsum("tij,tj->ti",K,q[dof])
        return v+.25*inv*np.bincount(dof.ravel(),weights=local.ravel(),minlength=len(v))
    mf=LinearOperator(H.shape,matvec=matvec,dtype=float)
    mf_def=float(np.linalg.norm(mf@exact-rhs)/np.linalg.norm(rhs));assert mf_def<1e-11
    xm,ms,mi=solve(mf,rhs,M);assert np.linalg.norm(xm-exact)/np.linalg.norm(exact)<1e-9
    dense=None
    if len(d)<=700:
        t=time.perf_counter();xd=np.linalg.solve(H.toarray(),rhs);ds=time.perf_counter()-t
        dense={"wall_s":ds,"bytes":len(d)**2*8,"error":float(np.linalg.norm(xd-exact)/np.linalg.norm(exact))}
        assert dense["error"]<1e-9
    # Explicit passive extensive mass support stays on each spherical cell.
    # No physical material properties are assigned to global manufactured data.
    mass=area.copy();mass_total=float(sum(mass))
    checkpoint_seconds=[];snapshots=[]
    for k in range(3):
        t=time.perf_counter()
        raw=np.concatenate([x,mass]).astype("<f8").tobytes()
        compressed=zlib.compress(raw,3)
        file=out/f"{name}_checkpoint_{k}.z"
        file.write_bytes(compressed)
        written=time.perf_counter()-t
        t=time.perf_counter();reconstructed=np.frombuffer(zlib.decompress(file.read_bytes()),dtype="<f8")
        read_s=time.perf_counter()-t
        assert np.array_equal(reconstructed,np.concatenate([x,mass]))
        checkpoint_seconds.append({"write_s":written,"read_s":read_s,"raw_bytes":len(raw),"compressed_bytes":len(compressed)})
    # Actual temporal cost: manufactured exact solution to a semi-discrete
    # update, with independently known endpoint and conservative passive mass.
    temporal=[]
    if global_domain:
        state=x.copy();clock=0.;steps=0
        for target,dt in ((1.,1.),(60.,10.),(3600.,60.)):
            t=time.perf_counter();cost=0.;iterations=0
            while clock<target:
                h=min(dt,target-clock);nxt=clock+h
                expected=exact*np.cos(nxt/3600.)
                # Implicit numerical update with known discrete forcing.
                # It is a computational forcing, independent of ARCANA laws.
                b=H@expected+state-exact*np.cos(clock/3600.)
                state,seconds,ni=solve(H,b,M)
                cost+=seconds;iterations+=ni;clock=nxt;steps+=1
                assert np.linalg.norm(state-expected)/np.linalg.norm(expected)<1e-8
            temporal.append({"target_s":target,"clock_s":clock,"steps_cumulative":steps,"solve_s":cost,"wall_s":time.perf_counter()-t,"iterations":iterations,"mass_residual":float(abs(sum(mass)-mass_total)/mass_total),"state_error":float(np.linalg.norm(state-exact*np.cos(clock/3600.))/np.linalg.norm(exact))})
        restored=np.frombuffer(np.concatenate([state,mass]).astype("<f8").tobytes(),dtype="<f8")
        assert np.array_equal(restored[:len(d)],state)
    after=io()
    return {"case":name,"scope":"MANUFACTURED_COMPUTATIONAL_P1","triangles":len(faces),"nodes":len(ll),"dof":len(d),"depth_samples":0,"constitutive_evaluations":len(faces),"workers":workers,"nnz":A.nnz,"matrix_dimensions":list(A.shape),"csr_bytes":A.data.nbytes+A.indices.nbytes+A.indptr.nbytes,"element_bytes":K.nbytes,"element_s":element_s,"scatter_s":scatter_s,"preconditioner_s":pc,"solve_s":solve_s,"iterations":it,"matrix_free_s":ms,"matrix_free_iterations":mi,"matrix_free_error":mf_def,"dense":dense,"reference_element_error":max(parity),"area_deficit":deficit,"area_total_m2":float(sum(area)),"residual":res,"solution_error":rel,"checkpoint":checkpoint_seconds,"temporal":temporal,"allocated_explicit_bytes":K.nbytes+area.nbytes+dof.nbytes+A.data.nbytes+A.indices.nbytes+A.indptr.nbytes+H.data.nbytes+H.indices.nbytes+H.indptr.nbytes,"memory":mem(),"io_delta":{k:after[k]-before[k] for k in before},"wall_s":time.perf_counter()-start}

def main(output):
    t=time.perf_counter();mesh=load_canonical_mesh(SOURCE);read_s=time.perf_counter()-t
    rows=[];parallel=[]
    for name,ll,faces,glob in domains(mesh):
        row=bench(name,ll,faces,glob,output)
        rows.append(row)
        write(output/"scaling.json",{"source_geometry_sha256":mesh.normalized_sha256,"geometry_load_s":read_s,"rows":rows,"parallel":parallel})
        print(name,row["triangles"],row["wall_s"],flush=True)
        if name in ("regional_2048","regional_8192","global_SOURCE"):
            # Strong scaling of element assembly on the very same geometry.
            for workers in (1,2,4,8,16):
                _,_,_,_,a,b,_=assemble(ll,faces,workers)
                parallel.append({"case":name,"workers":workers,"triangles":len(faces),"element_s":a,"scatter_s":b,"memory":mem()})
            write(output/"scaling.json",{"source_geometry_sha256":mesh.normalized_sha256,"geometry_load_s":read_s,"rows":rows,"parallel":parallel})
if __name__=="__main__":
    main(Path(sys.argv[1]))
