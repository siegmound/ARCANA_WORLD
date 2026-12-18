"""Conservative, phase-limited global membrane Maxwell-plastic integration.

Reference volumes exactly partition SOURCE material owners. The active
lithosphere is a coherent thermal-LAB continuum; the mantle below it is
an explicitly external basal and compensation reservoir. Midpoint loads
are computed from the constrained gravitational potential. The underlying
clock is physical seconds; no rigid SOURCE trajectory is imposed.
"""
from pathlib import Path
import math
import time
import json
import sys
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import cg
from membrane import Membrane,returned,vm,Q
from phase_reference import solidus
from global_initialization import SOURCE,PRE,G,RADIUS,read,sha,SECONDS_PER_YEAR
YEAR=SECONDS_PER_YEAR
ACCEPT={"mass":1e-12,"energy":1e-8,"equilibrium":1e-10,"constitutive":.05,
        "geometry_area":1e-6,"displacement_increment":.01,"stress_increment":.01,
        "GPE_discrete_gradient_correction":1e-6,"phase_margin_K":0.,"thermal_property_drift":1e-6}
class Rejected(Exception):pass

def require(test,reason):
    if not test:raise Rejected(reason)

def viscosity(layer,T,mode=1.):
    # Effective, observationally bounded decadal aggregate law. The
    # temperature knots are the R40 authorial model, not mineral assays.
    anchors=(np.array([280.,500.,800.,1100.,1200.]),np.array([24.,24.,22.,20.,20.])) if layer==0 else (np.array([280.,600.,1000.,1400.,1800.]),np.array([24.,24.,23.,21.,20.]))
    return mode*10**np.interp(T,*anchors)

class Secular:
    def __init__(self,parent,prestress,depth_count=16):
        self.m=Membrane(parent,depth_count);m=self.m
        self.prestress=Path(prestress)
        pin=read(self.prestress/"prestress.json")
        assert pin["equilibrium_relative"]<=ACCEPT["equilibrium"] and pin["max_yield_ratio"]<=1+1e-12
        assert pin["refined_force_relative"]<.001
        self.samples=[]
        total=np.zeros((m.nt,2))
        for layer,depth,C,cap,w,T in m.depth_samples():
            tf=(depth-(m.thick[:,0] if layer else 0))/m.thick[:,layer]
            self.samples.append((layer,tf,C,w,T))
            total[:,layer]+=m.area*w
        assert np.max(abs(total/m.face_volumes-1))<1e-12
        self.capacity=m.face_volumes*np.stack((m.rc,m.rm),axis=1)*1000.
        self.basal_eta=1e19
        self.basal_drag=m.foundation*self.basal_eta/(m.columns.rm.repeat(2).astype(float)*4480.**2)
        pre=dict(zip(read(SOURCE/(PRE+".json"))["field_order"],np.loadtxt(SOURCE/(PRE+".dat"),skiprows=1).T,strict=True))
        self.conductivity=np.stack([np.mean(pre[k][m.faces],axis=1) for k in ("crust_conductivity_w_m_k","mantle_conductivity_w_m_k")],axis=1)
        self.radiogenic=np.stack([np.mean(pre[k][m.faces],axis=1) for k in ("crust_heat_production_w_m3","mantle_heat_production_w_m3")],axis=1)*m.face_volumes
        coeff=m.temp_coeff
        self.flux_ref=np.stack((self.conductivity[:,0]*coeff[0][:,1]/m.thick[:,0],
          .5*(self.conductivity[:,0]*(coeff[0][:,1]+2*coeff[0][:,2]+3*coeff[0][:,3])/m.thick[:,0]+self.conductivity[:,1]*coeff[1][:,1]/m.thick[:,1]),
          self.conductivity[:,1]*(coeff[1][:,1]+2*coeff[1][:,2]+3*coeff[1][:,3])/m.thick[:,1]),axis=1)

    def geometry(self,u,guess=None):
        return self.m.columns.fields(np.asarray(u).reshape(-1,2),guess)
    def initial(self):
        m=self.m
        with np.load(self.prestress/"prestress.npz") as data:
            stress=data["stress"];basal=data["basal_force"];prestrain=data["reference_displacement"]
        assert stress.shape==(len(self.samples),m.nt,3)
        return {"u":np.zeros(2*m.n),"v":np.zeros(2*m.n),"stress":stress,"basal":basal,
            "heat":np.zeros((m.nt,2)),"clock":0.,"prestrain":prestrain,"geo":self.geometry(np.zeros(2*m.n)),
            "ledger":np.zeros(5)}

    def coefficients(self,sample,geo,temperature,mode):
        m=self.m;layer,tf,C,w,T0=sample
        z,a,b=(np.asarray(geo[k],float) for k in ("z","a","b"))
        c=(z-a)[m.faces].mean(axis=1);mt=(a-b)[m.faces].mean(axis=1)
        depth=c*tf if layer==0 else c+mt*tf
        P=G*(m.rc*np.minimum(depth,c)+m.rm*np.maximum(depth-c,0))
        pore=G*1000*depth if layer==0 else 0.
        cap=2*(P-pore)*.6/(np.sqrt(1+.6**2)-.6)
        cap=np.where(w>0,cap,1.)
        T=T0+temperature[:,layer]
        margin=(1200.-T) if layer==0 else (solidus(P)-T)
        eta=viscosity(layer,T,mode)
        V=np.array([1/6,1/2,1.])[None,:]/eta[:,None]
        return C,cap,w,T,P,margin,V

    def thermal(self,geo,temp,dt):
        m=self.m;z,a,b=(np.asarray(geo[k],float) for k in ("z","a","b"))
        thickness=np.stack(((z-a)[m.faces].mean(axis=1),(a-b)[m.faces].mean(axis=1)),axis=1)
        resist=thickness/(2*self.conductivity)
        q=self.flux_ref.copy()
        q[:,0]+=temp[:,0]/resist[:,0]
        q[:,1]+=(temp[:,1]-temp[:,0])/resist.sum(axis=1)
        q[:,2]-=temp[:,1]/resist[:,1]
        radii=np.stack((z[m.faces].mean(axis=1),a[m.faces].mean(axis=1),b[m.faces].mean(axis=1)),axis=1)
        areas=np.asarray(geo["face"],float)[:,None]*radii*radii
        flux=q*areas
        addition=dt*(np.diff(flux,axis=1)+self.radiogenic)
        return addition,float(dt*np.sum(flux[:,2]-flux[:,0])),float(dt*np.sum(self.radiogenic))

    def local(self,before,du,geo,dt,mode,tangent,save=False):
        m=self.m; strain=m.strain(du);temperature=before["heat"]/self.capacity
        resultant=np.zeros((m.nt,3));D=np.zeros((m.nt,3,3)) if tangent else None
        new_stress=np.empty_like(before["stress"]) if save else None
        heat=np.zeros((m.nt,2))
        plastic=0.;viscous=0.;storage=0.;max_ratio=0.;max_error=0.;phase=1e9;max_rate=0.;min_tau=1e30
        for i,sample in enumerate(self.samples):
            layer=sample[0];C,cap,w,T,P,margin,V=self.coefficients(sample,geo,temperature,mode)
            valid=w>0
            phase=min(phase,float(np.min(margin[valid],initial=1e9)))
            require(phase>0,"solid phase applicability")
            old=before["stress"][i]
            compliance=1/C+dt/2*V
            trial=((1/C-dt/2*V)*old+strain)/compliance
            stress,lam,J=returned(trial,compliance,cap,tangent)
            mid=(stress+old)/2
            resultant+=w[:,None]*mid
            if tangent:D+=w[:,None,None]*J/2
            if save:
                new_stress[i]=stress
                ds=stress-old
                elastic=ds/C
                creep=dt*V*mid
                flow=lam[:,None]*Q*stress
                diff=elastic+creep+flow-strain
                denominator=np.linalg.norm(elastic,axis=1)+np.linalg.norm(creep,axis=1)+np.linalg.norm(flow,axis=1)+np.linalg.norm(strain,axis=1)
                max_error=max(max_error,float(np.max(np.linalg.norm(diff[valid],axis=1)/np.maximum(denominator[valid],1e-30),initial=0)))
                rate=(creep+flow)/dt
                max_rate=max(max_rate,float(np.max(np.linalg.norm(rate[valid],axis=1),initial=0)))
                max_ratio=max(max_ratio,float(np.max(vm(stress[valid])/cap[valid],initial=0)))
                min_tau=min(min_tau,float(np.min((1/C[valid])/V[valid],initial=1e30)))
                vpower=np.sum(mid*creep,axis=1)
                ppower=np.sum(mid*flow,axis=1)
                require(np.min(ppower[valid],initial=0)>=-1e-8,"negative local plastic work")
                weights=m.area*w
                vh=weights*vpower;ph=weights*ppower
                heat[:,layer]+=vh+ph
                viscous+=float(vh.sum());plastic+=float(ph.sum())
                storage+=float(np.sum(weights*np.sum(mid*elastic,axis=1)))
        return resultant,D,new_stress,heat,{"membrane_viscous_J":viscous,"membrane_plastic_J":plastic,
            "membrane_stored_change_J":storage,"constitutive_max_relative":max_error,"max_yield_ratio":max_ratio,
            "min_solidus_margin_K":phase,"max_creep_plastic_rate_s_inverse":max_rate,"min_Maxwell_mode_s":min_tau}

    def basal(self,before,du,dt,mode):
        m=self.m;drag=self.basal_drag*mode
        h=dt*m.foundation/(2*drag)
        old=before["basal"]
        new=((1-h)*old+m.foundation*(du-dt*m.basal_reference))/(1+h)
        mid=(old+new)/2;tangent=m.foundation/(2*(1+h))
        return new,mid,tangent,drag

    def step(self,before,dt,mode=1.):
        started=time.monotonic();m=self.m
        du=before["v"]*dt
        logs=[]
        for i in range(12):
            geo_end=self.geometry(before["u"]+du,before["geo"])
            geo_mid=self.geometry(before["u"]+du/2,before["geo"])
            delta=self.m.columns.energy_difference(before["geo"],geo_end)
            f=geo_mid["force"].ravel()
            denom=float(du@du)
            correct=0. if denom==0 else (-delta-f@du)/denom
            correction=correct*du
            force=f
            resultant,D,_,_,report=self.local(before,du,geo_end,dt,mode,True)
            new_b,mid_b,kb,drag=self.basal(before,du,dt,mode)
            residual=force-m.internal(resultant)-mid_b
            rel=float(np.linalg.norm(residual)/np.linalg.norm(force))
            correction_rel=float(np.linalg.norm(correction)/np.linalg.norm(f))
            logs.append({"iteration":i,"mechanical_relative":rel,"GPE_correction_relative":correction_rel})
            print("midpoint",before["clock"],dt,i,rel,correction_rel,flush=True)
            if rel<=ACCEPT["equilibrium"]:break
            H=m.assemble(D)+sparse.diags(kb)
            diagonal=sparse.diags(1/H.diagonal())
            update,info=cg(H,residual,M=diagonal,rtol=1e-11,atol=0.,maxiter=500)
            if info: update=m.solve_linear(H,residual)
            du+=update
        else:raise Rejected("midpoint mechanical convergence")
        require(correction_rel<=ACCEPT["GPE_discrete_gradient_correction"],"GPE endpoint potential derivative agreement")
        resultant,_,new_stress,heat,report=self.local(before,du,geo_end,dt,mode,False,True)
        require(report["constitutive_max_relative"]<=ACCEPT["constitutive"],"constitutive residual")
        require(report["max_yield_ratio"]<=1+1e-12,"Coulomb yield")
        require(report["min_Maxwell_mode_s"]>0,"positive relaxation time")
        # Work-conjugate Maxwell support (midpoint rule).
        basal_storage=float(np.sum(mid_b*(new_b-before["basal"])/m.foundation))
        basal_heat=float(dt*np.sum(mid_b*mid_b/drag))
        driver_work=float(-dt*np.dot(mid_b,m.basal_reference))
        mechanical_sum=report["membrane_stored_change_J"]+report["membrane_viscous_J"]+report["membrane_plastic_J"]+basal_storage+basal_heat
        mechanical_input=-delta+driver_work
        energy_error=abs(mechanical_input-mechanical_sum)/max(abs(delta)+abs(driver_work)+abs(mechanical_sum),1.)
        require(energy_error<=ACCEPT["energy"],"mechanical energy closure")
        thermal,external_heat,radio=self.thermal(geo_mid,before["heat"]/self.capacity,dt)
        new_heat=before["heat"]+heat+thermal
        layer_increment=float(np.sum(new_heat-before["heat"]))
        thermal_balance=abs(layer_increment-(float(np.sum(heat))+external_heat+radio))/max(abs(layer_increment)+abs(external_heat)+abs(radio)+abs(float(np.sum(heat))),1.)
        require(thermal_balance<=ACCEPT["energy"],"thermal ledger")
        thermal_drift=0.
        phase_end=1e9
        Tbefore=before["heat"]/self.capacity;Tafter=new_heat/self.capacity
        for sample in self.samples:
            j=sample[0]
            _,_,w,T,P,margin,V=self.coefficients(sample,geo_end,Tafter,mode)
            phase_end=min(phase_end,float(np.min(margin[w>0],initial=1e9)))
            eta0=viscosity(j,sample[-1]+Tbefore[:,j],mode)
            eta1=viscosity(j,T,mode)
            thermal_drift=max(thermal_drift,float(np.max(abs(np.log(eta1/eta0)))))
        require(phase_end>0 and thermal_drift<=ACCEPT["thermal_property_drift"],"evolving thermal material validity")
        residual=float(np.max(abs(geo_end["mass"]/m.columns.mass0-1)))
        require(residual<=ACCEPT["mass"],"physical stocks")
        # Conservative approximation error of the reference membrane:
        # exact sphere evolves for mass/GPE; strain uses reference tangent.
        angular=np.max(np.linalg.norm((before["u"]+du).reshape(-1,2),axis=1))/RADIUS
        area_change=float(np.max(abs(geo_end["face"]/before["geo"]["face"]-1)))
        require(angular<.001 and area_change<.001,"reference tangent geometry limit")
        record=report|{"dt_s":dt,"iterations":logs,"equilibrium_relative":rel,"energy_relative":energy_error,
            "thermal_relative":thermal_balance,"GPE_change_J":delta,"external_basal_driver_work_J":driver_work,
            "basal_storage_change_J":basal_storage,"basal_heat_J_external_owner":basal_heat,"external_thermal_J":external_heat,
            "radiogenic_J":radio,"lithosphere_heat_change_J":layer_increment,"mass_relative":residual,
            "max_angular_reference_drift":float(angular),"max_face_area_step_change":area_change,
            "temperature_viscosity_log_drift":thermal_drift,"end_solidus_margin_K":phase_end,"wall_s":time.monotonic()-started}
        state={"u":before["u"]+du,"v":du/dt,"stress":new_stress,"basal":new_b,"heat":new_heat,
               "clock":before["clock"]+dt,"prestrain":before["prestrain"],"geo":geo_end,
               "ledger":before["ledger"]+np.array([delta,driver_work,basal_heat,external_heat,radio])}
        return state,record

def compare(start,whole,half):
    du=whole["u"]-start["u"];dh=half["u"]-start["u"]
    ds=whole["stress"]-start["stress"];df=half["stress"]-start["stress"]
    area=float(np.max(abs(whole["geo"]["face"]/half["geo"]["face"]-1)))
    displacement=float(np.linalg.norm(du-dh)/max(np.linalg.norm(dh),1e-30))
    stress=float(np.linalg.norm(ds-df)/max(np.linalg.norm(df),1e-30))
    return {"geometry_area_relative":area,"displacement_increment_relative":displacement,"stress_increment_relative":stress}

def pilot(parent,prestress,out):
    model=Secular(parent,prestress)
    before=model.initial()
    contract={"scope":"R40 global authorial thermal-LAB Maxwell-plastic membrane",
        "year_s":YEAR,"nominal_viscosity_law":{"type":"effective decadal log10 eta vs material temperature knots","crust":[[280,24],[500,24],[800,22],[1100,20],[1200,20]],"mantle":[[280,24],[600,24],[1000,23],[1400,21],[1800,20]],
        "uncertainty_factors":[1/3,1.,3.],"basal_viscosity_Pa_s":1e19},"physical_source_analogs":["https://doi.org/10.1029/2022JB024683","https://www.sciencedirect.com/science/article/abs/pii/S0031920118303121","https://doi.org/10.1029/2014GC005507","https://doi.org/10.1002/nme.1620220310","https://doi.org/10.1029/2002GC000433"],
        "thermochemistry":"solid dry aggregate reference with isolated pore support; active mantle limited to 50 K below dry solidus; compensation reservoir is external to membrane and receives basal dissipation",
        "initialization_sha256":sha(Path(parent)/"phase_reference.json"),"prestress_sha256":sha(Path(prestress)/"prestress.npz"),"acceptance":ACCEPT,
        "source_Euler":"300 km diffuse basal mechanical driver, actual velocities solved freely; no sharp fault displacement",
        "geometry":"exact spherical volume and material stocks, reference tangent membrane strain with independently monitored geometry approximation",
        "pilot_step_s":.1*YEAR,"CPU":1,"memory_limit_GiB":32,"max_wall_s":900}
    (out/"launch_contract.json").write_text(json.dumps(contract,indent=2)+"\n")
    dt=contract["pilot_step_s"];results=[]
    for attempt in range(3):
        try:
            a,r1=model.step(before,dt)
            b,r2=model.step(before,dt/2)
            c,r3=model.step(b,dt/2)
            errors=compare(before,a,c)
            results.append({"dt_s":dt,"status":"OBSERVED","error":errors,"full":r1,"half1":r2,"half2":r3})
            if errors["geometry_area_relative"]<=ACCEPT["geometry_area"] and errors["displacement_increment_relative"]<=ACCEPT["displacement_increment"] and errors["stress_increment_relative"]<=ACCEPT["stress_increment"]:
                results[-1]["status"]="NUMERICAL_PILOT_PASS"
                np.savez_compressed(out/"pilot_state.npz",u=c["u"],v=c["v"],stress=c["stress"],basal=c["basal"],heat=c["heat"],clock=c["clock"],ledger=c["ledger"])
                break
        except Rejected as exc:
            results.append({"dt_s":dt,"status":"REJECTED","reason":str(exc)})
        dt/=2
        (out/"pilot_result.json").write_text(json.dumps(results,indent=2)+"\n")
        print(results[-1]["status"],results[-1].get("reason",""),flush=True)
    (out/"pilot_result.json").write_text(json.dumps(results,indent=2)+"\n")
    print(results[-1]["status"],flush=True)

if __name__=="__main__":
    pilot(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]))
