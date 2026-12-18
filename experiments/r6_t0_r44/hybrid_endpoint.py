"""R44 optional native endpoint path, falling back only on precision failure.

Both routes enforce the original raw constitutive and energy acceptance.
An actual branch that fails the FP64 increment gate uses the already
qualified extended-precision endpoint. Other failures remain failures.
"""
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import cg, splu, LinearOperator
from centennial import Centennial, viscosity, RADIUS
from secular import ACCEPT, require, Rejected, vm, Q
from stable_midpoint import StableProjectedCentennial
from zero_increment_endpoint import project_zero_increment

def project_native(model,state,mode):
    from secular import returned
    m=model.m;du=np.zeros_like(state["u"]);start_geo=state["geo"]
    gravity=m.columns.shape_stiffness(start_geo,m.columns.shape_matrix(state["u"]))
    temp=state["heat"]/model.capacity
    def evaluate(du,tangent,save=False):
        geo=model.geometry(state["u"]+du,start_geo);strain=m.strain(du)
        resultant=np.zeros((m.nt,3));D=np.zeros((m.nt,3,3)) if tangent else None
        heat=np.zeros_like(state["heat"]);stress=np.empty_like(state["stress"]) if save else None
        stored=0.;plastic=0.;ratio=0.;constitutive=0.
        for i,sample in enumerate(model.samples):
            C,cap,w,T,P,margin,V=model.coefficients(sample,geo,temp,mode);valid=w>0
            require(np.min(margin[valid])>0,"endpoint phase")
            old=state["stress"][i];new,lam,J=returned(old+C*strain,1/C,cap,tangent)
            identity=np.all(strain==0,axis=1)&(vm(old)/cap<=1+1e-12)
            new[identity]=old[identity];lam[identity]=0.
            if tangent:
                J[identity]=0.
                idx=np.flatnonzero(identity)
                J[idx[:,None],np.arange(3)[None,:],np.arange(3)[None,:]]=C[identity]
            resultant+=w[:,None]*new
            if tangent:D+=w[:,None,None]*J
            if save:
                stress[i]=new;mid=(old+new)/2;ds=new-old
                elastic=ds/C;flow=lam[:,None]*Q*new
                diff=elastic+flow-strain
                denominator=np.linalg.norm(elastic,axis=1)+np.linalg.norm(flow,axis=1)+np.linalg.norm(strain,axis=1)
                local_error=float(np.max(np.linalg.norm(diff[valid],axis=1)/np.maximum(denominator[valid],1e-30),initial=0))
                constitutive=max(constitutive,local_error)
                require(local_error<=ACCEPT["constitutive"],"endpoint constitutive consistency")
                loss=np.sum(mid*(lam[:,None]*Q*new),axis=1)*m.area*w
                require(np.min(loss[valid])>=-1e-8,"endpoint negative plastic work")
                heat[:,sample[0]]+=loss;plastic+=float(loss.sum())
                stored+=float(np.sum(m.area*w*np.sum(mid*ds/C,axis=1)))
                ratio=max(ratio,float(np.max(vm(new[valid])/cap[valid])))
        basal=state["basal"]+m.foundation*du
        residual=geo["force"].ravel()-m.internal(resultant)-basal
        return geo,residual,D,stress,heat,stored,plastic,basal,ratio,constitutive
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
    geo,residual,D,stress,heat,stored,plastic,basal,ratio,constitutive=evaluate(du,False,True)
    delta=m.columns.true_delta(start_geo,geo)
    basal_storage=float(np.sum((basal-state["basal"])*(basal+state["basal"])/(2*m.foundation)))
    defect=delta+stored+plastic+basal_storage
    result=state|{"u":state["u"]+du,"geo":geo,"stress":stress,"basal":basal,"heat":state["heat"]+heat}
    result["ledger"]=state["ledger"].copy();result["ledger"][0]+=delta
    return result,{"equilibrium_iterations":logs,"max_displacement_correction_m":float(np.max(np.linalg.norm(du.reshape(-1,2),axis=1))),"GPE_delta_J":delta,"elastic_delta_J":stored,"basal_storage_delta_J":basal_storage,"plastic_heat_J":plastic,"unbalanced_energy_J":defect,"max_yield_ratio":ratio,"geometry_area_relative":float(np.max(abs(geo["face"]/start_geo["face"]-1))),"constitutive_max_relative":constitutive,"precision":"NATIVE_FP64"}


class HybridProjectedCentennial(StableProjectedCentennial):
    def step(self,before,dt,mode=1.):
        state,report=Centennial.step(self,before,dt,mode)
        # Reconstruct the physical work scale of the full composite step.
        scale=max(abs(report["GPE_change_J"])+abs(report["external_basal_driver_work_J"])+abs(report["membrane_stored_change_J"]+report["membrane_viscous_J"]+report["membrane_plastic_J"]+report["basal_storage_change_J"]+report["basal_heat_J_external_owner"]),1.)
        try:
            corrected,projection=project_native(self,state,mode)
        except Rejected as exc:
            if str(exc)!="endpoint constitutive consistency":
                raise
            corrected,projection=project_zero_increment(self,state,mode)
            projection["fallback_reason"]=str(exc)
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
