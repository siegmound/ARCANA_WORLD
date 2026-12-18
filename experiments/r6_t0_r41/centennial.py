"""R41 conservative continuation with secular basal viscosity and finite compensation."""
import json
from pathlib import Path
import numpy as np
import time
from scipy import sparse
from scipy.sparse.linalg import cg, splu, LinearOperator
from secular import viscosity, RADIUS
from secular_updated import ThermalMidpoint
from secular import ACCEPT, require, YEAR
from vertical import FiniteColumns

def basal_viscosity(clock,mode):
    # Effective basal relaxation age law; endpoints correspond to the
    # R40 decade and centennial upper-mantle observational estimates.
    elapsed=max(0.,clock-10*YEAR)
    return mode*(1e19+(3e20-1e19)*(-np.expm1(-elapsed/(50*YEAR))))

class Centennial(ThermalMidpoint):
    def __init__(self,parent,prestress):
        super().__init__(parent,prestress)
        self.m.columns=FiniteColumns(parent)

    def geometry(self,u,guess=None):
        require(guess is not None,"finite compensation requires inherited ash stocks")
        return self.m.columns.geometry_with_stock(np.asarray(u).reshape(-1,2),guess)

    def basal(self,before,du,dt,mode):
        m=self.m;eta=basal_viscosity(before["clock"]+dt/2,mode)
        drag=m.foundation*eta/(m.columns.rm.repeat(2).astype(float)*4480.**2)
        h=dt*m.foundation/(2*drag)
        old=before["basal"]
        new=((1-h)*old+m.foundation*(du-dt*m.basal_reference))/(1+h)
        mid=(old+new)/2;tangent=m.foundation/(2*(1+h))
        return new,mid,tangent,drag

    def vertical_return(self,state,geo,mode):
        from secular import vm,returned,Q
        heat=np.zeros_like(state["heat"])
        stress=state["stress"].copy()
        stored=0.;diss=0.;maximum=0.;margin=1e9
        for index,sample in enumerate(self.samples):
            C,cap,w,T,P,phase,_=self.coefficients(sample,geo,state["heat"]/self.capacity,mode)
            valid=w>0
            margin=min(margin,float(np.min(phase[valid],initial=1e9)))
            require(margin>0,"vertical solid phase applicability")
            old=stress[index]
            # Return at fixed tangential strain; pressure redistribution can
            # change the Coulomb surface without tangential boundary work.
            new,lam,_=returned(old,1/C,cap,False)
            mid=(old+new)/2
            elastic=(new-old)/C
            plastic=lam[:,None]*Q*new
            local_work=np.sum(mid*plastic,axis=1)
            require(np.min(local_work[valid],initial=0)>=-1e-8,"vertical plastic work sign")
            change=np.sum(mid*elastic,axis=1)
            weights=self.m.area*w
            heat[:,sample[0]]+=weights*local_work
            stored+=float(np.sum(weights*change))
            diss+=float(np.sum(weights*local_work))
            stress[index]=new
            maximum=max(maximum,float(np.max(vm(new[valid])/cap[valid],initial=0)))
        error=abs(stored+diss)/max(abs(stored)+abs(diss),1.)
        require(maximum<=1+1e-12,f"vertical plastic endpoint strength {maximum:.12g}")
        return state|{"geo":geo,"stress":stress,"heat":state["heat"]+heat},{"stored_J":stored,"heat_J":diss,"relative":error,"max_yield_ratio":maximum,"phase_margin_K":margin}

    def lateral_step(self,before,dt,mode=1.):
        started=time.monotonic();m=self.m
        du=before["v"]*dt
        logs=[]
        gravity=self.m.columns.shape_stiffness(before["geo"],self.m.columns.shape_matrix(before["u"]))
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
            H0=m.assemble(D)+sparse.diags(kb)
            H=H0+gravity/2
            scale=1/np.sqrt(H0.diagonal())
            diag=sparse.diags(scale)
            factor=splu((diag@H0@diag).tocsc())
            preconditioner=LinearOperator(H.shape,matvec=lambda rhs:scale*factor.solve(scale*rhs))
            update,info=cg(H,residual,M=preconditioner,rtol=1e-11,atol=0.,maxiter=120)
            if info: update=m.solve_linear(H0,residual)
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

    def step(self,before,dt,mode=1.):
        # Strang split: conservative vertical exchange, lateral
        # Maxwell-plastic motion with frozen local ash inventories, then
        # vertical exchange. Entire composite operator is step-doubled.
        c=self.m.columns
        initial=before.copy()
        first,vertical1=c.flow(before["u"],before["geo"],dt/2,basal_viscosity(before["clock"]+dt/4,mode))
        initial,return1=self.vertical_return(initial,first,mode)
        lateral,report=self.lateral_step(initial,dt,mode)
        final,vertical2=c.flow(lateral["u"],lateral["geo"],dt/2,basal_viscosity(before["clock"]+3*dt/4,mode))
        lateral,return2=self.vertical_return(lateral,final,mode)
        diss=vertical1["vertical_dissipation_J"]+vertical2["vertical_dissipation_J"]
        delta=vertical1["vertical_energy_change_J"]+vertical2["vertical_energy_change_J"]
        gpe=report["GPE_change_J"]
        scale=max(abs(gpe)+abs(delta)+abs(report["external_basal_driver_work_J"])+abs(diss),1.)
        vertical_error=(vertical1["vertical_work_absolute_error_J"]+vertical2["vertical_work_absolute_error_J"]+abs(return1["stored_J"]+return1["heat_J"])+abs(return2["stored_J"]+return2["heat_J"]))/scale
        require(vertical_error<=ACCEPT["energy"],f"vertical energy closure {vertical_error:.8g}")
        # The independently computed vertical loss is posted to the
        # external compensation reservoir. Quadrature error is bounded.
        require(delta<=1e-8*scale,"negative vertical dissipation")
        lateral["ledger"]=lateral["ledger"].copy()
        lateral["ledger"][0]+=delta
        lateral["ledger"][2]+=diss
        # Check phase and strength after the vertical split independently;
        # geometry-specific pressure can change at both half transfers.
        margin=1e9;maximum=0.
        from secular import vm
        for index,sample in enumerate(self.samples):
            _,cap,w,T,P,phase,_=self.coefficients(sample,final,lateral["heat"]/self.capacity,mode)
            valid=w>0
            maximum=max(maximum,float(np.max(vm(lateral["stress"][index][valid])/cap[valid],initial=0)))
            margin=min(margin,float(np.min(phase[valid],initial=1e9)))
        require(margin>0 and maximum<=1+1e-12,f"vertical split endpoint strength or phase {maximum:.9g}")
        report["membrane_stored_change_J"]+=return1["stored_J"]+return2["stored_J"]
        report["membrane_plastic_J"]+=return1["heat_J"]+return2["heat_J"]
        report["lithosphere_heat_change_J"]+=return1["heat_J"]+return2["heat_J"]
        report.update(vertical_first=vertical1,vertical_last=vertical2,vertical_return_first=return1,vertical_return_last=return2,vertical_energy_relative=vertical_error,
            GPE_change_J=gpe+delta,external_vertical_reservoir_heat_J=diss,
            basal_heat_J_external_owner=report["basal_heat_J_external_owner"]+diss,
            basal_eta_Pa_s=basal_viscosity(before["clock"]+dt/2,mode),
            final_vertical_max_yield_ratio=maximum,final_vertical_phase_margin_K=margin)
        return lateral,report
