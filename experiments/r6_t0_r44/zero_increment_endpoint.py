"""R44 extended-precision endpoint projection with exact zero-increment identity.

R42's endpoint projection is a small zero-time numerical consistency
correction within a physical step. Here the exact same return equations
and energy accounting are evaluated with extended-precision endpoint
stress, retained as an explicit numeric-state field. Rounded FP64 residuals
are measured separately. The lateral/vertical provider still uses the
qualified native FP64 constitutive kernel and its original acceptance gates.
"""
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import cg, splu, LinearOperator
from centennial import Centennial, viscosity, RADIUS
from secular import ACCEPT, require, Rejected, vm, Q
from native_return import reference
from stable_midpoint import StableProjectedCentennial

def project_zero_increment(model,state,mode):
    m=model.m;du=np.zeros_like(state["u"]);start_geo=state["geo"]
    gravity=m.columns.shape_stiffness(start_geo,m.columns.shape_matrix(state["u"]))
    temp=state["heat"]/model.capacity
    def evaluate(du,tangent,save=False):
        geo=model.geometry(state["u"]+du,start_geo);strain=m.strain(du)
        resultant=np.zeros((m.nt,3));D=np.zeros((m.nt,3,3)) if tangent else None
        heat=np.zeros_like(state["heat"]);stress=np.empty(state["stress"].shape,dtype=np.longdouble) if save else None
        metrics=[]
        stored=0.;plastic=0.;ratio=0.
        for i,sample in enumerate(model.samples):
            C,cap,w,T,P,margin,V=model.coefficients(sample,geo,temp,mode);valid=w>0
            require(np.min(margin[valid])>0,"endpoint phase")
            old=np.asarray(state["stress"][i],dtype=np.longdouble)
            Cx=np.asarray(C,dtype=np.longdouble);sx=np.asarray(strain,dtype=np.longdouble)
            new,lam,J=reference(old+Cx*sx,1/Cx,np.asarray(cap,dtype=np.longdouble),tangent)
            # If a projection imposes exactly zero strain and the existing
            # stress is already within the frozen Coulomb acceptance, its
            # identity update is an admissible zero-work solution. In
            # particular avoid a sub-ULP return triggered by cap roundoff.
            old_ratio=vm(old)/cap
            identity=np.all(sx==0,axis=1)&(old_ratio<=1+1e-12)
            near_yield=identity&(old_ratio>1)&valid
            new[identity]=old[identity];lam[identity]=0
            if tangent:
                J[identity]=0
                idx=np.flatnonzero(identity)
                J[idx[:,None],np.arange(3)[None,:],np.arange(3)[None,:]]=Cx[identity]
            resultant+=np.asarray(w[:,None]*new,float)
            if tangent:D+=w[:,None,None]*J
            if save:
                stress[i]=new;mid=(old+new)/2;ds=new-old
                elastic=ds/Cx;flow=lam[:,None]*Q*new
                diff=elastic+flow-sx
                denominator=np.linalg.norm(elastic,axis=1)+np.linalg.norm(flow,axis=1)+np.linalg.norm(sx,axis=1)
                error=np.linalg.norm(diff[valid],axis=1)/np.maximum(denominator[valid],1e-30)
                raw_double=(np.asarray(new,float)-np.asarray(old,float))/C
                double_den=np.linalg.norm(raw_double,axis=1)+np.linalg.norm(flow,axis=1)+np.linalg.norm(sx,axis=1)
                double_error=np.linalg.norm((raw_double+flow-sx)[valid],axis=1)/np.maximum(double_den[valid],1e-30)
                peak=float(np.max(error,initial=0))
                metrics.append({"sample":i,"precision_relative":peak,"rounded_FP64_relative":float(np.max(double_error,initial=0)),"zero_increment_identity_count":int(np.count_nonzero(identity&valid)),"zero_increment_near_yield_count":int(np.count_nonzero(near_yield))})
                require(peak<=ACCEPT["constitutive"],f"extended endpoint constitutive consistency {peak:.12g} sample {i}")
                loss=np.sum(mid*(lam[:,None]*Q*new),axis=1)*m.area*w
                require(np.min(loss[valid])>=-1e-8,"endpoint negative plastic work")
                heat[:,sample[0]]+=loss;plastic+=float(loss.sum())
                stored+=float(np.sum(m.area*w*np.sum(mid*ds/C,axis=1)))
                ratio=max(ratio,float(np.max(vm(new[valid])/cap[valid])))
        basal=state["basal"]+m.foundation*du
        residual=geo["force"].ravel()-m.internal(resultant)-basal
        return geo,residual,D,stress,heat,stored,plastic,basal,ratio,metrics
    logs=[]
    for i in range(12):
        geo,residual,D,*_=evaluate(du,True)
        relative=float(np.linalg.norm(residual)/np.linalg.norm(geo["force"]))
        logs.append(relative)
        if relative<=ACCEPT["equilibrium"]:break
        H0=m.assemble(D)+sparse.diags(m.foundation)
        H=H0+gravity
        scale=1/np.sqrt(H0.diagonal());diag=sparse.diags(scale)
        factor=splu((diag@H0@diag).tocsc())
        preconditioner=LinearOperator(H.shape,matvec=lambda rhs:scale*factor.solve(scale*rhs))
        update,info=cg(H,residual,M=preconditioner,rtol=1e-11,atol=0.,maxiter=120)
        require(info==0,"endpoint projection Krylov convergence")
        du+=update
    else:raise Rejected("endpoint constraint convergence")
    geo,residual,D,stress,heat,stored,plastic,basal,ratio,metrics=evaluate(du,False,True)
    delta=m.columns.true_delta(start_geo,geo)
    basal_storage=float(np.sum((basal-state["basal"])*(basal+state["basal"])/(2*m.foundation)))
    defect=delta+stored+plastic+basal_storage
    result=state|{"u":state["u"]+du,"geo":geo,"stress":stress,"basal":basal,"heat":state["heat"]+heat}
    result["ledger"]=state["ledger"].copy();result["ledger"][0]+=delta
    return result,{"equilibrium_iterations":logs,"max_displacement_correction_m":float(np.max(np.linalg.norm(du.reshape(-1,2),axis=1))),"GPE_delta_J":delta,"elastic_delta_J":stored,"basal_storage_delta_J":basal_storage,"plastic_heat_J":plastic,"unbalanced_energy_J":defect,"max_yield_ratio":ratio,"geometry_area_relative":float(np.max(abs(geo["face"]/start_geo["face"]-1))),"precision":"FP80_NUMERIC_STATE","constitutive_max_relative":max(x["precision_relative"] for x in metrics),"rounded_FP64_max_relative":max(x["rounded_FP64_relative"] for x in metrics),"zero_increment_identity_count":sum(x["zero_increment_identity_count"] for x in metrics),"zero_increment_near_yield_count":sum(x["zero_increment_near_yield_count"] for x in metrics)}


class ZeroIncrementProjectedCentennial(StableProjectedCentennial):
    def step(self,before,dt,mode=1.):
        state,report=Centennial.step(self,before,dt,mode)
        # Reconstruct the physical work scale of the full composite step.
        scale=max(abs(report["GPE_change_J"])+abs(report["external_basal_driver_work_J"])+abs(report["membrane_stored_change_J"]+report["membrane_viscous_J"]+report["membrane_plastic_J"]+report["basal_storage_change_J"]+report["basal_heat_J_external_owner"]),1.)
        corrected,projection=project_zero_increment(self,state,mode)
        error=abs(projection["unbalanced_energy_J"])/scale
        require(error+report["energy_relative"]+report["vertical_energy_relative"]<=ACCEPT["energy"],f"endpoint projection energy {error:.12g}")
        require(projection["max_yield_ratio"]<=1+1e-12,"endpoint projection strength")
        corrected["v"]=(corrected["u"]-before["u"])/dt
        angular=float(np.max(np.linalg.norm(corrected["u"].reshape(-1,2),axis=1))/RADIUS)
        area_change=float(np.max(abs(corrected["geo"]["face"]/before["geo"]["face"]-1)))
        require(angular<.001 and area_change<.001,"endpoint projection geometry")
        margin=1e9;capmax=0.;thermal_extra=0.
        for i,sample in enumerate(self.samples):
            C,cap,w,T,P,phase,V=self.coefficients(sample,corrected["geo"],corrected["heat"]/self.capacity,mode)
            valid=w>0; margin=min(margin,float(np.min(phase[valid])));capmax=max(capmax,float(np.max(vm(corrected["stress"][i][valid])/cap[valid])))
            j=sample[0]
            before_mid=sample[-1]+(before["heat"][:,j]+state["heat"][:,j])/(2*self.capacity[:,j])
            after_mid=sample[-1]+(before["heat"][:,j]+corrected["heat"][:,j])/(2*self.capacity[:,j])
            thermal_extra=max(thermal_extra,float(np.max(abs(np.log(viscosity(j,after_mid,mode)/viscosity(j,before_mid,mode))))))
        require(report["midpoint_material_log_drift"]+thermal_extra<=ACCEPT["thermal_property_drift"],"endpoint thermal midpoint applicability")
        require(float(np.max(abs(corrected["geo"]["mass"]/self.m.columns.mass0-1)))<=ACCEPT["mass"],"endpoint mass")
        require(margin>0 and capmax<=1+1e-12,"endpoint projection phase or strength")
        report["GPE_change_J"]+=projection["GPE_delta_J"]
        report["membrane_stored_change_J"]+=projection["elastic_delta_J"]
        report["basal_storage_change_J"]+=projection["basal_storage_delta_J"]
        report["membrane_plastic_J"]+=projection["plastic_heat_J"]
        report["lithosphere_heat_change_J"]+=projection["plastic_heat_J"]
        report["energy_relative"]+=error
        report["constitutive_max_relative"]=max(report["constitutive_max_relative"],projection["constitutive_max_relative"])
        report.update(midpoint_material_log_drift=report["midpoint_material_log_drift"]+thermal_extra,endpoint_projection=projection,endpoint_projection_energy_relative=error,max_angular_reference_drift=angular,max_face_area_step_change=area_change,final_vertical_phase_margin_K=margin,final_vertical_max_yield_ratio=capmax)
        return corrected,report
