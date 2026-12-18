"""Global manufactured midpoint evolution, independent restart and refinement."""
from scaling import *
def main(work):
    mesh=load_canonical_mesh(SOURCE)
    rows=[]
    for name,ll,faces,glob in domains(mesh):
        if not glob:continue
        K,mass,dof,A,_,_,_=assemble(ll,faces,1)
        inv=1/np.sqrt(A.diagonal())
        diagonal=sparse.diags(inv)
        L=(diagonal@A@diagonal).tocsr()
        I=sparse.eye(L.shape[0],format="csr")
        vector=np.sin(np.arange(L.shape[0])*.017)+.2*np.cos(np.arange(L.shape[0])*.049)
        Lv=L@vector;tau=3600.
        def integrate(state,start,target,dt):
            samples=[];clock=start
            while clock<target:
                h=min(dt,target-clock);mid=clock+h/2
                t=time.perf_counter()
                H=I+(h/(2*tau))*L
                M=sparse.diags(1/H.diagonal())
                b=state-(h/(2*tau))*(L@state)+h/tau*(-vector*np.sin(mid/tau)+Lv*np.cos(mid/tau))
                state,solve_s,it=solve(H,b,M)
                samples.append({"dt_s":h,"solve_s":solve_s,"wall_s":time.perf_counter()-t,"iterations":it})
                clock+=h
            return state,samples
        state1,steps1=integrate(vector,0,1,1)
        state60,steps60=integrate(state1,1,60,10)
        state3600,steps3600=integrate(state60,60,3600,60)
        # Actual serialized checkpoint, including all passive extensive owners.
        path=work/f"{name}_actual_60s.z"
        raw=np.concatenate([state60,mass]).astype("<f8").tobytes()
        t=time.perf_counter();path.write_bytes(zlib.compress(raw,3));write_s=time.perf_counter()-t
        t=time.perf_counter();restored=np.frombuffer(zlib.decompress(path.read_bytes()),dtype="<f8");read_s=time.perf_counter()-t
        assert np.array_equal(restored[len(vector):],mass)
        restart,steps_restart=integrate(restored[:len(vector)].copy(),60,3600,60)
        assert np.array_equal(restart,state3600)
        refined,_=integrate(vector,0,1,.5)
        refined,_=integrate(refined,1,60,5)
        refined,steps_refined=integrate(refined,60,3600,30)
        err=float(np.linalg.norm(state3600-vector*np.cos(1))/np.linalg.norm(vector))
        err2=float(np.linalg.norm(refined-vector*np.cos(1))/np.linalg.norm(vector))
        assert err<1e-4 and err2<err and err/err2>3.5
        row={"case":name,"steps_accepted":len(steps1+steps60+steps3600),"steps_rejected":0,
            "seconds":[1,60,3600],"midpoint_error":err,"refined_error":err2,"convergence_ratio":err/err2,
            "checkpoint_raw_bytes":len(raw),"checkpoint_compressed_bytes":path.stat().st_size,"serialize_s":write_s,"deserialize_s":read_s,
            "restart_exact":True,"passive_mass_residual":0.,"segments":[steps1,steps60,steps3600],
            "refined_steps":len(steps_refined),"restart_steps":len(steps_restart),"memory":mem()}
        rows.append(row)
        write(work/"temporal_scaling.json",rows)
    # Weak scaling for vectorized element kernels; each worker receives
    # approximately 2048 SOURCE triangles, disjoint slices of one geometry.
    ll=mesh.vertices_lat_lon;faces=mesh.triangles-1
    weak=[]
    for workers in (1,2,4,8,16):
        subll,subfaces=compact(ll,faces[:2048*workers])
        timings=[]
        for _ in range(3):
            _,_,_,_,a,b,_=assemble(subll,subfaces,workers)
            timings.append({"element_s":a,"scatter_s":b})
        weak.append({"workers":workers,"triangles":len(subfaces),"timings":timings,"memory":mem()})
    write(work/"weak_scaling.json",weak)
if __name__=="__main__":
    main(Path(sys.argv[1]))
