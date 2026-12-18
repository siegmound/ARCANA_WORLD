"""Global plane-stress elastoplastic membrane with a conservative GPE load.

Pressure-dependent J2 strength is the inherited R40 Coulomb differential
strength. The associative plane-stress return solves the constrained
elastic predictor, rather than altering the stress after equilibrium.
"""
from pathlib import Path
import math
import time
import json
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu
from experiments.plate58_deforming_explore_v1.spherical_exterior import frames_and_cartesian
from global_initialization import SOURCE,PRE,G,RADIUS,read
from geopotential import Columns

SQRT2=np.sqrt(2.)
Q=np.array([.5,1.5,3.])
TRANSFORM=np.array([[1/SQRT2,1/SQRT2,0],[1/SQRT2,-1/SQRT2,0],[0,0,1.]])

def vm(s):
    return np.sqrt(np.sum(Q*s*s,axis=-1))

def returned(trial,compliance,cap,tangent=False):
    """Associated return in orthonormal mean/difference/shear modes.

    Solves sigma + lambda * C_eff * Q sigma = sigma_trial, lambda>=0.
    """
    stress=trial.copy()
    active=vm(trial)>cap
    modulus=1/compliance
    lam=np.zeros(len(trial))
    if tangent:
        jac=np.zeros((len(trial),3,3))
        jac[:,np.arange(3),np.arange(3)]=modulus
    else:jac=None
    if np.any(active):
        t=trial[active];a=modulus[active]*Q;limit=cap[active]
        scale=a.max(axis=1)
        coeff=a/scale[:,None]
        lo=np.zeros(len(t))
        hi=(vm(t)/limit-1)/coeff.min(axis=1)
        for _ in range(48):
            x=(lo+hi)/2
            y=t/(1+x[:,None]*coeff)
            over=vm(y)>limit
            lo=np.where(over,x,lo);hi=np.where(over,hi,x)
        x=hi
        y=t/(1+x[:,None]*coeff)
        stress[active]=y;lam[active]=x/scale
        if tangent:
            d=modulus[active]/(1+x[:,None]*coeff)
            q=Q*y;v=d*q
            J=-v[:,:,None]*v[:,None,:]/np.sum(v*q,axis=1)[:,None,None]
            J[:,np.arange(3),np.arange(3)]+=d
            jac[active]=J
    return stress,lam,jac

class Membrane:
    def __init__(self,parent,depth_count=32):
        self.parent=Path(parent);self.columns=Columns(parent)
        self.faces=self.columns.faces;self.ll=self.columns.ll
        self.n=len(self.ll); self.nt=len(self.faces)
        xyz,radial,east,north=frames_and_cartesian(self.ll)
        x=xyz[self.faces];r=radial[self.faces];edge=x[:,1]-x[:,0];other=x[:,2]-x[:,0]
        cross=np.cross(edge,other);norm=np.linalg.norm(cross,axis=1);normal=cross/norm[:,None]
        normal*=np.where(np.einsum("ij,ij->i",normal,r.mean(axis=1))<0,-1.,1.)[:,None]
        e1=edge/np.linalg.norm(edge,axis=1)[:,None];e2=np.cross(normal,e1)
        off=x-x[:,0,None,:]
        X=np.einsum("tij,tj->ti",off,e1);Y=np.einsum("tij,tj->ti",off,e2)
        det=X[:,1]*Y[:,2]-X[:,2]*Y[:,1]
        gx=(np.roll(Y,-1,axis=1)-np.roll(Y,1,axis=1))/det[:,None]
        gy=(np.roll(X,1,axis=1)-np.roll(X,-1,axis=1))/det[:,None]
        B=np.zeros((self.nt,3,6))
        for j,direction in enumerate((east,north)):
            tx=np.einsum("tij,tj->ti",direction[self.faces],e1);ty=np.einsum("tij,tj->ti",direction[self.faces],e2)
            B[:,0,j::2]=gx*tx
            B[:,1,j::2]=gy*ty
            B[:,2,j::2]=gy*tx+gx*ty
        self.B=np.einsum("ij,tjk->tik",TRANSFORM,B)
        self.dof=(2*self.faces[:,:,None]+np.arange(2)).reshape(-1,6)
        self.row=np.repeat(self.dof,6,axis=1).ravel()
        self.col=np.tile(self.dof,(1,6)).ravel()
        self.area=norm/2
        self.nodal_area=np.asarray(self.columns.omega0*RADIUS**2,dtype=float)
        self.rc=np.asarray(self.columns.rc[self.faces].mean(axis=1),float)
        self.rm=np.asarray(self.columns.rm[self.faces].mean(axis=1),float)
        data=self.columns.initial
        z,a,b=(np.asarray(data[k],dtype=float) for k in ("roof_radius_m","moho_radius_m","lab_radius_m"))
        self.thick=np.stack(((z-a)[self.faces].mean(axis=1),(a-b)[self.faces].mean(axis=1)),axis=1)
        self.roof=z[self.faces].mean(axis=1)
        self.layer_top=np.stack((self.roof,self.roof-self.thick[:,0]),axis=1)
        _,face_solid,_=self.columns.geometry(self.columns.zero)
        face_solid=np.asarray(face_solid,float)
        nodal_volumes=np.stack((np.asarray(self.columns.cstock/self.columns.omega0,float),np.asarray(self.columns.mstock/self.columns.omega0,float)),axis=1)
        self.face_volumes=face_solid[:,None]*nodal_volumes[self.faces].mean(axis=1)
        radial_integral=self.thick*(self.layer_top**2-self.layer_top*self.thick+self.thick**2/3)
        self.volume_weight=self.face_volumes/(self.area[:,None]*radial_integral)
        self.foundation=np.repeat(self.nodal_area*np.asarray(self.columns.rm,dtype=float)*4480.**2/70000.,2)
        with np.load(self.parent/"contact/width_300000.npz") as data:
            self.basal_reference=data["basal_reference_m_s"].reshape(-1)
        names=read(SOURCE/(PRE+".json"))["field_order"]
        pre=dict(zip(names,np.loadtxt(SOURCE/(PRE+".dat"),skiprows=1).T,strict=True))
        self.temp_coeff=[]
        for layer,key in ((1,"crust_thickness_m"),(2,"mantle_lithosphere_thickness_m")):
            prefix=f"layer{layer}_"
            fraction=np.asarray(self.columns.initial.get("thermal_mantle_fraction",np.ones(self.n)),dtype=float) if layer==2 else np.ones(self.n)
            self.temp_coeff.append(np.stack([np.mean((pre[prefix+f"c{k}_k"+("_m"+(str(k) if k>1 else "") if k else "")]*((pre[key]*fraction)**k))[self.faces],axis=1) for k in range(4)],axis=1))
        self.depth_count=depth_count
        # Split integration at the ak135 elastic interfaces and use
        # Gauss-Legendre in each material interval to avoid quadrature jumps.
        q,w=np.polynomial.legendre.leggauss(depth_count)
        self.q=(q+1)/2;self.w=w/2

    def depth_samples(self):
        c,m=self.thick.T
        for layer in (0,1):
            top=np.zeros_like(c) if layer==0 else c
            thickness=c if layer==0 else m
            jump=20000. if layer==0 else 77500.
            mid=np.clip(jump-top,0,thickness)
            for region,(lo,hi) in enumerate(((np.zeros_like(mid),mid),(mid,thickness))):
                vp,vs=((5800.,3460.) if region==0 else (6500.,3850.)) if layer==0 else ((8040.,4480.) if region==0 else (8045.,4490.))
                density=self.rc if layer==0 else self.rm
                mu=density*vs**2;bulk=density*(vp**2-4*vs**2/3);lam=bulk-2*mu/3
                L=2*mu*lam/(lam+2*mu)
                C=np.stack((2*mu+2*L,2*mu,mu),axis=1)
                for k,frac in enumerate(self.q):
                    local=lo+frac*(hi-lo)
                    depth=top+local
                    pressure=G*(self.rc*np.minimum(depth,c)+density*np.maximum(depth-c,0))
                    pore=G*1000*depth if layer==0 else 0.
                    cap=2*(pressure-pore)*.6/(np.sqrt(1+.6**2)-.6)
                    # Zero-length quadrature interval has zero physical weight.
                    weight=(hi-lo)*self.w[k]*(self.roof-depth)**2*self.volume_weight[:,layer]
                    cap=np.where(weight>0,cap,1.)
                    tf=local/thickness
                    coeff=self.temp_coeff[layer]
                    T=((coeff[:,3]*tf+coeff[:,2])*tf+coeff[:,1])*tf+coeff[:,0]
                    yield layer,depth,C,cap,weight,T

    def strain(self,u):
        return np.einsum("tij,tj->ti",self.B,np.asarray(u).reshape(-1)[self.dof])

    def assemble(self,D):
        element=np.einsum("tki,tkl,tlj->tij",self.B,D,self.B)*self.area[:,None,None]
        matrix=sparse.coo_matrix((element.ravel(),(self.row,self.col)),shape=(2*self.n,2*self.n)).tocsr()
        matrix.sum_duplicates()
        return matrix

    def internal(self,resultant):
        local=np.einsum("tij,ti->tj",self.B,resultant)*self.area[:,None]
        return np.bincount(self.dof.ravel(),local.ravel(),minlength=2*self.n)

    def elastic_plastic(self,u,tangent=True,save=False):
        strain=self.strain(u)
        result=np.zeros((self.nt,3))
        D=np.zeros((self.nt,3,3)) if tangent else None
        values=[];plastic=0.;stored=0.;diss=0.;maximum=0.;count=0
        for layer,depth,C,cap,w,T in self.depth_samples():
            trial=C*strain
            stress,lam,J=returned(trial,1/C,cap,tangent)
            result+=w[:,None]*stress
            if tangent:D+=w[:,None,None]*J
            valid=w>0
            maximum=max(maximum,float(np.max(vm(stress[valid])/cap[valid],initial=0)))
            count+=int(np.count_nonzero((lam>0)&valid))
            stored+=float(np.sum(self.area*w*np.sum(stress*stress/C,axis=1)/2))
            dissipated=lam*vm(stress)**2
            diss+=float(np.sum(self.area*w*dissipated))
            if save:values.append(stress.astype(np.float64))
        return result,D,{"max_yield_ratio":maximum,"yielding_samples":count,"stored_membrane_J":stored,"initialization_plastic_work_J":diss},values

    def solve_linear(self,H,rhs,tolerance=1e-11):
        scale=1/np.sqrt(H.diagonal())
        diag=sparse.diags(scale)
        factor=splu((diag@H@diag).tocsc())
        du=scale*factor.solve(scale*rhs)
        for _ in range(4):
            residual=rhs-H@du
            if np.linalg.norm(residual)<=tolerance*max(np.linalg.norm(rhs),1.):break
            du+=scale*factor.solve(scale*residual)
        return du

def static(parent,output,depth_count=16):
    t=time.monotonic();m=Membrane(parent,depth_count)
    geo=m.columns.fields(m.columns.zero)
    force=geo["force"].ravel()
    # Elastic predictor from correct constrained-energy load.
    D=np.zeros((m.nt,3,3))
    for _,_,C,_,w,_ in m.depth_samples():D[:,np.arange(3),np.arange(3)]+=C*w[:,None]
    H=m.assemble(D)+sparse.diags(m.foundation)
    u=m.solve_linear(H,force)
    records=[]
    for i in range(20):
        resultant,D,report,_=m.elastic_plastic(u)
        residual=force-m.internal(resultant)-m.foundation*u
        relative=float(np.linalg.norm(residual)/np.linalg.norm(force))
        records.append({"iteration":i,"relative_residual":relative,**report})
        (output/"prestress_iterations.json").write_text(json.dumps(records,indent=2)+"\n")
        print(i,relative,report["max_yield_ratio"],report["yielding_samples"],flush=True)
        if relative<=1e-10:break
        H=m.assemble(D)+sparse.diags(m.foundation)
        update=m.solve_linear(H,residual)
        u+=update
    else:raise ValueError("plastic global equilibrium")
    resultant,_,report,stress=m.elastic_plastic(u,False,True)
    residual=force-m.internal(resultant)-m.foundation*u
    rel=float(np.linalg.norm(residual)/np.linalg.norm(force))
    assert rel<=1e-10 and report["max_yield_ratio"]<=1+1e-12
    # In the initialization only, plastic memory is initialized by the
    # equilibrium solve. It is not a recorded physical loading trajectory.
    work=float(u@force)
    dual=float(np.sum(m.area*np.sum(m.strain(u)*resultant,axis=1))+np.sum(m.foundation*u*u))
    assert abs(work-dual)/max(abs(work),1.)<=1e-10
    # Independent quadrature at a finer radial order, with raw return.
    refined=Membrane(parent,depth_count*2)
    result2,_,fine,_=refined.elastic_plastic(u,False)
    force_difference=float(np.linalg.norm(refined.internal(result2)-m.internal(resultant))/np.linalg.norm(force))
    np.savez_compressed(output/"prestress.npz",reference_displacement=u,stress=np.stack(stress),basal_force=m.foundation*u)
    record={"scope":"R40 global pressure-dependent associative plane-stress elastoplastic T0 candidate",
        "depth_quadrature_order_per_subinterval":depth_count,"depth_samples":len(stress)*m.nt,
        "equilibrium_relative":rel,"work_relative":abs(work-dual)/max(abs(work),1.),"max_yield_ratio":report["max_yield_ratio"],
        "yielding_samples":report["yielding_samples"],"refined_force_relative":force_difference,"refined_max_yield_ratio":fine["max_yield_ratio"],
        "membrane_stored_J":report["stored_membrane_J"],"basal_stored_J":float(np.sum(m.foundation*u*u)/2),
        "max_prestrain":float(np.max(abs(m.strain(u)))),"max_basal_reference_displacement_m":float(np.max(abs(u))),
        "wall_s":time.monotonic()-t,"physical_time_s":0.}
    (output/"prestress.json").write_text(json.dumps(record,indent=2)+"\n")
    print(json.dumps(record),flush=True)
if __name__=="__main__":
    import sys
    static(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 16)
