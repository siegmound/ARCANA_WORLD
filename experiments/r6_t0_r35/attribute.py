"""Decompose retained R34 interface tractions without modifying the gate."""
from collections import defaultdict
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import linear_sum_assignment
from initialize import PARENT, read, sha, write


def audit():
    path=PARENT/"native_amr_trace_1/output/R29_interfaces_r0.dat"
    pairs=defaultdict(lambda:{0:[],1:[]})
    for line in path.read_text().splitlines():
        key,side,*record=line.split()
        pairs[key][int(side)].append([float(x) for x in record])
    rows=[]
    scale=work_scale=0.
    for key,sides in sorted(pairs.items()):
        c,f=(np.array(sides[k]) for k in (0,1))
        assert c.shape==f.shape==(25,15)
        i,j=linear_sum_assignment(np.linalg.norm(c[:,None,3:6]-f[None,:,3:6],axis=2))
        c,f=c[i],f[j]
        p0,p1=(-a[:,2,None]*a[:,6:9] for a in (c,f))
        t0,t1=(a[:,12:15] for a in (c,f))
        v0,v1=(a[:,9:12] for a in (c,f))
        w0,w1=c[:,1],f[:,1]
        s0,s1=t0-p0,t1-p1
        pressure=w0@p0+w1@p1
        viscous=w0@s0+w1@s1
        geometry=-(w0[:,None]*((c[:,2]+f[:,2])/2)[:,None]*(c[:,6:9]+f[:,6:9])).sum(axis=0)
        quadrature=(w1-w0)@t1
        trace=float(w0@np.einsum("ij,ij->i",v1-v0,t1))
        work_pressure=float(w0@np.einsum("ij,ij->i",v0,p0)+w1@np.einsum("ij,ij->i",v1,p1))
        work_visc=float(w0@np.einsum("ij,ij->i",v0,s0)+w1@np.einsum("ij,ij->i",v1,s1))
        raw=w0@t0+w1@t1
        assert np.linalg.norm(raw-pressure-viscous)<1e-10
        scale+=np.linalg.norm(w0@t0)+np.linalg.norm(w1@t1)
        work_scale+=float(w0@abs(np.einsum("ij,ij->i",v0,t0))+w1@abs(np.einsum("ij,ij->i",v1,t1)))
        rows.append(dict(subface=key,pressure_N=pressure.tolist(),viscous_N=viscous.tolist(),raw_N=raw.tolist(),
                         normal_mismatch_pressure_witness_N=geometry.tolist(),quadrature_weight_witness_N=quadrature.tolist(),
                         trace_work_witness_W=trace,pressure_work_W=work_pressure,viscous_work_W=work_visc))
    totals={k:np.sum([r[k] for r in rows],axis=0).tolist() for k in rows[0] if k!="subface"}
    force=np.linalg.norm(totals["raw_N"])/scale
    work=abs(totals["pressure_work_W"]+totals["viscous_work_W"])/work_scale
    old=read(PARENT/"aspect.json")
    assert abs(force-old["measurements"]["signed_integrated_force_residual"])<1e-13
    assert abs(work-old["measurements"]["signed_integrated_work_residual"])<1e-13
    return {"raw_sha256":sha(path),"subfaces":rows,"totals":totals,"force_scale_N":scale,"work_scale_W":work_scale,
            "force_relative":force,"work_relative":work,"threshold":1e-4,"verdict":"FAIL_PRESERVED",
            "weak_operator":old["measurements"]["Q5_Q7_operator_aggregate"],
            "scope":"Pressure and viscous additive; geometry, quadrature and trace are separate sensitivity witnesses, not additive residual corrections. Continuous FE weak residual does not enforce pointwise stress continuity."}


if __name__=="__main__":
    write(Path(sys.argv[1]),audit())
