"""R40 midpoint thermal coefficient reevaluation; same constitutive law."""
from secular import Secular, ACCEPT, require, viscosity, vm, returned, Q, Rejected, RADIUS
from scipy import sparse
from scipy.sparse.linalg import cg
import time
import numpy as np

class ThermalMidpoint(Secular):
    def local(self,before,du,geo,dt,mode,tangent,save=False,temperature_override=None):
        m=self.m; strain=m.strain(du);temperature=before["heat"]/self.capacity if temperature_override is None else temperature_override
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

    def step(self,before,dt,mode=1.):
        started=time.monotonic();m=self.m
        du=before["v"]*dt
        logs=[]
        # Midpoint heat predictor uses the same conservative thermal owner.
        Tbefore=before["heat"]/self.capacity
        thermal_guess,_,_=self.thermal(before["geo"],Tbefore,dt)
        viscous_guess=np.zeros_like(thermal_guess)
        for i,sample in enumerate(self.samples):
            j=sample[0]
            _,_,w,_,_,_,V=self.coefficients(sample,before["geo"],Tbefore,mode)
            old=before["stress"][i]
            viscous_guess[:,j]+=self.m.area*w*dt*np.sum(V*old*old,axis=1)
        Tmid=Tbefore+.5*(thermal_guess+viscous_guess)/self.capacity
        for i in range(12):
            geo_end=self.geometry(before["u"]+du,before["geo"])
            geo_mid=self.geometry(before["u"]+du/2,before["geo"])
            delta=self.m.columns.energy_difference(before["geo"],geo_end)
            f=geo_mid["force"].ravel()
            denom=float(du@du)
            correct=0. if denom==0 else (-delta-f@du)/denom
            correction=correct*du
            force=f
            resultant,D,_,_,report=self.local(before,du,geo_end,dt,mode,True,temperature_override=Tmid)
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
        resultant,_,new_stress,heat,report=self.local(before,du,geo_end,dt,mode,False,True,temperature_override=Tmid)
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
        thermal,external_heat,radio=self.thermal(geo_mid,Tmid,dt)
        new_heat=before["heat"]+heat+thermal
        layer_increment=float(np.sum(new_heat-before["heat"]))
        thermal_balance=abs(layer_increment-(float(np.sum(heat))+external_heat+radio))/max(abs(layer_increment)+abs(external_heat)+abs(radio)+abs(float(np.sum(heat))),1.)
        require(thermal_balance<=ACCEPT["energy"],"thermal ledger")
        thermal_drift=0.;midpoint_material_drift=0.
        phase_end=1e9
        Tbefore=before["heat"]/self.capacity;Tafter=new_heat/self.capacity
        for sample in self.samples:
            j=sample[0]
            _,_,w,T,P,margin,V=self.coefficients(sample,geo_end,Tafter,mode)
            phase_end=min(phase_end,float(np.min(margin[w>0],initial=1e9)))
            eta0=viscosity(j,sample[-1]+Tbefore[:,j],mode)
            eta1=viscosity(j,T,mode)
            thermal_drift=max(thermal_drift,float(np.max(abs(np.log(eta1/eta0)))))
            eta_pred=viscosity(j,sample[-1]+Tmid[:,j],mode)
            eta_corrected=viscosity(j,sample[-1]+(Tbefore[:,j]+Tafter[:,j])/2,mode)
            midpoint_material_drift=max(midpoint_material_drift,float(np.max(abs(np.log(eta_corrected/eta_pred)))))
        require(phase_end>0 and midpoint_material_drift<=ACCEPT["thermal_property_drift"],"evolving thermal midpoint material validity")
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
            "temperature_viscosity_log_drift":thermal_drift,"midpoint_material_log_drift":midpoint_material_drift,"end_solidus_margin_K":phase_end,"wall_s":time.monotonic()-started}
        state={"u":before["u"]+du,"v":du/dt,"stress":new_stress,"basal":new_b,"heat":new_heat,
               "clock":before["clock"]+dt,"prestrain":before["prestrain"],"geo":geo_end,
               "ledger":before["ledger"]+np.array([delta,driver_work,basal_heat,external_heat,radio])}
        return state,record
