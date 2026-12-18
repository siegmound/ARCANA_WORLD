"""Conservative SOURCE column potential and its spherical shape derivative.

Uniform water and compensation-mantle densities permit equilibrium free
surface and common basal pressure under two global inventory constraints.
Crust and lithospheric-mantle volumes are Lagrangian nodal owners.
"""
from pathlib import Path
import json
import numpy as np
from scipy.optimize import root
from arcana_worldsim.r6.shellset_mesh.adapter import load_canonical_mesh
from experiments.plate58_deforming_explore_v1.spherical_exterior import frames_and_cartesian
from global_initialization import SOURCE, RADIUS, G, read, sha
from spherical_inventory import volume, energy

class Columns:
    def __init__(self,parent):
        self.parent=Path(parent)
        pin=read(self.parent/"spherical/inventory.json")
        file=self.parent/"spherical/spherical_columns.npz"
        assert sha(file)==pin["state_sha256"]
        self.mesh=load_canonical_mesh(SOURCE)
        self.faces=self.mesh.triangles-1
        self.ll=self.mesh.vertices_lat_lon
        _,radial,east,north=frames_and_cartesian(self.ll)
        self.radial=radial.astype(np.longdouble)
        self.radial/=np.linalg.norm(self.radial,axis=1)[:,None]
        self.east=east.astype(np.longdouble);self.north=north.astype(np.longdouble)
        self.ref=np.longdouble(RADIUS-250000)
        with np.load(file) as data:
            self.initial={k:np.asarray(data[k],dtype=np.longdouble) for k in data.files}
        self.rc=self.initial["crust_density_kg_m3"];self.rm=self.initial["mantle_density_kg_m3"]
        self.ra=self.initial["asthenosphere_density_kg_m3"];self.rw=self.initial["water_density_kg_m3"]
        assert np.all(self.rm==self.ra) and np.ptp(self.ra)==0 and np.ptp(self.rw)==0
        self.n=len(self.ll)
        self.zero=np.zeros((self.n,2))
        omega,_,_=self.geometry(self.zero)
        assert np.max(abs(omega/self.initial["solid_angle_sr"]-1))<1e-10
        self.omega0=omega
        z,a,b=(self.initial[k] for k in ("roof_radius_m","moho_radius_m","lab_radius_m"))
        sea=self.initial["sea_radius_m"]
        self.cstock=omega*volume(a,z);self.mstock=omega*volume(b,a)
        self.water0=np.sum(omega*volume(z,np.maximum(sea,z)))
        self.ash0=np.sum(omega*volume(self.ref,b))
        self.mass0=np.array([np.sum(self.rc*self.cstock),np.sum(self.rm*self.mstock),self.rw[0]*self.water0,self.ra[0]*self.ash0],dtype=np.longdouble)
        self.pressure0=np.mean(self.initial["basal_pressure_Pa"])
        self.sea0=sea

    def geometry(self,u):
        # Exponential map with analytic derivative wrt original tangent DOFs.
        u=np.asarray(u,dtype=np.longdouble).reshape(self.n,2)
        d=u[:,0,None]*self.east+u[:,1,None]*self.north
        t=np.linalg.norm(d,axis=1)/RADIUS
        sinc=np.sinc(t/np.pi)
        r=np.cos(t)[:,None]*self.radial+sinc[:,None]*d/RADIUS
        # Derivative of sinc(t) / t, evaluated by a stable local series.
        k=-np.longdouble(1)/3+t*t/30-t**4/840
        z=[]
        for j,basis in enumerate((self.east,self.north)):
            z.append(sinc[:,None]*basis/RADIUS-sinc[:,None]*self.radial*u[:,j,None]/RADIUS**2+k[:,None]*d*u[:,j,None]/RADIUS**3)
        jac=np.stack(z,axis=-1)
        a,b,c=np.moveaxis(r[self.faces],1,0)
        dot=lambda x,y:np.einsum("ij,ij->i",x,y)
        det=dot(a,np.cross(b,c));q=1+dot(a,b)+dot(b,c)+dot(c,a)
        face=2*np.arctan2(abs(det),q)
        assert np.all(face>0) and abs(np.sum(face)/(4*np.pi)-1)<1e-12
        omega=np.zeros(self.n,dtype=np.longdouble)
        np.add.at(omega,self.faces.ravel(),np.repeat(face/3,3))
        denom=q*q+det*det;sign=np.sign(det)
        grad=[]
        for x,y,z in ((a,b,c),(b,c,a),(c,a,b)):
            grad.append(2*sign[:,None]*(q[:,None]*np.cross(y,z)-det[:,None]*(y+z))/denom[:,None])
        return omega,face,(r,jac,np.stack(grad,axis=1))

    def solve(self,omega,guess=None):
        vc=self.cstock/omega;vm=self.mstock/omega
        p=self.pressure0 if guess is None else np.longdouble(guess["pressure"])
        sea=self.sea0 if guess is None else np.longdouble(guess["sea"])
        z=self.initial["roof_radius_m"].copy() if guess is None else guess["z"].copy()
        for iteration in range(12):
            for _ in range(10):
                a=np.cbrt(z**3-3*vc);b=np.cbrt(a**3-3*vm)
                water=sea>z
                pressure=G*(self.rc*(z-a)+self.rm*(a-self.ref)+self.rw*np.maximum(sea-z,0))
                az=z*z/(a*a);bz=z*z/(b*b)
                pz=G*(self.rc+(self.rm-self.rc)*az-self.rw*water)
                dz=(p-pressure)/pz
                z+=dz
                if np.max(abs(dz))<1e-10:break
            a=np.cbrt(z**3-3*vc);b=np.cbrt(a**3-3*vm)
            water=sea>z;az=z*z/(a*a);bz=z*z/(b*b)
            pz=G*(self.rc+(self.rm-self.rc)*az-self.rw*water)
            vwater=np.sum(omega*volume(z,np.maximum(z,sea)))
            vash=np.sum(omega*volume(self.ref,b))
            e=np.array([(vwater-self.water0)/self.water0,(vash-self.ash0)/self.ash0],dtype=float)
            if np.max(abs(e))<2e-15:break
            zp=1/pz;zs=-G*self.rw*water/pz
            matrix=np.array([[-np.sum(omega*water*z*z*zp)/self.water0,np.sum(omega*water*(sea*sea-z*z*zs))/self.water0],
                [np.sum(omega*b*b*bz*zp)/self.ash0,np.sum(omega*b*b*bz*zs)/self.ash0]],dtype=float)
            change=np.linalg.solve(matrix,-e)
            p+=np.longdouble(change[0]);sea+=np.longdouble(change[1])
        else:raise ValueError("global isostatic stock solve")
        assert np.min(b)>self.ref and np.all(z>a) and np.all(a>b)
        pressure=G*(self.rc*(z-a)+self.rm*(a-self.ref)+self.rw*np.maximum(sea-z,0))
        pp=np.max(abs(pressure/p-1))
        mass=np.array([np.sum(omega*self.rc*volume(a,z)),np.sum(omega*self.rm*volume(b,a)),
            np.sum(omega*self.rw*volume(z,np.maximum(z,sea))),np.sum(omega*self.ra*volume(self.ref,b))])
        assert pp<1e-12 and np.max(abs(mass/self.mass0-1))<1e-12
        return dict(z=z,a=a,b=b,sea=sea,pressure=p,omega=omega,mass=mass,pressure_error=float(pp))

    def fields(self,u,guess=None):
        omega,face,(r,jac,grad)=self.geometry(u)
        state=self.solve(omega,guess)
        z,a,b,sea=(state[k] for k in ("z","a","b","sea"))
        wet=np.maximum(sea,z)
        components=(energy(a,z,self.rc,self.ref),energy(b,a,self.rm,self.ref),energy(self.ref,b,self.ra,self.ref),energy(z,wet,self.rw,self.ref))
        # Lagrange multipliers of the constrained gravitational energy.
        pc=G*self.rw*np.maximum(sea-z,0)
        pa=pc+G*self.rc*(z-a)
        lc=G*(z-self.ref)+pc/self.rc
        lm=G*(a-self.ref)+pa/self.rm
        la=state["pressure"]/self.ra;lw=G*(sea-self.ref)
        values=(self.rc*volume(a,z),self.rm*volume(b,a),self.ra*volume(self.ref,b),self.rw*volume(z,wet))
        w=sum(components)-lc*values[0]-lm*values[1]-la*values[2]-lw*values[3]
        # Uniform pressure contribution is a constant on the closed surface.
        w-=np.mean(w)
        wf=np.mean(w[self.faces],axis=1)
        local=-wf[:,None,None]*np.einsum("tij,tijk->tik",grad,jac[self.faces])
        force=np.zeros((self.n,2),dtype=np.longdouble)
        np.add.at(force,self.faces.ravel(),local.reshape(-1,2))
        state.update(energy=np.sum(omega*sum(components)),force=np.asarray(force,dtype=float),face=face,radial=r,
            column_potential=sum(components),chemical=(lc,lm,la,lw))
        return state

    def energy_difference(self,left,right):
        # Stable differences of the radial primitive; avoid subtracting two
        # approximately 1e28 J global energies. Remove mass-constraint
        # roundoff using left-state chemical potentials (conserved stocks).
        def primitive_delta(x,y):
            d=y-x
            return (x-self.ref)*x*x*d+(3*x*x-2*self.ref*x)*d*d/2+(x-self.ref/3)*d**3+d**4/4
        def volume_delta(x,y):
            d=y-x
            return x*x*d+x*d*d+d**3/3
        z,a,b,s=(left[k] for k in ("z","a","b","sea"))
        Z,A,B,S=(right[k] for k in ("z","a","b","sea"))
        w0=np.maximum(z,s);w1=np.maximum(Z,S)
        total=np.longdouble(0)
        for low,high,lo,hi,rho,lam in ((a,z,A,Z,self.rc,left["chemical"][0]),
                 (b,a,B,A,self.rm,left["chemical"][1]),(self.ref,b,self.ref,B,self.ra,left["chemical"][2]),
                 (z,w0,Z,w1,self.rw,left["chemical"][3])):
            de=G*rho*(primitive_delta(high,hi)-primitive_delta(low,lo))
            dm=rho*(volume_delta(high,hi)-volume_delta(low,lo))
            old=energy(low,high,rho,self.ref)-lam*rho*volume(low,high)
            new=old+de-lam*dm
            total+=np.sum(left["omega"]*(de-lam*dm)+(right["omega"]-left["omega"])*new)
        return float(total)

def validate(parent,out):
    c=Columns(parent);zero=c.fields(c.zero)
    rng=np.random.default_rng(42)
    direction=rng.normal(size=c.zero.shape);direction/=np.max(np.linalg.norm(direction,axis=1))
    # A smooth independent SOURCE vector field and a local perturbation.
    direction2=np.column_stack((np.cos(np.deg2rad(c.ll[:,0]))*np.sin(np.deg2rad(c.ll[:,1])),np.sin(np.deg2rad(c.ll[:,0]))))
    checks=[]
    for label,v in (("localized_random",direction),("smooth",direction2)):
        analytic=-np.sum(zero["force"]*v)
        for h in (100.,10.,1.):
            plus=c.fields(h*v,zero);minus=c.fields(-h*v,zero)
            finite=(c.energy_difference(zero,plus)-c.energy_difference(zero,minus))/(2*h)
            checks.append({"direction":label,"h_m":h,"analytic_N":float(analytic),"finite_difference_N":finite,"relative":float(abs(finite-analytic)/max(abs(analytic),1.))})
    report={"scope":"conservative GPE shape derivative on actual SOURCE","geometry_sha256":c.mesh.normalized_sha256,
        "max_mass_residual":float(np.max(abs(zero["mass"]/c.mass0-1))),"pressure_error":zero["pressure_error"],
        "force_norm_N":float(np.linalg.norm(zero["force"])),"directional_derivative":checks,
        "force_reference":"constrained spherical radial energy gradient; common basal pressure and free sea surface",
        "max_roof_adjustment_from_R40_m":float(np.max(abs(zero["z"]-c.initial["roof_radius_m"])))}
    (out/"geopotential.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report),flush=True)
if __name__=="__main__":
    import sys
    validate(Path(sys.argv[1]),Path(sys.argv[2]))
