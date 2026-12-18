"""R38 adaptive continuation helper: actual R37 checkpoint only, evolved parent state."""
from pathlib import Path
import math
import sys
import numpy as np
from decimal import Decimal as Dec,localcontext

from preflight import (CODE,PARENT,T2,TARGETS,baseline,accepted_states,parent_properties,parent_anomaly,
                       current_material,read,sha,write,ACCEPT,R,YEAR,RADIUS)
from viscoelastic import Candidate,serialize,restore,vm
from run_candidate import precise_geometry
from nonlinear import pre_for_nodes,column_hydrostatics,G

PARENT_KEYS=("heat_J","volume_log_change","elastic_energy_delta_J","creep_dissipation_J")


class StepRejected(Exception):
    pass


def parent_areas(candidate, displacement):
    """Spherical areas from sub-ULP co-moving vector, without rigid rotation."""
    with localcontext() as ctx:
        ctx.prec=55
        def dot(a,b):return sum(x*y for x,y in zip(a,b,strict=True))
        def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
        def scale(a,s):return [x*s for x in a]
        def add(a,b):return [x+y for x,y in zip(a,b,strict=True)]
        def sin(x):return sum((-1)**k*x**(2*k+1)/Dec(math.factorial(2*k+1)) for k in range(18))
        def cos(x):return Dec(1)+sum((-1)**k*x**(2*k)/Dec(math.factorial(2*k)) for k in range(1,18))
        def atan(x):return sum((-1)**k*x**(2*k+1)/Dec(2*k+1) for k in range(30))
        m=candidate.model
        local=displacement.reshape(-1,2)@m.basis
        vectors=[]
        for p,d in zip(m.radial,local,strict=True):
            u=[Dec(float(x)) for x in p];u=scale(u,1/dot(u,u).sqrt())
            delta=[Dec(float(x)) for x in d];delta=add(delta,scale(u,-dot(u,delta)))
            angle=dot(delta,delta).sqrt()/Dec(RADIUS)
            assert angle<Dec(".01")
            n=add(scale(u,cos(angle)),scale(delta,(sin(angle)/angle if angle else Dec(1))/Dec(RADIUS)))
            vectors.append(n)
        solid=[]
        for t in candidate.ts:
            ix=[m.ids.index(n) for n in m.packet["triangles"][str(t)]]
            a,b,c=(vectors[i] for i in ix)
            det=dot(a,cross(b,c));den=1+dot(a,b)+dot(b,c)+dot(c,a)
            # Original source element orientation may be clockwise.
            x=abs(det/den)
            assert x<Dec(".01") and abs(det)>Dec("1e-8")
            solid.append(2*atan(x))
        return solid


def geometry_error(a,b,old):
    # Check absolute areas, and increment in the co-moving degrees of
    # freedom. These are geometry gates, independent of stress halving.
    with localcontext() as ctx:
        ctx.prec=55
        aa,bb=([Dec(x) for x in v] for v in (a["solid_angle"],b["solid_angle"]))
        area_relative=float(max(abs(x/y-1) for x,y in zip(aa,bb,strict=True)))
    da=a["state"]["displacement"]-old["state"]["displacement"]
    db=b["state"]["displacement"]-old["state"]["displacement"]
    increment_relative=float(np.linalg.norm(da-db)/max(np.linalg.norm(db),1e-100))
    return max(area_relative,increment_relative),area_relative,increment_relative


def local_error(a,b,old):
    changes={}
    for key in ("creep_strain","stress"):
        aa=a["state"][key]-old["state"][key]
        bb=b["state"][key]-old["state"][key]
        changes[key]=float(np.linalg.norm(aa-bb)/max(np.linalg.norm(bb),1e-100))
    for key in PARENT_KEYS:
        aa=a["parent"][key]-old["parent"][key]
        bb=b["parent"][key]-old["parent"][key]
        changes[key]=float(np.linalg.norm(aa-bb)/max(np.linalg.norm(bb),1e-100))
    g,area,disp=geometry_error(a,b,old)
    return {"geometry":g,"area_relative":area,"displacement_increment_relative":disp,"state_increment":max(changes.values()),"components":changes}


class Adaptive(Candidate):
    def __init__(self,work):
        super().__init__(PARENT)
        self.work=work
        self.props=parent_properties(self)
        self.reference_solid=parent_areas(self,np.zeros(self.model.n))
        self.baseP=self.P.copy();self.baseT=self.T.copy();self.basepore=self.pore.copy();self.basecap=self.cap.copy()
        self.basegpe=self.model.gpe.copy();self.baserhs=self.model.rhs.copy()
        self.base_forces={t:v[5].copy() for t,v in self.model.elements.items()}
        self.base_drag=self.model.drag.copy()
        self.base_area=self.area.copy()
        self.pre_nodes=pre_for_nodes(set(self.model.ids))
        self.pre_thermal=[]
        for i,t in enumerate(self.ts):
            # All PRE columns in a cell match the selected reference family.
            p=self.pre_nodes[self.model.packet["triangles"][str(t)][0]]
            flux=[];production=[];conduct=[]
            for j,key in enumerate(("crust","mantle")):
                layer=f"layer{j+1}"
                h=p[layer+"_z1_m"]-p[layer+"_z0_m"]
                k=p[key+"_conductivity_w_m_k"]
                q0=k*p[layer+"_c1_k_m"]
                q1=k*(p[layer+"_c1_k_m"]+2*p[layer+"_c2_k_m2"]*h+3*p[layer+"_c3_k_m3"]*h*h)
                flux.append((q0,q1));production.append(p[key+"_heat_production_w_m3"]);conduct.append(k)
            assert abs(flux[0][1]-flux[1][0])<1e-12
            self.pre_thermal.append((flux,production,conduct))

    def wrap(self,state,parent):
        return {"state":state,"parent":parent,"solid_angle":[str(x) for x in parent_areas(self,state["displacement"])]}

    def column_decimal(self,i,angle,change):
        # Evaluate absolute columns once in extended precision and retain
        # only moment differences relative to identical reference geometry.
        # This avoids the float64 subtraction of ~6e14 J/m² moments.
        with localcontext() as ctx:
            ctx.prec=55
            props=self.props
            top=Dec(float(props["radius"][i]))
            h=top-Dec(RADIUS)
            zr=Dec(-200000)
            rho=[];thick=[]
            r=top
            for j in (0,1):
                density=Dec(float(props["density"][i,j]))*(-Dec(float(change[j]))).exp()
                v=Dec(float(props["mass"][i,j]))/density
                bottom=((r**3-3*v/angle).ln()/3).exp()
                thick.append(r-bottom);rho.append(density);r=bottom
            t=self.ts[i]
            pre=self.pre_nodes[self.model.packet["triangles"][str(t)][0]]
            rhoa=Dec(float(pre["rho_asthenosphere_kg_m3"]))
            moho=h-thick[0];base=moho-thick[1]
            g=Dec(str(G))
            assert base>zr and h>=0
            U=g/2*(rho[0]*((h-zr)**2-(moho-zr)**2)+rho[1]*((moho-zr)**2-(base-zr)**2)+rhoa*(base-zr)**2)
            P=g*(rho[0]*thick[0]+rho[1]*thick[1]+rhoa*(base-zr))
            return U,P

    def properties(self,wrapped):
        state=wrapped["state"];an=wrapped["parent"];p=self.props
        deltaT=an["heat_J"]/p["capacity"]
        rho=p["density"]*np.exp(-an["volume_log_change"])
        with localcontext() as ctx:
            ctx.prec=55
            solid=[Dec(x) for x in wrapped["solid_angle"]]
            area=np.array([float(x*Dec(float(r))**2) for x,r in zip(solid,p["radius"],strict=True)])
            thickness=[];radii=[]
            for i,angle in enumerate(solid):
                top=Dec(float(p["radius"][i]));h=[];r=[float(top)]
                for j in (0,1):
                    volume=Dec(float(p["mass"][i,j]))/Dec(float(rho[i,j]))
                    bottom=((top**3-3*volume/angle).ln()/3).exp()
                    h.append(float(top-bottom));top=bottom;r.append(float(bottom))
                thickness.append(h);radii.append(r)
        thickness=np.array(thickness);radii=np.array(radii)
        P=self.baseP.copy();T=self.baseT.copy();pore=self.basepore.copy()
        thermal=np.zeros_like(deltaT)
        flux_terms=[]
        U=[]
        # Column-level hydrostatics and thermal conservation. Interface heat
        # flux is shared by the adjacent layers at the same spherical face.
        for i,t in enumerate(self.ts):
            factors=rho[i]*thickness[i]/(p["density"][i]*p["thickness"][i])
            for j in (0,1):
                mask=self.layer[i]==j+1
                T[i,mask]+=deltaT[i,j]
                if j==0:
                    P[i,mask]*=factors[0];pore[i,mask]*=factors[0]
                else:
                    p0=G*p["density"][i,0]*p["thickness"][i,0]
                    P[i,mask]=p0*factors[0]+(self.baseP[i,mask]-p0)*factors[1]
            flux,production,k=self.pre_thermal[i]
            resist=thickness[i]/(2*np.asarray(k))
            qtop=flux[0][0]+deltaT[i,0]/resist[0]
            qmid=flux[0][1]+(deltaT[i,1]-deltaT[i,0])/sum(resist)
            qbot=flux[1][1]-deltaT[i,1]/resist[1]
            q=np.array([qtop,qmid,qbot])
            A=np.array(radii[i])**2*float(solid[i])
            face_power=q*A
            radio=np.asarray(production)*p["mass"][i]/rho[i]
            thermal[i]=np.diff(face_power)+radio
            flux_terms.append([*face_power,*radio])
            ref=self.pre_nodes[self.model.packet["triangles"][str(t)][0]].copy()
            ref.update(crust_density_kg_m3=rho[i,0],mantle_density_kg_m3=rho[i,1],
                       crust_thickness_m=thickness[i,0],mantle_lithosphere_thickness_m=thickness[i,1])
            with localcontext() as ctx:
                ctx.prec=55
                current_u,current_p=self.column_decimal(i,solid[i],an["volume_log_change"][i])
                reference_u,reference_p=self.column_decimal(i,self.reference_solid[i],[0.,0.])
                U.append((float(current_u-reference_u),float(current_p-reference_p)))
        # Recover nodal column moments by area-weighted incident support.
        # This is the same unique GPE owner, now with evolving columns.
        weights=np.zeros(len(self.model.ids));moments=np.zeros_like(weights)
        pressures=np.zeros_like(weights)
        for i,t in enumerate(self.ts):
            ix=self.dofs[i][::2]//2
            weights[ix]+=area[i]/3
            moments[ix]+=area[i]*U[i][0]/3
            pressures[ix]+=area[i]*U[i][1]/3
        moment=moments/weights
        normal=self.model.pressure+pressures/weights
        gpe=np.zeros(self.model.n);local={}
        for i,t in enumerate(self.ts):
            dofs=self.dofs[i];B=self.B[i];ix=dofs[::2]//2
            differences=moment[ix]-moment[ix][0]
            gradient=np.array([B[0,::2]@differences,B[1,1::2]@differences])
            force=self.base_forces[t]+np.tile(-self.area[i]*gradient/3,3)
            gpe[dofs]+=force
            local[t]=force
        cap=2*np.maximum(P-pore,0.)*.6/(math.sqrt(1+.6*.6)-.6)
        ratio=np.max(abs((P-self.baseP)/np.maximum(self.baseP,1.)))
        log_drift=(530000+float(self.baseP.max())*20e-6)/(R*float(self.baseT.min())**2)*float(np.max(abs(T-self.baseT)))+20e-6/(R*float(self.baseT.min()))*float(np.max(abs(P-self.baseP)))
        modulus_drift=float(np.max(abs(rho/p["density"]-1)))
        # Retain isotropic reference moduli (ratified linear elastic model);
        # their alternative density-scaled change is explicitly bounded.
        geometry_drift=float(np.max(np.abs(wrapped["state"]["displacement"]))/1e5)
        normal_drift=float(np.ptp(normal)/np.mean(normal))
        forcing_drift=float(np.linalg.norm(gpe-self.basegpe)/np.linalg.norm(self.baserhs))
        diagnostics={"P_relative_drift":float(ratio),"log_rate_drift":log_drift,"modulus_alternative_drift":modulus_drift,
                     "geometry_linearization_drift":geometry_drift,"normal_support_drift":normal_drift,
                     "forcing_drift":forcing_drift,"parent_temperature_anomaly_max_K":float(np.max(abs(deltaT)))}
        if max(diagnostics[k] for k in ("P_relative_drift","log_rate_drift","modulus_alternative_drift","geometry_linearization_drift","normal_support_drift","forcing_drift"))>ACCEPT["parameter_drift"]:
            raise StepRejected("parent property/forcing validity")
        return {"P":P,"T":T,"pore":pore,"cap":cap,"rho":rho,"thickness":thickness,"area":area,
                "thermal":thermal,"flux_terms":flux_terms,"gpe":gpe,"local_gpe":local,"diagnostics":diagnostics}

    def set_properties(self,p):
        self.P,self.T,self.pore,self.cap=p["P"],p["T"],p["pore"],p["cap"]
        m=self.model
        m.gpe=p["gpe"]
        m.rhs=m.gpe-m.drag*m.rigid
        for t,v in list(m.elements.items()):
            m.elements[t]=(*v[:5],p["local_gpe"][t],v[6])
        self.thermal_power=p["thermal"][self.central]

    def parent_step(self,before,state,dt,props):
        old=before["state"]
        du=state["displacement"]-old["displacement"]
        strain=np.einsum("tij,tj->ti",self.B,du[self.dofs])
        creep=state["creep_strain"]-old["creep_strain"]
        mid=(old["stress"]+state["stress"])/2
        de=strain[:,None,:]-creep
        dissip=np.einsum("tij,tij->ti",mid,creep)
        storage=np.einsum("tij,tij->ti",mid,de)
        result={k:before["parent"][k].copy() for k in PARENT_KEYS}
        mechanical_diss=np.zeros_like(result["heat_J"])
        mechanical_store=np.zeros_like(mechanical_diss)
        for i in range(len(self.ts)):
            for j in (0,1):
                mask=self.layer[i]==j+1;w=self.w[i,mask]
                q=float(self.area[i]*(w@dissip[i,mask]))
                ee=float(self.area[i]*(w@storage[i,mask]))
                thermal=q+props["thermal"][i,j]*dt
                v=(de[i,mask,0]+de[i,mask,1])*(1-2*self.nu[i,mask])/(1-self.nu[i,mask])
                result["heat_J"][i,j]+=thermal
                result["volume_log_change"][i,j]+=float(w@v/w.sum())+3e-5*thermal/self.props["capacity"][i,j]
                result["elastic_energy_delta_J"][i,j]+=ee
                result["creep_dissipation_J"][i,j]+=q
                mechanical_diss[i,j]=q;mechanical_store[i,j]=ee
        consistency={}
        for key in ("heat_J","volume_log_change","elastic_energy_delta_J"):
            actual=state[key];derived=result[key][self.central]
            error=float(np.linalg.norm(actual-derived)/max(np.linalg.norm(actual),1e-100))
            if error>1e-8:raise StepRejected("central-parent ownership mismatch")
            consistency[key]=error
            result[key][self.central]=actual
        # The exact same face power is assigned with opposite signs at Moho.
        heat_increment=result["heat_J"]-before["parent"]["heat_J"]
        flux=np.array(props["flux_terms"])
        external=float(np.sum(-flux[:,0]+flux[:,2]))*dt
        radio=float(np.sum(flux[:,3:]))*dt
        heat=float(heat_increment.sum());diss=float(mechanical_diss.sum())
        thermal_res=abs(heat-external-radio-diss)/max(abs(heat)+abs(external)+abs(radio)+abs(diss),1.)
        if thermal_res>ACCEPT["energy"]:raise StepRejected("parent thermal energy")
        return result,{"parent_central_ownership_relative":consistency,"thermal_relative":thermal_res,
                       "creep_heat_J":diss,"elastic_storage_J":float(mechanical_store.sum()),
                       "external_thermal_J":external,"radiogenic_J":radio,"heat_change_J":heat,
                       "external_basal_dissipation_owner":"asthenosphere outside moving lithosphere"}

    def single(self,before,dt,mode):
        # Predictor and corrected midpoint coefficients across the entire
        # parent. The R37 operator itself remains the frozen implementation.
        local_contract={"limits":{"short_horizon_s":self.authorized_horizon,"dt_s":dt}}
        start=self.properties(before)
        self.set_properties(start)
        try:
            predicted,_=super().step(before["state"],dt,mode,local_contract)
        except (AssertionError,ValueError,RuntimeError) as exc:
            raise StepRejected(f"R37 predictor: {exc}") from exc
        parent_pred,_=self.parent_step(before,predicted,dt,start)
        midstate=dict(before["state"])
        midstate["displacement"]=(before["state"]["displacement"]+predicted["displacement"])/2
        midparent={k:(before["parent"][k]+parent_pred[k])/2 for k in PARENT_KEYS}
        midpoint=self.properties(self.wrap(midstate,midparent))
        self.set_properties(midpoint)
        try:
            result,report=super().step(before["state"],dt,mode,local_contract)
        except (AssertionError,ValueError,RuntimeError) as exc:
            raise StepRejected(f"R37 corrector: {exc}") from exc
        parent,energy=self.parent_step(before,result,dt,midpoint)
        after=self.wrap(result,parent)
        end=self.properties(after)
        midstate["displacement"]=(before["state"]["displacement"]+result["displacement"])/2
        midparent={k:(before["parent"][k]+parent[k])/2 for k in PARENT_KEYS}
        corrected=self.properties(self.wrap(midstate,midparent))
        # Independent actual midpoint constitutive check against the
        # final thermodynamic state, with no permissive global norm.
        self.set_properties(corrected)
        stress_mid=(before["state"]["stress"]+result["stress"])/2
        creep=(result["creep_strain"]-before["state"]["creep_strain"])/dt
        reference=self.creep(stress_mid,mode)
        norm=np.linalg.norm(reference,axis=-1)
        error=float(np.max(np.divide(np.linalg.norm(creep-reference,axis=-1),norm,out=np.zeros_like(norm),where=norm>0)))
        if error>ACCEPT["constitutive"]:raise StepRejected("independent local midpoint law")
        sig=vm(result["stress"])
        self.set_properties(end)
        upper=self.rates(result["stress"],"upper")
        relaxation=np.divide(sig,3*self.G*upper,out=np.full_like(sig,np.inf),where=(sig>0)&(upper>0))
        tangent=float(relaxation.min()/4)
        inertia=(self.diagnostic["elastic_crossing_time_s"]/tangent)**2
        if inertia>ACCEPT["quasistatic_error"] or np.max(sig/end["cap"])>=1:raise StepRejected("relaxation or strength")
        # Parent spherical measures remain within their reference tangent
        # model domain; original frame-power defect is monitored separately.
        frame=abs(report["reference_frame_work_J"])/max(report["external_basal_dissipation_J"],1.)
        if frame>ACCEPT["quasistatic_error"]:raise StepRejected("frame projection")
        record={"dt_s":dt,"independent_midpoint_constitutive":error,"parent_energy":energy,
                "parent_properties":end["diagnostics"],"tangent_min_s":tangent,"inertia_scale":inertia,
                "rigid_projection_power_fraction":frame,"max_strength_fraction":float(np.max(sig/end["cap"])),
                "R37_mechanical":{k:report[k] for k in ("midpoint_iterations","parent_energy_relative","central_energy_relative","force_relative","torque_relative","mass_error_kg","stress_change_relative")}}
        return after,record


def encode(wrapped):
    return {"state":serialize(wrapped["state"]),"parent":{k:v.tolist() for k,v in wrapped["parent"].items()},
            "solid_angle":wrapped["solid_angle"]}


def decode(wrapped):
    return {"state":restore(wrapped["state"]),"parent":{k:np.asarray(v) for k,v in wrapped["parent"].items()},
            "solid_angle":wrapped["solid_angle"]}
