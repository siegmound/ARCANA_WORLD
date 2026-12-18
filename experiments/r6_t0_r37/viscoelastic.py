"""Short-time, ratified regional viscoelastic model with nonzero equilibrium prestress.

The exact R36 raw viscous solution is retained. This new model initializes
elastic stress on the same isostatic reference and resolves a bounded creep
perturbation in a co-moving tangent representation.
"""
from pathlib import Path
import math
import sys
import json
import numpy as np
from scipy.spatial.transform import Rotation
from regimes import CODE,REPO,R36,PARENT,Model,read,sha,write,elastic,baseline,R,YEAR,RADIUS
from elastic_candidate import plane_stress
from material_step import (PatchState,Energy,StepLimits,advance,measure,safe_geometry_time)
from nonlinear import pre_for_nodes

GRAIN=0.001
MIN_GRAIN=(.0001,.001)
ACCEPT={"constitutive":.05,"equilibrium":1e-10,"energy":1e-8,"mass":1e-12,
        "geometry_halving":1e-6,"stress_increment_halving":.01,
        "stress_uncertainty":.05,"quasistatic_error":.01,"parameter_drift":1e-6}
MAX_ITER=60


def tensors(sig):
    x,y,g=np.moveaxis(sig,-1,0)
    mean=(x+y)/3
    return np.stack((x-mean,y-mean,-mean,g),axis=-1)


def vm(sig):
    s=tensors(sig)
    return np.sqrt(1.5*(s[...,0]**2+s[...,1]**2+s[...,2]**2+2*s[...,3]**2))


class Candidate:
    def __init__(self,work):
        self.work=work
        self.model=Model(read(PARENT/"contract.json"))
        self.ids=self.model.ids
        self.ts=list(self.model.elements)
        self.dofs=np.array([v[0] for v in self.model.elements.values()])
        self.B=np.array([v[1] for v in self.model.elements.values()])
        self.area=np.array([v[2] for v in self.model.elements.values()])
        rows=[v[4] for v in self.model.elements.values()]
        self.w=np.array([v[3][3] for v in self.model.elements.values()])
        self.layer=np.array([[x["layer"] for x in group] for group in rows])
        self.P=np.array([[x["P_Pa"] for x in group] for group in rows])
        self.T=np.array([[x["T_K"] for x in group] for group in rows])
        self.pore=np.array([[x["pore_Pa"] for x in group] for group in rows])
        self.cap=np.array([[x["friction_differential_Pa"] for x in group] for group in rows])
        self.C=np.array([[plane_stress(x) for x in group] for group in rows])
        self.G=np.array([[elastic(x)[0] for x in group] for group in rows])
        self.Kbulk=np.array([[elastic(x)[1] for x in group] for group in rows])
        self.S=np.linalg.inv(self.C)
        self.nu=np.array([[elastic(x)[3] for x in group] for group in rows])
        self.diagnostic=read(work/"elastic_diagnostic.json")
        self.s0=np.array([self.diagnostic["depth_stresses"][str(t)]["stress_plane_Pa"] for t in self.ts])
        self.K=np.zeros((self.model.n,self.model.n))
        for dofs,B,a,C,w in zip(self.dofs,self.B,self.area,self.C,self.w,strict=True):
            self.K[np.ix_(dofs,dofs)]+=a*B.T@np.einsum("i,ijk->jk",w,C)@B
        assert np.min(np.linalg.eigvalsh(self.K[np.ix_(self.model.free,self.model.free)]))>0
        self.patch=PatchState.from_snapshot(read(R36/"transfer.json")["regional_numerical_state"])
        self.central=[self.ts.index(int(t)) for t in self.patch.element_ids]
        self.loc=[self.ids.index(int(n)) for n in self.patch.node_ids]
        self.pre=pre_for_nodes(set(self.ids))
        self.thermal_power=np.zeros((len(self.central),2))
        for ii,t in enumerate(self.patch.element_ids):
            nodes=self.model.packet["triangles"][t]
            area=measure(self.patch)["area_m2"][ii]
            for j,layer in enumerate(("crust","mantle")):
                # Upward heat flux q = k dT/dz, with z increasing down.
                powers=[]
                for n in nodes:
                    p=self.pre[n]
                    pre=f"layer{j+1}"
                    thickness=p[pre+"_z1_m"]-p[pre+"_z0_m"]
                    top_slope=p[pre+"_c1_k_m"]
                    bottom_slope=top_slope+2*p[pre+"_c2_k_m2"]*thickness+3*p[pre+"_c3_k_m3"]*thickness**2
                    power=p[layer+"_conductivity_w_m_k"]*(bottom_slope-top_slope)+p[layer+"_heat_production_w_m3"]*thickness
                    powers.append(power)
                self.thermal_power[ii,j]=area*np.mean(powers)

    def forces(self,s):
        f=np.zeros(self.model.n)
        resultants=np.einsum("ti,tij->tj",self.w,s)
        for dofs,B,area,resultant in zip(self.dofs,self.B,self.area,resultants,strict=True):
            f[dofs]+=area*B.T@resultant
        return f

    def rates(self,s,mode):
        sigma=vm(s)
        P,T=self.P,self.T
        mantle=self.layer==2
        # Same invariant convention as the isolated ASPECT adapter.
        tau=sigma/math.sqrt(3)
        f=2/math.sqrt(3)
        d=f*1.5e-15*tau*GRAIN**-3*np.exp(-(375000+P*6e-6)/(R*T))
        dis=f*1.1e-16*tau**3.5*np.exp(-(530000+P*14e-6)/(R*T))
        if mode=="upper":
            # 1 mm lower bound for mantle grain size, conservative marginal
            # parameter envelopes; GBS is a competitor included in the bound.
            d=f*1.5e-15*tau*.001**-3*np.exp(-(325000+P*2e-6)/(R*T))
            dis=f*1.1e-16*tau**3.5*np.exp(-(480000+P*10e-6)/(R*T))
            for n in (2.6,3.2):
                for size in (.6,.8):
                    gbs=10**5.6*(sigma/1e6)**n/1000**size*np.exp(-425000/(R*T))
                    if n==2.6 and size==.6:
                        upper_gbs=gbs
                    else: upper_gbs=np.maximum(upper_gbs,gbs)
            dis+=upper_gbs
        water=np.maximum(.5*self.pore,1e6)/1e6
        w=np.clip((P-560e6)/140e6,0,1)
        a=(1-w)/3.5+w/2
        logC=(1-w)*(np.log(1e6)+(np.log(1e-15)+9.3*np.log(10)-.49*np.log(water)+(118000+P*2.59e-6)/(R*T))/3.5)
        logC+=w*(np.log(1e6)+(np.log(1e-15)+7.9*np.log(10)-.49*np.log(water)+(77000+P*2.59e-6)/(R*T))/2)
        q=1e-15*(sigma/np.exp(logC))**(1/a)
        qdiff=.4*(sigma/1e6)*np.exp(-220000/(R*T))/1000**2
        if mode=="upper":
            water*=10
            q=np.zeros_like(sigma)
            for logA,Q,n,da,dq,dn in ((-9.3,118000,3.5,.66,5000,.2),(-7.9,77000,2,.34,8000,.1)):
                for aa in (logA-da,logA+da):
                    for qq in (Q-dq,Q+dq):
                        for nn in (n-dn,n+dn):
                            for V in (.14e-6,5.04e-6):
                                for r in (.36,.62):
                                    q=np.maximum(q,10**aa*water**r*(sigma/1e6)**nn*np.exp(-(qq+P*V)/(R*T)))
            qdiff=.4*(sigma/1e6)*np.exp(-165000/(R*T))/100**2
        value=np.where(mantle,d+dis,q+qdiff)
        return value

    def creep(self,s,mode):
        sigma=vm(s)
        rates=self.rates(s,mode)
        dev=tensors(s)
        factor=np.divide(1.5*rates,sigma,out=np.zeros_like(sigma),where=sigma>0)
        return factor[...,None]*np.stack((dev[...,0],dev[...,1],2*dev[...,3]),axis=-1)

    def freeze(self):
        positive=vm(self.s0)>0
        rate=self.rates(self.s0,"upper")
        stress=vm(self.s0)
        assert np.all(stress<self.cap)
        # Conservative relaxation derivative across the bounded mechanism
        # ensemble: max stress exponent <4; additional stiffness factor
        # accounts for the plane-stress rather than scalar shear operator.
        local=np.divide(stress,3*self.G*rate,out=np.full_like(stress,np.inf),where=positive&(rate>0))
        effective=float(local.min())
        tangent=effective/4
        crossing=self.diagnostic["elastic_crossing_time_s"]
        inertia=(crossing/tangent)**2
        assert inertia<=ACCEPT["quasistatic_error"], (inertia,tangent,crossing)
        # 0.5% of the fastest tangent relaxation over BOTH steps:
        # reserve a factor 2 against changes in the bounded envelope.
        horizon=.005*tangent
        dt=horizon/2
        # Initial stress balances unchanged load with rigid Euler advection.
        resid=self.forces(self.s0)-self.model.rhs
        assert np.linalg.norm(resid[self.model.free])/np.linalg.norm(self.model.rhs[self.model.free])<=1e-10
        return {"authority":"User R37 explicit ratification of short-time prestressed viscoelastic aggregate, grain sizes, isolated pores, and conditional T2",
                "scope":"authorial regional physical model; initial isostatic PRE mass reference, no WORLD_HISTORY or global qualification",
                "R36_archive_sha256":baseline()["archive_sha256"],"R35_contract_sha256":sha(PARENT/"contract.json"),
                "elastic_diagnostic_sha256":sha(self.work/"elastic_diagnostic.json"),"solver_sha256":sha(Path(__file__)),
                "R33_operator_sha256":sha(CODE.parent/"r6_t0_r33/material_step.py"),"python_sha256":sha(Path(sys.executable).resolve()),
                "model":{"grain_nominal_m":GRAIN,"grain_crust_range_m":[.0001,.01],"grain_mantle_range_m":[.001,.01],
                         "fluid_path":"no connected intergranular film; pressure-solution excluded by explicit model ratification",
                         "creep":"nominal diffusion+dislocation on shared stress; GBS alternative included in conservative upper envelope",
                         "elastic":"AK135 analogue PRE density, plane stress perturbation about hydrostatic PRE; prestress equilibrium",
                         "thermal":"PRE conduction and radiogenic heat retained, plus internal creep dissipation; separate extensive thermal anomaly with baseline T",
                         "geometry":"co-rotating material patch with independent rigid Euler quaternion and sub-ULP displacement",
                         "forcing":"R35 unchanged isostatic, basal Couette with stationary mantle, outer Euler, one GPE"},
                "limits":{"effective_min_s":effective,"tangent_min_s":tangent,"elastic_crossing_s":crossing,
                          "quasistatic_inertia_scale":inertia,"short_horizon_s":horizon,"forcing_expiry_s":YEAR,
                          "event":"interior same-plate patch, no internal contact; bound two steps by short horizon",
                          "dt_s":dt,"geometry_orientation_floor":1e-8,"historical_ceiling_s":10*YEAR},
                "initial_stress_range_Pa":[float(stress.min()),float(stress.max())],"max_strength_fraction":float(np.max(stress/self.cap)),
                "acceptance":ACCEPT,"budget":{"CPU":1,"wall_s":600,"virtual_memory_GiB":16,
                      "nominal_steps":2,"continuous_replay_steps":2,"half_steps":4,"upper_envelope_steps":2,"max_midpoint_iterations":MAX_ITER},
                "physical_admission":"SHORT_TIME_MODEL_AUTHORITY_AND_BOUND_PASS"}

    def initial(self):
        return {"clock_s":0.,"stress":self.s0.copy(),"displacement":np.zeros(self.model.n),
                "creep_strain":np.zeros_like(self.s0),"heat_J":np.zeros((len(self.central),2)),
                "volume_log_change":np.zeros((len(self.central),2)),
                "elastic_energy_delta_J":np.zeros((len(self.central),2)),
                "patch":self.patch}

    def step(self,state,dt,mode,contract):
        m=self.model
        old=state["stress"]
        mid=old.copy()
        matrix=self.K/2+np.diag(m.drag/dt)
        free=m.free
        scale=np.linalg.norm(m.rhs[free])
        diagnostics=[]
        for _ in range(MAX_ITER):
            creep=self.creep(mid,mode)
            source=self.forces(np.einsum("tijk,tik->tij",self.C,creep))
            rhs=m.rhs-self.forces(old)+dt/2*source
            du=np.zeros(m.n)
            du[free]=np.linalg.solve(matrix[np.ix_(free,free)],rhs[free])
            strain=np.einsum("tij,tj->ti",self.B,du[self.dofs])
            increment=np.einsum("tijk,tik->tij",self.C,strain[:,None,:]-dt*creep)
            newmid=old+increment/2
            # Test the constitutive response at the new stress.
            next_creep=self.creep(newmid,mode)
            diff=np.linalg.norm(next_creep-creep)/max(np.linalg.norm(next_creep),1e-100)
            norms=np.linalg.norm(next_creep,axis=-1)
            local=float(np.max(np.divide(np.linalg.norm(next_creep-creep,axis=-1),norms,
                                       out=np.zeros_like(norms),where=norms>0)))
            residual=self.forces(newmid)+m.drag*du/dt-m.rhs
            error=np.linalg.norm(residual[free])/scale
            diagnostics.append({"constitutive_relative":float(diff),"local_constitutive_max_relative":local,"mechanical_relative":float(error)})
            if diff<=1e-10 and local<=ACCEPT["constitutive"] and error<=ACCEPT["equilibrium"]:
                break
            mid=newmid
        else:
            raise RuntimeError("midpoint iteration failed")
        mid=newmid
        new=old+increment
        sigma_new=vm(new)
        assert np.max(sigma_new/self.cap)<1
        basal=-m.drag*(m.rigid+du/dt)
        reaction=self.forces(mid)-m.gpe-basal
        assert np.linalg.norm(reaction[free])/scale<=ACCEPT["equilibrium"]
        total=m.gpe+basal+reaction
        moment=float(np.sum(m.xy[:,0]*total.reshape(-1,2)[:,1]-m.xy[:,1]*total.reshape(-1,2)[:,0]))
        force_scale=max(sum(np.linalg.norm(x.reshape(-1,2),axis=1).sum() for x in (m.gpe,basal,reaction)),1.)
        force_error=float(np.linalg.norm(total.reshape(-1,2).sum(axis=0))/force_scale)
        torque_error=abs(moment)/(force_scale*np.max(np.linalg.norm(m.xy,axis=1)))
        assert max(force_error,torque_error)<=1e-10
        elastic_increment=strain[:,None,:]-dt*creep
        # Midpoint stress work gives stable elastic energy increment even
        # when the absolute prestress energy is much larger.
        stored=np.einsum("tij,tij->ti",mid,elastic_increment)
        diss=dt*np.einsum("tij,tij->ti",mid,creep)
        assert np.min(diss)>=-1e-24
        diss=np.maximum(diss,0.)
        local_work=np.einsum("tij,tj->ti",mid,strain)
        parent_storage=float(np.sum(self.area[:,None]*self.w*stored))
        parent_diss=float(np.sum(self.area[:,None]*self.w*diss))
        parent_work=float(du@total)
        parent_res=abs(parent_work-parent_storage-parent_diss)/max(abs(parent_work)+abs(parent_storage)+parent_diss,1.)
        assert parent_res<=ACCEPT["energy"]
        heat=np.zeros((len(self.central),2))
        elastic_delta=np.zeros_like(heat)
        volume_delta=np.zeros_like(heat)
        central_force=np.zeros(m.n)
        center_body=np.zeros(m.n)
        results=np.einsum("ti,tij->tj",self.w,mid)
        for pos,i in enumerate(self.central):
            dofs=self.dofs[i];a=self.area[i];B=self.B[i]
            gpe=m.elements[self.ts[i]][5]
            basal_local=basal[dofs]*(a/3)/np.repeat(m.mass[dofs[::2]//2],2)
            center_body[dofs]+=gpe+basal_local
            central_force[dofs]+=a*B.T@results[i]-gpe-basal_local
            for j in (0,1):
                mask=self.layer[i]==j+1
                w=self.w[i,mask]
                heat[pos,j]=a*(w@diss[i,mask])
                elastic_delta[pos,j]=a*(w@stored[i,mask])
                # Plane stress volume strain includes the out-of-plane
                # elastic response; deviatoric creep is incompressible.
                v=(elastic_increment[i,mask,0]+elastic_increment[i,mask,1])*(1-2*self.nu[i,mask])/(1-self.nu[i,mask])
                volume_delta[pos,j]=float(w@v/w.sum())
        boundary_work=float(du@central_force)
        body_work=float(du@center_body)
        storage=float(elastic_delta.sum())
        dissip=float(heat.sum())
        center_res=abs(boundary_work+body_work-storage-dissip)/max(abs(boundary_work)+abs(body_work)+abs(storage)+dissip,1.)
        assert center_res<=ACCEPT["energy"]
        # PRE conduction/radiogenic heat plus dissipated creep energy are
        # retained by an extensive on-owner thermal anomaly. R33 mechanical
        # ledger exports dissipation to that separately owned thermal state.
        thermal=state["heat_J"]+heat+self.thermal_power*dt
        heat_capacity=np.array(self.patch.mass_kg)*np.array(self.patch.heat_capacity_J_kg_K)
        temp_delta=thermal/heat_capacity
        vol=state["volume_log_change"]+volume_delta+3e-5*(heat+self.thermal_power*dt)/heat_capacity
        density=np.array(self.patch.density_kg_m3)*np.exp(-vol)
        disp=state["displacement"]+du
        q3=(du.reshape(-1,2)@m.basis)[self.loc]
        vertex=np.array(state["patch"].vertices)
        q3-=vertex*np.sum(q3*vertex,axis=1)[:,None]
        velocity=q3/dt
        speed=np.linalg.norm(velocity,axis=1)
        limits=StepLimits(YEAR,contract["limits"]["short_horizon_s"],YEAR,YEAR,
                          contract["limits"]["short_horizon_s"],contract["limits"]["dt_s"],10*YEAR)
        patch,report=advance(state["patch"],velocity,dt,limits,density,state["patch"].temperature_K,
                             Energy(boundary_work,body_work,storage,dissip,0.,0.,dissip),
                             speed_upper_m_s=2*speed+1e-30,orientation_floor=1e-8,energy_abs_J=1e-6,
                             energy_rel=ACCEPT["energy"],tangent_rel=1e-12)
        assert patch.mass_kg==self.patch.mass_kg
        # Exact Euler rotation is separate from representable local geometry.
        rotation=Rotation.from_rotvec(np.array(m.packet["euler_rad_per_year"])*(state["clock_s"]+dt)/YEAR)
        global_xyz=rotation.apply(np.array(patch.vertices))
        # Negligible P,T changes are independently bounded, not ignored in
        # the physical state. Worst Arrhenius sensitivity is deliberately
        # conservative over the resolved PRE domain.
        Tchange=float(np.max(abs(temp_delta)))
        Pchange=float(np.max(abs(vol)))*float(self.P.max())
        log_rate_bound=(530000+float(self.P.max())*20e-6)/(R*float(self.T.min())**2)*Tchange+20e-6/(R*float(self.T.min()))*Pchange
        assert log_rate_bound<=ACCEPT["parameter_drift"]
        # Compare actual stress change to authorised short-time envelope.
        stress_relative=float(np.max(vm(new-self.s0)/np.maximum(vm(self.s0),1e-10)))
        assert stress_relative<=ACCEPT["stress_uncertainty"]
        saved={"clock_s":state["clock_s"]+dt,"stress":new,"displacement":disp,
               "creep_strain":state["creep_strain"]+dt*creep,"heat_J":thermal,"volume_log_change":vol,
               "elastic_energy_delta_J":state["elastic_energy_delta_J"]+elastic_delta,"patch":patch}
        report={k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in report.items()}
        report|={"midpoint_iterations":diagnostics,"parent_energy_relative":parent_res,"central_energy_relative":center_res,
                 "force_relative":force_error,"torque_relative":torque_error,"thermal_anomaly_J":thermal.tolist(),
                 "temperature_delta_K":temp_delta.tolist(),"P_change_bound_Pa":Pchange,"T_change_max_K":Tchange,
                 "log_rate_drift_bound":log_rate_bound,"stress_change_relative":stress_relative,
                 "increment_displacement_m":du.reshape(-1,2).tolist(),"physical_xyz":global_xyz.tolist(),
                 "reference_frame_work_J":float(dt*m.rigid@total),"external_basal_dissipation_J":float(dt*np.sum(m.drag*(m.rigid+du/dt)**2)),
                 "central_cut_reaction_N":central_force.reshape(-1,2)[self.loc].tolist()}
        return saved,report


def serialize(state):
    return {k:(v.snapshot() if isinstance(v,PatchState) else v.tolist() if isinstance(v,np.ndarray) else v) for k,v in state.items()}


def restore(value):
    return {k:(PatchState.from_snapshot(v) if k=="patch" else np.array(v) if isinstance(v,list) else v) for k,v in value.items()}


if __name__=="__main__":
    p=Path(sys.argv[2])
    if sys.argv[1]=="freeze":
        obj=Candidate(p)
        write(p/"physical_contract.json",obj.freeze())
