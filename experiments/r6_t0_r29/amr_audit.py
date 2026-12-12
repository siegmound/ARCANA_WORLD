"""Reconstruct the native affine AMR operator and reconcile both interface sides."""
from collections import defaultdict
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

import numpy as np
from scipy import sparse
from scipy.optimize import linear_sum_assignment
from scipy.sparse.linalg import norm as snorm

from baseline import HERE,PARENT,REPO,read,sha,write

sys.path.insert(0,str(HERE.parent/"r6_t0_r28"))
from aspect_audit import load
from aspect_cycles import constraint


def norm(v):
    return float(np.linalg.norm(v))


def interface_evidence(paths):
    pairs=defaultdict(lambda:{0:[],1:[]})
    for path in paths:
        for line in path.open():
            key,side,*record=line.split()
            pairs[key][int(side)].append(list(map(float,record)))
    if not pairs:
        raise ValueError("No coarse/fine support")
    sums=[]
    scale=0.
    local=[]
    position_error=0.
    normal_error=0.
    measure_error=0.
    velocity_jump=0.
    work_jump=0.
    work_scale=0.
    for key,sides in sorted(pairs.items()):
        c,f=(np.array(sides[k]) for k in (0,1))
        if c.shape!=(25,15) or f.shape!=c.shape or not np.isfinite(c).all() or not np.isfinite(f).all():
            raise ValueError(f"Interface coverage mismatch {key}")
        dp=np.linalg.norm(c[:,None,3:6]-f[None,:,3:6],axis=2)
        i,j=linear_sum_assignment(dp)
        c,f=c[i],f[j]
        position_error=max(position_error,float(dp[i,j].max()))
        normal_error=max(normal_error,float(np.max(np.linalg.norm(c[:,6:9]+f[:,6:9],axis=1))))
        measure_error=max(measure_error,float(np.max(abs(c[:,1]-f[:,1])/c[:,1])))
        velocity_jump=max(velocity_jump,float(np.max(np.linalg.norm(c[:,9:12]-f[:,9:12],axis=1))))
        cont, fine=c[:,1]@c[:,12:15],f[:,1]@f[:,12:15]
        fc,ff=np.sum(c[:,9:12]*c[:,12:15],axis=1),np.sum(f[:,9:12]*f[:,12:15],axis=1)
        work_jump+=float(c[:,1]@fc+f[:,1]@ff)
        work_scale+=float(c[:,1]@abs(fc)+f[:,1]@abs(ff))
        sums.append(cont+fine)
        pair_scale=norm(cont)+norm(fine)
        scale+=pair_scale
        local.append({"cell_face_subface_neighbor":key,"coarse_force":cont.tolist(),"fine_force":fine.tolist(),
                      "pair_relative_force_jump":norm(cont+fine)/max(pair_scale,1e-300)})
    return {"pairs":len(local),"position_max_error_m":position_error,"normal_max_error":normal_error,
            "measure_max_relative_error":measure_error,"velocity_trace_max_jump_m_s":velocity_jump,
            "signed_integrated_force_residual":norm(np.sum(sums,axis=0))/scale,
            "signed_integrated_work_residual":abs(work_jump)/work_scale,
            "rms_force_jump_relative":sum(norm(v) for v in sums)/scale,"pair_integrals":local}


def transfer(out,ranks):
    def states(phase):
        rows={}
        for rank in range(ranks):
            for line in (out/f"R29_{phase}_r{rank}.dat").open():
                c,flag,local,i,comp,owned,u,v=line.split()
                key=(c,int(local),int(comp))
                if key in rows:
                    raise ValueError("Duplicate owned cell incidence")
                rows[key]=(int(flag) if flag.isdigit() else ord(flag),int(i),int(owned),float(u),float(v))
        return rows

    names=("before_transfer","after_transfer","reinitialization_1")
    pre,post,init=(states(name) for name in names)
    pre_cells={k[0] for k in pre}
    final_cells={k[0] for k in post}
    retained=pre.keys()&post.keys()
    vel=sorted(k for k in retained if k[2]<3)
    p=sorted(k for k in retained if k[2]==3)
    def pair(keys,component,level):
        a,b=(np.array([phase[k][level] for k in keys]) for phase in (pre,post))
        if component=="pressure":
            raw=float(np.mean(b-a))
            return {"gauge_removed_relative":norm(b-a-raw)/max(norm(a-a.mean()),1e-300),"raw_mean_shift_Pa":raw}
        return {"relative":norm(b-a)/max(norm(a),1e-300)}
    def moments(phase):
        values=[]
        for rank in range(ranks):
            values.extend([list(map(float,l.split()[1:])) for l in (out/f"R29_{phase}_moments_r{rank}.dat").open()])
        return np.sum(values,axis=0)
    moments_obs={name:moments(name).tolist() for name in names}
    return {"native_transfer_observed":True,"pre_cells":len(pre_cells),"post_cells":len(final_cells),
            "effective_refined_parents":sorted(pre_cells-final_cells),
            "mark_flags_before_balance":sorted({k[0] for k,v in pre.items() if v[0]}),
            "new_cells":sorted(final_cells-pre_cells),
            "retained_cell_velocity":pair(vel,"velocity",3),
            "retained_cell_pressure":pair(p,"pressure",3),
            "transfer_then_reinitialize_DOF_relative":norm(np.array([post[k][3]-init[k][3] for k in post]))/
                                         max(norm(np.array([post[k][3] for k in post])),1e-300),
            "volume_and_first_moments":moments_obs,
            "conservation_scope":"Native mapped geometry changes across the mesh. First moments are observed. No mechanical conserved prognostic integral is imposed on the static Stokes fixture.",
            "separate_transfer_coupon":"See polynomial transfer certificate if separately acquired."}


def audit(case):
    out=case/"output"
    spec=read(case/"CASE_SPEC.json")
    ranks=spec["ranks"]
    def arrays(prefix,suffix):
        return [load(out/f"{prefix}_s0_r{r}_{suffix}.dat") for r in range(ranks)]
    state=np.vstack(arrays("G46","STATE"))
    state=state[np.argsort(state[:,0])]
    summary=np.vstack(arrays("G46","SUMMARY"))
    assert np.array_equal(state[:,0],np.arange(len(state))) and np.all(summary[:,5]==len(state))
    scale=summary[0,4]
    stokes=state[state[:,1]<4]
    ids=stokes[:,0].astype(int)
    p=stokes[:,1]==3
    c=np.vstack([load(out/f"R29_C_r{r}.dat",4) for r in range(ranks)])
    t,free,lift=constraint(c[c[:,3]<4,:3],ids)
    pressure=p[free]
    gauge=pressure.astype(float)
    native_pressure=set(c[(c[:,1]==-1)&(c[:,3]==3),0].astype(int))
    if not native_pressure:
        raise ValueError("R29 observer omitted native pressure constraints")

    def operator(prefix,order):
        obs=np.vstack(arrays(prefix,"SUMMARY"))
        assert np.all(obs[:,3]==order**3) and np.all(obs[:,4]==scale)
        km=np.vstack(arrays(prefix,"KM"))
        coupling=np.vstack(arrays(prefix,"B"))
        k=sparse.coo_matrix((np.r_[km[:,2],scale*coupling[:,2],scale*coupling[:,2]],
           (np.r_[km[:,0],coupling[:,0],coupling[:,1]].astype(int),
            np.r_[km[:,1],coupling[:,1],coupling[:,0]].astype(int))),shape=(len(state),len(state))).tocsr()
        b=np.zeros(len(state))
        acts=np.vstack(arrays(prefix,"ACTION"))
        assert len(set(acts[:,0]))==len(acts)
        b[acts[:,0].astype(int)]=acts[:,1]
        return k[ids][:,ids],b[ids]
    k5,b5=operator("G46",5)
    k7,b7=operator("R27_Q7",7)
    den=norm(b5)
    pre=np.loadtxt(out/"r23_cycle_1_state.dat",skiprows=1) if ranks==1 else None
    results={}
    for q,k,b in ((5,k5,b5),(7,k7,b7)):
        k_c=(t.T@k@t).tocsr()
        rhs=t.T@(b-k@lift)
        mode=norm(k_c@gauge)/(snorm(k_c)*norm(gauge))
        load_compat=abs(gauge@rhs)/(norm(gauge)*norm(rhs))
        metrics={}
        for name,field in (("final",stokes[:,5]),("pre",pre)):
            if field is None:
                continue
            x=field.copy()
            x[p]/=scale
            r=t.T@(k@x-b)
            metrics[name]={"aggregate":norm(r)/den,"velocity":norm(r[~pressure])/den,"pressure":norm(r[pressure])/den,
                           "constraint":norm(x-t@x[free]-lift)/norm(x)}
        results[str(q)]={"residual":metrics,"pressure_constant":mode,"RHS_compatibility":float(load_compat)}
    native_matrix_parity=None
    if ranks==1:
        a=np.loadtxt(out/"r23_cycle_1_matrix.dat",ndmin=2)
        shift=np.array([0,(~p).sum()])
        rr=shift[a[:,0].astype(int)]+a[:,2].astype(int)
        cc=shift[a[:,1].astype(int)]+a[:,3].astype(int)
        diag=(a[:,0]==1)&(a[:,1]==1)&(a[:,4]!=0)
        assert np.all(rr[diag]==cc[diag]) and set(ids[rr[diag]])==native_pressure
        live=sparse.coo_matrix((a[:,4],(rr,cc)),shape=(len(ids),len(ids))).tocsr()
        reconstructed=t.T@k5@t
        native_matrix_parity=float(snorm(live[free][:,free]-reconstructed)/snorm(reconstructed))
    boundary={}
    for suffix in ("PV5","PV7","PSALL7","PSINT7"):
        a=np.vstack(arrays("G46",suffix))
        v=np.zeros(len(state))
        v[a[:,0].astype(int)]=a[:,1]
        boundary[suffix]=t.T@v[ids]
    flux={"Q5_volume_face":norm(boundary["PV5"]-boundary["PSALL7"]),
          "Q7_volume_face":norm(boundary["PV7"]-boundary["PSALL7"]),
          "projected_interior_flux":norm(boundary["PSINT7"])}
    surface=interface_evidence([out/f"R29_interfaces_r{r}.dat" for r in range(ranks)])
    trans=transfer(out,ranks)
    prior=PARENT/"work/aspect_native_AMR_1/output"
    parity={}
    if ranks==1:
        for name in ("G46_s0_r0_STATE.dat","G46_s0_r0_KM.dat","G46_s0_r0_ACTION.dat","r23_cycle_1_state.dat","r23_cycle_1_matrix.dat"):
            parity[name]=sha(prior/name)==sha(out/name)
    cells=set()
    for rank in range(ranks):
        mapped={l.split()[0] for l in (out/f"G45_s0_r{rank}_CELLS.dat").open()}
        assert not cells&mapped
        cells.update(mapped)
    observed={l.split()[0] for l in (prior/"G45_s0_r0_CELLS.dat").open()}
    native_compat=all(parity.values()) and cells==observed
    contract=read(HERE/"contract.json")["ASPECT"]
    op_pass=all(x["residual"]["final"]["aggregate"]<=contract["external_threshold"]
        and x["pressure_constant"]<=contract["matrix_parity"] and x["RHS_compatibility"]<=contract["matrix_parity"]
        and x["residual"]["final"]["constraint"]<=contract["matrix_parity"] for x in results.values())
    iface_pass=max(surface["signed_integrated_force_residual"],surface["signed_integrated_work_residual"])<=contract["interface_relative_weak_gate"]
    return {"verdict":"PASS" if (op_pass and iface_pass and native_compat and native_matrix_parity is not None
                                and native_matrix_parity<=contract["matrix_parity"]) else "FAIL_R29_ADAPTIVE_GATE",
      "ranks":ranks,"owned_cells":len(cells),"owned_cell_ids":sorted(cells),"observer_parity":parity,
      "same_refinement_topology_as_R28":cells==observed,"Q5_volume_RHS_norm":den,"Q5_Q7":results,
      "full_native_condensed_matrix_relative":native_matrix_parity,"native_pressure_affine_rows":len(native_pressure),
      "volume_and_face":flux,"interface":surface,"transfer":trans,
      "gates":{"operator":op_pass,"interfaces_integrated":iface_pass,"observer_and_topology":native_compat},
      "weak_balance_note":"Projected FE residual and face-integrated traction/work tests are separate from pointwise tractions.",
      "physical_authority":False}


if __name__=="__main__":
    case,target=map(Path,sys.argv[1:])
    write(target,audit(case))
