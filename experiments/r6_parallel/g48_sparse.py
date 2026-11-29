"""Sparse assembled G48 Stokes blocks with deterministic constrained scatter."""
from local import Executor, Task
from setup import CONTRACT, metrics, save, Path
from g48_geometry import AXES, Cell, basis, frame, mesh
from g48_operator import quadrature
import cProfile
import itertools
from functools import lru_cache
import sys
import time
import numpy as np
from scipy import sparse as sp
from scipy.sparse.linalg import LinearOperator, eigsh, splu, spsolve


def restrictions(cells, degree):
    grid=np.linspace(-1,1,degree+1)
    local=list(itertools.product(grid,repeat=3))
    lookup,points,maps={},[],[]
    for cell in cells:
        values=[]
        for point in cell.map(local)[0]:
            key=tuple(np.round(point,12))
            if key not in lookup:
                lookup[key]=len(points)
                points.append(point)
            values.append(lookup[key])
        maps.append(np.array(values))
    points=np.array(points)
    radius=np.linalg.norm(points,axis=1)-1
    candidates={}
    for k,cell in enumerate(cells):
        a,b,n=frame(cell.patch)
        denominator=points@n
        ix=np.flatnonzero(denominator>0)
        logical=np.c_[points[ix]@a/denominator[ix],points[ix]@b/denominator[ix],radius[ix]]
        width=cell.bounds[:,1]-cell.bounds[:,0]
        coord=2*(logical-cell.bounds[:,0])/width-1
        include=(np.max(abs(coord),axis=1)<=1+1e-10)
        include &= np.min(abs(abs(coord)-1),axis=1)<=1e-9
        include &= ~np.all(np.min(abs(coord[:,:,None]-grid),axis=2)<1e-9,axis=1)
        volume=np.prod(width)
        for i,u in zip(ix[include],coord[include]):
            if i not in candidates or candidates[i][0]<volume:
                candidates[i]=(volume,k,u)
    free={i:j for j,i in enumerate(i for i in range(len(points)) if i not in candidates)}
    @lru_cache(maxsize=None)
    def row(i, trail=()):
        if i in trail:
            raise ValueError("HANGING_CYCLE")
        if i in free:
            return {free[i]:1.}
        _,k,u=candidates[i]
        weights=basis(u[None,:],degree)[0][0]
        result={}
        for point,w in zip(maps[k],weights):
            if abs(w)<=1e-13:
                continue
            for j,s in row(point,trail+(i,)).items():
                result[j]=result.get(j,0.)+w*s
        return result
    triplets=[(i,j,w) for i in range(len(points)) for j,w in row(i).items() if w]
    i,j,w=zip(*triplets)
    constraint=sp.csr_matrix((w,(i,j)),shape=(len(points),len(free)))
    if np.max(abs(constraint.sum(axis=1).A.ravel()-1))>1e-10:
        raise ValueError("PARTITION_UNITY")
    return constraint,maps,candidates


@lru_cache(maxsize=2)
def shapes(q):
    z,w=quadrature(q)
    n,dn=basis(z,2)
    Q=basis(z,1)[0]
    return z,w,n,dn,Q


def volume(cell,q,additional_force=None):
    z,w,N,dN,Q=shapes(q)
    X,J=cell.map(z)
    det=np.linalg.det(J)
    weights=w*det
    grad=np.einsum("qni,qij->qnj",dN,np.linalg.inv(J))
    k=np.zeros((27,3,27,3))
    dot=np.einsum("qia,qja,q->ij",grad,grad,weights)
    for a in range(3):
        for b in range(3):
            k[:,a,:,b]=np.einsum("qi,qj,q->ij",grad[:,:,b],grad[:,:,a],weights)+(dot if a==b else 0)
    A=np.zeros((84,84))
    A[:81,:81]=k.reshape(81,81)
    V=velocity(N,X)
    M=np.einsum("qia,qja,q->ij",V,V,weights)
    B=np.zeros((8,84))
    B[:,:81]=-np.einsum("qi,qj,q->ij",Q,grad.reshape(len(z),81),weights)
    Mp=np.einsum("qi,qj,q->ij",Q,Q,weights)
    r=np.linalg.norm(X,axis=1)
    f=(np.pi**2*np.cos(np.pi*(r-1))+4*np.pi*np.sin(np.pi*(r-1))/r)[:,None]*np.cross(AXES[2],X)
    if additional_force is not None:
        f+=additional_force(X)
    F=np.einsum("qia,qa,q->i",V,f,weights)
    return A,M,B,Mp,F,Q.T@weights,float(min(det))


def velocity(N,X):
    V=np.zeros((len(X),84,3))
    for a in range(3):
        V[:,a:81:3,a]=N
        V[:,81+a,:]=np.cross(AXES[a],X)
    return V


def boundary(cell,q,side):
    z2,w2=quadrature(q,2)
    z=np.c_[z2,np.full(len(z2),2*side-1)]
    X,J=cell.map(z)
    area=np.cross(J[:,:,0],J[:,:,1])
    norm=np.linalg.norm(area,axis=1)
    normal=area/norm[:,None]*(2*side-1)
    weights=w2*norm
    H=np.einsum("qia,qa->qi",velocity(basis(z,2)[0],X),normal)
    mu=basis(z,1)[0][:,side::2]
    D=np.einsum("qi,qj,q->ij",mu,H,weights)
    Ml=np.einsum("qi,qj,q->ij",mu,mu,weights)
    return D,Ml,H,mu,weights,normal,X


def item(payload):
    cell,q,side=payload
    return volume(cell,q) if side is None else boundary(cell,q,side)


def local_lift(C):
    return sp.block_diag((sp.kron(C,sp.eye(3),format="csr"),sp.eye(3)),format="csr")


def reduced(cells,q,executor):
    C,maps,hanging=restrictions(cells,2)
    Cp,pmaps,_=restrictions(cells,1)
    nv,npres=3*C.shape[1]+3,Cp.shape[1]
    faces=[(i,side) for i,c in enumerate(cells) for side in range(2) if abs(c.bounds[2,side]-side)<1e-12]
    Lift=sp.vstack([Cp[pmaps[i][side::2]] for i,side in faces],format="csr")
    Lift.eliminate_zeros()
    Lift=Lift[:,np.unique(Lift.indices)]
    nl=Lift.shape[1]
    A=sp.csr_matrix((nv,nv))
    M=A.copy()
    B=sp.csr_matrix((npres,nv))
    Mp=sp.csr_matrix((npres,npres))
    D=sp.csr_matrix((4*len(faces),nv))
    F=np.zeros(nv)
    pint=np.zeros(npres)
    min_det=np.inf
    face_data=[]
    cell_data=[]
    tasks=[Task(("volume",i),(cell,q,None)) for i,cell in enumerate(cells)]
    tasks.extend(Task(("face",i,side),(cells[i],q,side)) for i,side in faces)
    rows=executor.map(tasks)
    for i,(_,out) in zip(range(len(cells)),rows):
        E=local_lift(C[maps[i]])
        Ep=Cp[pmaps[i]]
        a,m,b,mp,f,p,j=out
        A+=E.T@sp.csr_matrix(a)@E
        M+=E.T@sp.csr_matrix(m)@E
        B+=Ep.T@sp.csr_matrix(b)@E
        Mp+=Ep.T@sp.csr_matrix(mp)@Ep
        F+=E.T@f
        pint+=Ep.T@p
        min_det=min(min_det,j)
        cell_data.append((E,Ep,a,b))
    ds=[]
    masses=[]
    for (i,side),(_,out) in zip(faces,rows,strict=True):
        d,ml,H,mu,w,normal,X=out
        E=local_lift(C[maps[i]])
        ds.append(sp.csr_matrix(d)@E)
        masses.append(ml)
        face_data.append((E,d,H,mu,w,normal,X))
    D=sp.vstack(ds,format="csr")
    Ml0=sp.block_diag([sp.csr_matrix(m) for m in masses],format="csr")
    Dc=Lift.T@D
    Ml=Lift.T@Ml0@Lift
    return locals()


def action(d,state):
    nv,npres=d["nv"],d["npres"]
    u,p,lam=state[:nv],state[nv:nv+npres],state[nv+npres:]
    node=np.zeros(nv)
    pressure=np.zeros(npres)
    normal=np.zeros(d["D"].shape[0])
    discontinuous=d["Lift"]@lam
    for E,Ep,A,B in d["cell_data"]:
        local_u=E@u
        node+=E.T@(A@local_u+B.T@(Ep@p))
        pressure+=Ep.T@(B@local_u)
    for i,(E,D,*_) in enumerate(d["face_data"]):
        face=slice(4*i,4*i+4)
        node+=E.T@(D.T@discontinuous[face])
        normal[face]=D@E@u
    return np.r_[node,pressure,d["Lift"].T@normal]


def diagnostic(d,cells,spectrum=True):
    A,M,B,Mp,Dc,Ml,F=[d[k] for k in ("A","M","B","Mp","Dc","Ml","F")]
    nv,npres=d["nv"],d["npres"]
    J=sp.vstack((B,Dc),format="csr")
    G=sp.block_diag((M[-3:],sp.csr_matrix(d["pint"][None,:]),sp.csr_matrix((0,d["nl"]))),format="csr")
    K=sp.bmat([[A,J.T],[J,None]],format="csc")
    aug=sp.bmat([[K,G.T],[G,None]],format="csc")
    rhs=np.r_[F,np.zeros(J.shape[0])]
    residual={}
    g=np.ones(J.shape[0])
    residual["green"]=np.linalg.norm(J.T@g)/max(sp.linalg.norm(J),1)
    residual["rotation"]=np.linalg.norm(J[:,-3:].data)/max(sp.linalg.norm(K),1)
    residual["torque_compatibility"]=np.linalg.norm(F[-3:])/max(np.linalg.norm(F),1)
    out={"min_det":d["min_det"],"dofs":list(K.shape),"nnz":K.nnz,
         "hanging_velocity_nodes":len(d["hanging"])}
    if not all(v<=1e-10 for v in residual.values()) or d["min_det"]<=0:
        return {**out,"residuals":residual,"pass":False}
    if spectrum:
        if len(cells)<=48:
            from stability import fraction,metric
            row=metric(A.toarray(),M.toarray(),B.toarray(),Dc.toarray(),Mp.toarray(),Ml.toarray())
            out.update(beta_L2=row["beta"],nullity=row["nullity"])
            weights=np.concatenate([v[4] for v in d["face_data"]])
            points=np.concatenate([v[6] for v in d["face_data"]])
            trace=sp.block_diag([sp.csr_matrix(v[3]) for v in d["face_data"]],format="csr")@d["Lift"]
            natural,_=fraction(points,weights,trace.toarray(),Ml.toarray(),16)
            norm_row=metric(A.toarray(),M.toarray(),B.toarray(),Dc.toarray(),Mp.toarray(),natural)
            out.update(beta_Hminus16=norm_row["beta"],nullity_Hminus16=norm_row["nullity"])
        else:
            W=splu((A+M).tocsc())
            schur=LinearOperator((J.shape[0],)*2,matvec=lambda x:J@W.solve(J.T@x),dtype=float)
            try:
                vals=eigsh(schur,k=3,M=sp.block_diag((Mp,Ml)).tocsc(),which="SM",
                           tol=1e-9,maxiter=1500,return_eigenvectors=False,v0=np.sin(np.arange(J.shape[0])+.23))
                out.update(schur_small_eigenvalues=sorted(vals.tolist()),
                           beta_L2=float(np.sqrt(sorted(vals)[1])),nullity=int(sum(abs(vals)<1e-14)))
            except Exception as exc:
                out["spectrum_error"]=repr(exc)
        if out.get("beta_L2",0)<1e-8 or out.get("nullity")!=1:
            return {**out,"residuals":residual,"pass":False}
    x=spsolve(aug,np.r_[rhs,np.zeros(4)])
    state=x[:-4]
    u=state[:nv]
    lam=state[nv+npres:]
    traction_dg=d["Lift"]@lam
    reaction=-Dc.T@lam
    trial=np.sin(np.arange(K.shape[1])+.73)
    residual["local_action"]=np.linalg.norm(action(d,trial)-K@trial)/max(np.linalg.norm(K@trial),1)
    residual["original"]=np.linalg.norm(K@state-rhs)/max(np.linalg.norm(rhs),1)
    residual["old_DG"]=np.linalg.norm(d["D"]@u)/max(np.linalg.norm(u),1)
    residual["gauge"]=np.linalg.norm(G.T@x[-4:])/max(np.linalg.norm(rhs),1)
    test=np.sin(np.arange(nv)+.234)
    force,moment,work=np.zeros(3),np.zeros(3),0.
    for i,(E,_,H,mu,w,normal,X) in enumerate(d["face_data"]):
        tq=-(mu@traction_dg[4*i:4*i+4])
        tr=tq[:,None]*normal
        force+=w@tr
        moment+=w@np.cross(X,tr)
        work+=np.dot(tq*w,H@(E@test))
    residual["force"]=np.linalg.norm(reaction[:-3].reshape(-1,3).sum(axis=0)-force)/max(np.linalg.norm(reaction),1)
    residual["moment"]=np.linalg.norm(reaction[-3:]-moment)/max(np.linalg.norm(reaction),1)
    residual["work"]=abs(test@reaction-work)/max(abs(work),abs(test@reaction),1)
    from stability import quadrature as rule
    z,w=rule(12)
    N=basis(z,2)[0]
    zg,wg=np.polynomial.legendre.leggauss(48)
    rg=1.5+.5*zg
    offset=(wg*rg**4)@np.cos(np.pi*(rg-1))/sum(wg*rg**4)
    error=norm=0.
    for i,cell in enumerate(cells):
        X,Jc=cell.map(z)
        local_u=d["C"][d["maps"][i]]@u[:-3].reshape(-1,3)
        exact=(np.cos(np.pi*(np.linalg.norm(X,axis=1)-1))-offset)[:,None]*np.cross(AXES[2],X)
        error+=(w*np.linalg.det(Jc))@np.sum((N@local_u+np.cross(u[-3:],X)-exact)**2,axis=1)
        norm+=(w*np.linalg.det(Jc))@np.sum(exact**2,axis=1)
    out.update(velocity_error=np.sqrt(error/norm),reaction_norm=np.sqrt(lam@Ml@lam),
               residuals=residual,**{"pass":all(v<=1e-10 for k,v in residual.items() if k!="old_DG")})
    return out


def make_mesh(n):
    if n in (6,13,20):
        return mesh(n)
    cells=mesh(6)
    while len(cells)<n:
        cells=[child for cell in cells for child in cell.children()]
    if n==192:
        # Two uniform tangential subdivisions with only two radial layers.
        cells=[Cell(k,[[a,a+.5],[b,b+.5],[s,s+.5]],2) for k in range(6)
               for a,b,s in itertools.product(np.arange(-1,1,.5),np.arange(-1,1,.5),(0.,.5))]
    return cells


def compare(a,b):
    names=("A","M","B","Mp","D","Dc","Ml","F","pint")
    errors={}
    for name in names:
        x,y=a[name],b[name]
        norm=sp.linalg.norm if sp.issparse(x) else np.linalg.norm
        errors[name]=norm(x-y)/max(norm(y),1)
    return errors


def run(dest, meshes=None, counts=None):
    from base import ROOT, parent
    import json
    for n in meshes or CONTRACT["G48"]["mesh_cells"]:
        cells=make_mesh(n)
        options=counts or ([1,2,4,8,16,32,64] if n==48 else [1,8])
        for workers in options:
            started=time.perf_counter()
            try:
                with Executor(item,workers,3*n,serial=workers==1) as executor:
                    data=reduced(cells,16,executor)
                result=metrics(executor,started,n+len(data["faces"]))
                if workers==1:
                    ref={k:data[k] for k in ("A","M","B","Mp","D","Dc","Ml","F","pint")}
                    baseline=result["seconds"]
                    t=time.perf_counter()
                    result["qualification"]=diagnostic(data,cells)
                    result["diagnostic_seconds"]=time.perf_counter()-t
                    oracle=({20:parent("S0_S1")/"attempt01/operator_06.npz",48:ROOT/"B_uniform48.npz"}).get(n)
                    if oracle:
                        with np.load(oracle) as source:
                            errors={}
                            for name in ("A","M","B","Mp","D","F"):
                                x=data[name].toarray() if sp.issparse(data[name]) else data[name]
                                errors[name]=np.linalg.norm(x-source[name])/max(np.linalg.norm(source[name]),1)
                            result["dense_oracle"]=errors
                            result["dense_parity"]=bool(max(errors.values())<=1e-10)
                result["parallel_parity"]=compare(data,ref)
                result["speedup"]=baseline/result["seconds"]
                result["efficiency"]=result["speedup"]/workers
            except Exception as exc:
                result={"error":repr(exc)}
            save(dest/f"mesh_{n}_{workers}.json",result)
            print(n,workers,result.get("seconds"),result.get("error"),flush=True)
    cells=make_mesh(13)
    with Executor(item,1,39,serial=True) as ex:
        profile=cProfile.Profile()
        profile.runcall(reduced,cells,16,ex)
        profile.dump_stats(str(dest/"assembly.prof"))


if __name__=="__main__":
    run(Path(sys.argv[1]), [int(x) for x in sys.argv[2].split(",")] if len(sys.argv)>2 else None)
