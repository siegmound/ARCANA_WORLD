"""AMR convergence on isotropically refined bases, with a sparse block solve."""
from env import CON,Executor,Path,save
from manufactured import uniform,local,screen,pressure,AXES,basis,quadrature
from g48_sparse import reduced
import numpy as np
import sys
import time
import resource
from scipy import sparse as sp
from scipy.sparse.linalg import LinearOperator,minres,splu,spsolve

C=CON["G48"]


def region(c):
    return "refined" if c.patch==0 and max(c.bounds[:2,1])<=0 else "background"


def amr(n):
    return [child for cell in uniform((n,n,n))
            for child in (cell.children() if region(cell)=="refined" else [cell])]


def regional(d,cells,state):
    z,w=quadrature(12)
    N,Q=basis(z,2)[0],basis(z,1)[0]
    n,k=d["nv"],d["npres"]
    u,p,lam=state[:n],state[n:n+k],state[n+k:n+k+d["nl"]]
    z0,w0=np.polynomial.legendre.leggauss(48)
    r0=1.5+.5*z0
    offset=(w0*r0**4)@np.cos(np.pi*(r0-1))/sum(w0*r0**4)
    values={r:np.zeros((3,2)) for r in ("refined","background")}
    indicators=[]
    for i,c in enumerate(cells):
        X,J=c.map(z)
        weight=w*np.linalg.det(J)
        r=np.linalg.norm(X,axis=1)
        local_u=N@(d["C"][d["maps"][i]]@u[:-3].reshape(-1,3))+np.cross(u[-3:],X)
        true_u=(np.cos(np.pi*(r-1))-offset)[:,None]*np.cross(AXES[2],X)
        local_p=Q@(d["Cp"][d["pmaps"][i]]@p)
        true_p=pressure(X)
        eu=weight@np.sum((local_u-true_u)**2,axis=1)
        ep=weight@((local_p-true_p)**2)
        values[region(c)][:2]+=[[eu,weight@np.sum(true_u**2,axis=1)],[ep,weight@(true_p**2)]]
        indicators.append(dict(cell=i,patch=c.patch,bounds=c.bounds.tolist(),region=region(c),
                               u_error_squared=eu,p_error_squared=ep))
    ldg=d["Lift"]@lam
    faces=[]
    for i,(E,_,_,mu,wf,norm,X) in enumerate(d["face_data"]):
        cell,side=d["faces"][i]
        truth=pressure(X)
        delta=mu@ldg[4*i:4*i+4]-truth
        err=wf@(delta**2)
        values[region(cells[cell])][2]+=[err,wf@(truth**2)]
        faces.append(dict(face=i,cell=cell,side=side,reaction_error_squared=err))
    return ({key:dict(zip(("velocity","pressure","reaction"),np.sqrt(v[:,0]/v[:,1])))
             for key,v in values.items()},indicators,faces)


def block_solve(report):
    def solve(d,op,rhs,W):
        nv,nq,nl=d["nv"],d["npres"],d["nl"]
        p=splu(d["Mp"].tocsc())
        normal=splu(d["Ml"].tocsc())
        gauge_scale=np.maximum(np.sum(op[-4:,:-4].power(2),axis=1).A.ravel(),1e-8)
        def apply(z):
            return np.r_[W.solve(z[:nv]),p.solve(z[nv:nv+nq]),normal.solve(z[nv+nq:nv+nq+nl]),
                         z[-4:]/gauge_scale]
        P=LinearOperator(op.shape,matvec=apply,dtype=float)
        cycles=[]
        current=np.zeros(len(rhs))
        start=time.monotonic()
        iterations=0
        # Residual correction obtains the frozen original tolerance even when the
        # preconditioned stopping criterion terminates early.
        for maxcycles in range(3):
            residue=rhs-op@current
            count=0
            def tick(x):
                nonlocal count
                count+=1
            step,info=minres(op,residue,M=P,rtol=1e-13,
                             maxiter=C["max_krylov_iterations"]-iterations,callback=tick)
            current+=step
            iterations+=count
            error=np.linalg.norm(op@current-rhs)/np.linalg.norm(rhs)
            cycles.append(dict(iterations=count,info=info,original_relative=error))
            if error<=C["invariant_tol"] or iterations>=C["max_krylov_iterations"]:
                break
        report.update(cycles=cycles,wall=time.monotonic()-start,
                      velocity_factor_nnz=W.nnz,pressure_factor_nnz=p.nnz,normal_factor_nnz=normal.nnz,
                      rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,scope="factor velocity and mass blocks only")
        if nv<2000:
            oracle=spsolve(op,rhs)
            report["small_direct_solution_relative"]=np.linalg.norm(current-oracle)/np.linalg.norm(oracle)
        return current
    return solve


def evaluate(dest,base,q):
    cells=amr(base)
    if len(cells)>C["max_cells"]:
        raise ValueError("MESH_BUDGET")
    with Executor(local,16,3*len(cells),seconds=C["seconds_per_operator"]) as ex:
        d=reduced(cells,q,ex)
    performance={}
    saved={}
    def capture(K,x,rhs):
        saved.update(x=x,K=K,rhs=rhs)
    result=screen(d,cells,block_solve(performance),capture)
    if saved:
        areas,cell_indicators,face_indicators=regional(d,cells,saved["x"])
        result.update(regional=areas,cell_indicators=cell_indicators,face_indicators=face_indicators)
        if base==2 and q==16:
            op=saved["K"].tocsr()
            np.savez_compressed(dest/"mpi_fixture.npz",indptr=op.indptr,indices=op.indices,data=op.data,
                                shape=op.shape,serial_solution=saved["x"],rhs=saved["rhs"])
    result.update(block=performance,base=base,q=q,h_max_chart=2/base)
    return result


def run(dest):
    results={}
    for base,q in ((2,16),(2,18),(4,16)):
        t=time.monotonic()
        try:
            row=evaluate(dest,base,q)
        except Exception as exc:
            row=dict(finite_pass=False,error=repr(exc))
        row["seconds"]=time.monotonic()-t
        results[(base,q)]=row
        save(dest/f"base_{base}_q{q}.json",row)
        print(base,q,row.get("finite_pass"),row.get("error"),flush=True)
    a,b,c=[results[key] for key in ((2,16),(2,18),(4,16))]
    rates={}
    error_fields={"velocity":"velocity_L2","pressure":"pressure_L2","reaction":"reaction_L2",
                  "reaction_Hminus16":"reaction_Hminus16"}
    if all(r.get("finite_pass") for r in (a,b,c)):
        for local_name,key in error_fields.items():
            rates[local_name]=np.log2(a[key]/c[key])
        qcheck=max(abs(a[key]-b[key])/max(abs(a[key]),1e-15)
                   for key in (*error_fields.values(),"DG_residual","beta_L2"))
        regions=all(c["regional"][r][f]<a["regional"][r][f]
                    for r in a["regional"] for f in a["regional"][r])
        amr_pass=(qcheck<=C["max_q_relative_difference"] and regions and c["DG_residual"]<a["DG_residual"]
                  and all(rates[k]>=v for k,v in C["min_finest_log2_rate"].items()))
    else:
        qcheck=None
        regions=amr_pass=False
    save(dest/"gate.json",dict(rates=rates,quadrature_relative=qcheck,region_all_decrease=regions,mpi_admitted=amr_pass,
                               prior_R4_AMR_verdict="preserved failed",native_ASPECT=False))


if __name__=="__main__":
    run(Path(sys.argv[1]))
