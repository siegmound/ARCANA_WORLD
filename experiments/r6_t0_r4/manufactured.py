"""Finite G48 qualification with independently prescribed pressure and reaction."""
from context import CON, Executor, Path, save
from g48_sparse import (volume,boundary,reduced,Cell,mesh,quadrature,basis,AXES,action)
import itertools
import sys
import time
import numpy as np
from scipy import sparse as sp
from scipy.sparse.linalg import splu,spsolve,eigsh,LinearOperator

C=CON["G48"]


def pressure(X):
    return X[:,2]+.2*(np.sum(X**2,axis=1)-93/35)


def gradient(X):
    return AXES[2]+.4*X


def local(payload):
    cell,q,side=payload
    return volume(cell,q,gradient) if side is None else boundary(cell,q,side)


def uniform(shape):
    nx,ny,nr=shape
    axes=[np.linspace(-1,1,nx+1),np.linspace(-1,1,ny+1),np.linspace(0,1,nr+1)]
    level=max(int(np.log2(n)) for n in shape)
    intervals=[list(zip(x,x[1:])) for x in axes]
    return [Cell(k,b,level) for k in range(6) for b in itertools.product(*intervals)]


def normalized(a,b):
    return np.linalg.norm(a)/max(np.linalg.norm(b),1)


def integrate_errors(d,cells,state):
    from scipy.special import sph_harm_y
    nv,npres=d["nv"],d["npres"]
    u,p,lam=state[:nv],state[nv:nv+npres],state[nv+npres:]
    nodal=u[:-3].reshape(-1,3)
    z,w=quadrature(12)
    N=basis(z,2)[0]
    Q=basis(z,1)[0]
    rg,wg=np.polynomial.legendre.leggauss(48)
    rg=1.5+.5*rg
    offset=(wg*rg**4)@np.cos(np.pi*(rg-1))/sum(wg*rg**4)
    err=np.zeros((3,2))
    for i,cell in enumerate(cells):
        X,J=cell.map(z)
        r=np.linalg.norm(X,axis=1)
        weights=w*np.linalg.det(J)
        exact_u=(np.cos(np.pi*(r-1))-offset)[:,None]*np.cross(AXES[2],X)
        numerical=N@(d["C"][d["maps"][i]]@nodal)+np.cross(u[-3:],X)
        exact_p=pressure(X)
        num_p=Q@(d["Cp"][d["pmaps"][i]]@p)
        err[0]+=[weights@np.sum((numerical-exact_u)**2,axis=1),weights@np.sum(exact_u**2,axis=1)]
        err[1]+=[weights@((num_p-exact_p)**2),weights@(exact_p**2)]
    dl=d["Lift"]@lam
    force,moment,expected_force,expected_moment=np.zeros((4,3))
    work=0.
    test=np.sin(np.arange(nv)+.234)
    errv={1:[],2:[]}
    for i,(E,_,H,mu,wf,n,X) in enumerate(d["face_data"]):
        l=mu@dl[4*i:4*i+4]
        e=pressure(X)
        err[2]+=[wf@((l-e)**2),wf@(e**2)]
        r=1 if d["faces"][i][1]==0 else 2
        errv[r].append((X,wf,l-e,e))
        traction=-l[:,None]*n
        exact_traction=-e[:,None]*n
        force+=wf@traction
        expected_force+=wf@exact_traction
        moment+=wf@np.cross(X,traction)
        expected_moment+=wf@np.cross(X,exact_traction)
        work-=np.dot(l*wf,H@(E@test))
    dual=np.zeros(2)
    for radius,sets in errv.items():
        X,wf,diff,exact=[np.concatenate([a[j] for a in sets],axis=0) for j in range(4)]
        phi=np.arctan2(X[:,1],X[:,0])
        theta=np.arccos(np.clip(X[:,2]/radius,-1,1))
        fields=np.stack([diff,exact],axis=1)
        mass=wf@(fields**2)
        retained=np.zeros(2)
        W=wf[:,None]*fields/radius
        for degree in range(17):
            m=np.arange(-degree,degree+1)[:,None]
            Y=sph_harm_y(degree,m,theta[None,:],phi[None,:])
            band=np.sum(abs(Y.conj()@W)**2,axis=0)
            retained+=band
            dual+=band/np.sqrt(1+degree*(degree+1)/radius**2)
        dual+=np.maximum(0,mass-retained)/np.sqrt(1+17*18/radius**2)
    reaction=-d["Dc"].T@lam
    return dict(velocity_L2=np.sqrt(err[0,0]/err[0,1]),pressure_L2=np.sqrt(err[1,0]/err[1,1]),
                reaction_L2=np.sqrt(err[2,0]/err[2,1]),reaction_Hminus16=np.sqrt(dual[0]/dual[1]),
                expected_force=expected_force.tolist(),expected_moment=expected_moment.tolist(),
                traction_force=force.tolist(),traction_moment=moment.tolist(),
                physical_force_error=normalized(force-expected_force,expected_force),
                physical_moment_error=normalized(moment-expected_moment,expected_force),
                force_transfer=normalized(reaction[:-3].reshape(-1,3).sum(axis=0)-force,reaction),
                moment_transfer=normalized(reaction[-3:]-moment,reaction),
                virtual_work=abs(test@reaction-work)/max(abs(work),abs(test@reaction),1),
                total_force_relative=normalized(force+d["F"][:-3].reshape(-1,3).sum(axis=0),expected_force))


def screen(d,cells,solver=None,on_state=None):
    A,M,B,D,Mp,Ml,F=[d[k] for k in ("A","M","B","Dc","Mp","Ml","F")]
    n,nq=d["nv"],d["npres"]
    J=sp.vstack((B,D),format="csr")
    G=sp.block_diag((M[-3:],sp.csr_matrix(d["pint"][None,:]),sp.csr_matrix((0,d["nl"]))),format="csr")
    K=sp.bmat([[A,J.T],[J,None]],format="csc")
    rhs=np.r_[F,np.zeros(J.shape[0])]
    invariants={"green":normalized(J.T@np.ones(J.shape[0]),J.data),
                "rigid_kernel":normalized(K[:,:n][:,-3:].data,K.data),
                "torque_compatibility":normalized(F[-3:],F)}
    row=dict(invariants=invariants,min_det=d["min_det"],cells=len(cells),shape=list(K.shape),
             hanging_velocity_nodes=len(d["hanging"]))
    if min(d["min_det"],1)<=0 or max(invariants.values())>C["geometry_rotation_balance_residual"]:
        return {**row,"stop":"GEOMETRY_GREEN_OR_KERNEL"}
    if len(cells)<=48:
        from stability import metric,fraction
        arrays=[a.toarray() for a in (A,M,B,D,Mp,Ml)]
        spec=metric(*arrays)
        wf=np.concatenate([x[4] for x in d["face_data"]])
        X=np.concatenate([x[6] for x in d["face_data"]])
        traces=sp.block_diag([sp.csr_matrix(x[3]) for x in d["face_data"]])@d["Lift"]
        H,_=fraction(X,wf,traces.toarray(),Ml.toarray(),16)
        natural=metric(*arrays[:-1],H)
        beta,null=spec["beta"],spec["nullity"]
        row.update(beta_Hminus16=natural["beta"],natural_nullity=natural["nullity"])
    else:
        W=splu((A+M).tocsc())
        S=LinearOperator((J.shape[0],)*2,matvec=lambda x:J@W.solve(J.T@x),dtype=float)
        D0=sp.block_diag((Mp,Ml)).tocsc()
        opts=dict(M=D0,tol=1e-10,maxiter=2500,return_eigenvectors=False,
                  v0=np.sin(np.arange(J.shape[0])+.234))
        spectrum=sorted(eigsh(S,k=4,which="SM",**opts))
        top=eigsh(S,k=1,which="LM",**opts)[0]
        # The assembled constant null vector is tested independently to 1e-10.
        # Classifying numerical Schur Ritz zeros uses a residual-scale floor.
        null=sum(abs(x)<=max(1e-14*top,0.) for x in spectrum)
        beta=float(np.sqrt(spectrum[1])) if spectrum[1]>0 else 0.
        row.update(schur_small_eigenvalues=[float(x) for x in spectrum],
                   beta_Hminus16_lower_bound=beta)
    row.update(beta_L2=beta,nullity=null)
    if null!=1 or beta<C["beta_min"] or row.get("natural_nullity",1)!=1:
        return {**row,"stop":"JOINT_STABILITY"}
    aug=sp.bmat([[K,G.T],[G,None]],format="csc")
    rhs_aug=np.r_[rhs,np.zeros(4)]
    x=spsolve(aug,rhs_aug) if solver is None else solver(d,aug,rhs_aug,W)
    state=x[:-4]
    if not np.isfinite(state).all():
        return {**row,"stop":"NONFINITE"}
    u=state[:n]
    test=np.sin(np.arange(len(state))+.73)
    invariants.update(original=normalized(K@state-rhs,rhs),gauge=normalized(G@state,G.data),
                      gauge_reaction=normalized(G.T@x[-4:],rhs),
                      local_action=normalized(action(d,test)-K@test,K@test))
    row["DG_residual"]=normalized(d["D"]@u,u)
    row.update(integrate_errors(d,cells,state))
    for key in ("force_transfer","moment_transfer","virtual_work","total_force_relative"):
        invariants[key]=row[key]
    row["finite_pass"]=max(invariants.values())<=C["geometry_rotation_balance_residual"]
    if on_state is not None:
        on_state(aug,x,rhs_aug)
    return row


def run(dest):
    data={}
    names={}
    for family in ("radial","tangential","isotropic","AMR"):
        names[family]=[]
        for s in C[family]:
            name=("base" if s==6 or s==[1,1,1]
                  else f"amr_{s}" if family=="AMR" else "uniform_"+"x".join(map(str,s)))
            names[family].append(name)
            if name in data:
                continue
            cells=mesh(s) if family=="AMR" else uniform(s)
            began=time.monotonic()
            try:
                with Executor(local,16,3*len(cells),seconds=C["seconds_per_mesh"]) as ex:
                    assembly=reduced(cells,C["q"],ex)
                row=screen(assembly,cells)
            except Exception as exc:
                row=dict(cells=len(cells),error=repr(exc),finite_pass=False)
            row.update(seconds=time.monotonic()-began,mesh=name)
            data[name]=row
            save(dest/(name+".json"),row)
            print(name,row.get("finite_pass"),row.get("error"),flush=True)
    rates={}
    fields=("velocity_L2","pressure_L2","reaction_L2","reaction_Hminus16","DG_residual")
    for family,series in names.items():
        rates[family]={}
        for field in fields:
            values=[data[n].get(field) for n in series]
            if all(v is not None and v>0 for v in values):
                rates[family][field]=[float(np.log2(a/b)) for a,b in zip(values,values[1:])]
    iso=rates["isotropic"]
    amr=rates["AMR"]
    passed=(all(v.get("finite_pass") for v in data.values())
            and all(iso.get(k+"_L2",[0])[-1]>=v for k,v in C["isotropic_finest_rate"].items())
            and all(min(amr.get(k,[0]))>0 for k in ("velocity_L2","pressure_L2","reaction_L2","DG_residual")))
    save(dest/"campaign.json",{"families":names,"error_log2_ratios":rates,"MPI_admitted":passed,
                               "distinct_meshes":len(data)})


if __name__=="__main__":
    run(Path(sys.argv[1]))
