"""Isolated candidate reusing a numerical LU only as a preconditioner.

The current mechanical matrix and residual are still assembled each iterate.
The candidate falls back to fresh solution if Krylov convergence fails.
"""
from thermal_corrected import *

class ReusedPreconditioner(ConservativeCentennial):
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
        thermal_iterations=[]
        cached=None
        factor_count=0
        for thermal_iteration in range(4):
            for i in range(12):
                geo_end=self.geometry(before["u"]+du,before["geo"])
                geo_mid=self.geometry(before["u"]+du/2,before["geo"])
                delta=self.m.columns.energy_difference(before["geo"],geo_end)
                f=geo_mid["force"].ravel()
                denom=float(du@du)
                correct=0. if denom==0 else (-delta-f@du)/denom
                correction=correct*du
                force=f+correction if self.use_discrete_gradient else f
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
                if cached is None:
                    scale=1/np.sqrt(H0.diagonal())
                    diag=sparse.diags(scale)
                    factor=splu((diag@H0@diag).tocsc())
                    cached=(scale,factor)
                    factor_count+=1
                scale,factor=cached
                preconditioner=LinearOperator(H.shape,matvec=lambda rhs:scale*factor.solve(scale*rhs))
                update,info=cg(H,residual,M=preconditioner,rtol=1e-11,atol=0.,maxiter=120)
                if info:
                    cached=None
                    update=m.solve_linear(H0,residual)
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
            thermal_iterations.append(float(midpoint_material_drift))
            require(phase_end>0,"evolving thermal phase applicability")
            if midpoint_material_drift<=ACCEPT["thermal_property_drift"]:break
            Tmid=(Tbefore+Tafter)/2
        else:raise Rejected("evolving thermal midpoint material convergence")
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
            "temperature_viscosity_log_drift":thermal_drift,"midpoint_material_log_drift":midpoint_material_drift,"end_solidus_margin_K":phase_end,"wall_s":time.monotonic()-started,"thermal_midpoint_iterations":thermal_iterations,"lateral_factor_count":factor_count,"GPE_discrete_gradient_applied":self.use_discrete_gradient,"raw_midpoint_equilibrium_relative":float(np.linalg.norm(f-m.internal(resultant)-mid_b)/np.linalg.norm(f))}
        state={"u":before["u"]+du,"v":du/dt,"stress":new_stress,"basal":new_b,"heat":new_heat,
               "clock":before["clock"]+dt,"prestrain":before["prestrain"],"geo":geo_end,
               "ledger":before["ledger"]+np.array([delta,driver_work,basal_heat,external_heat,radio])}
        return state,record

