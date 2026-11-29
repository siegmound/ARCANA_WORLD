"""Experimental solidus references and a hole-aware RTpress data topology."""
from pathlib import Path
import json
import shutil
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r7"))
from r7_science import k14
from admission import digest,load

PIN=load(HERE/"phase_sources.json")

def rtpress(raw, expected, output):
    names=["density_melt.dat","heat_capacity_melt.dat","thermal_exp_melt.dat","adiabat_temp_grad_melt.dat"]
    P=T=mask=None
    digests={}
    for name in names:
        p=raw/name
        digests[name]=digest(p)
        if digests[name] != expected[name]:
            raise ValueError("RTPRESS_SOURCE_DIGEST")
        grid=np.loadtxt(p).reshape(1000,1000,3)
        a,b=grid[:,0,0],grid[0,:,1]
        valid=grid[:,:,2]>1e-15
        if mask is None:
            P,T,mask=a.copy(),b.copy(),valid
        else:
            if not np.array_equal(P,a) or not np.array_equal(T,b):
                raise ValueError("RTPRESS_GRID")
            mask &= valid
    bounds=PIN["RTpress_rectangle_Pa_K"]
    i=np.flatnonzero((P>=bounds[0][0])&(P<=bounds[0][1]))
    j=np.flatnonzero((T>=bounds[1][0])&(T<=bounds[1][1]))
    sub=mask[np.ix_(i,j)]
    cells=sub[1:,1:] & sub[:-1,1:] & sub[1:,:-1] & sub[:-1,:-1]
    np.savez_compressed(output,p_pa=P[i],t_k=T[j],valid_nodes=sub,interpolation_cells=cells)
    return dict(valid_nodes=int(sub.sum()),total_nodes=sub.size,interpolable_cells=int(cells.sum()),
                total_cells=cells.size,source_sha=digests,composition="pure MgSiO3 liquid",
                full_arcana_EOS=False)

def control(c,t):
    lo,hi=c["solidus_K"]
    if t<lo: return "BELOW_SOURCE_SOLIDUS"
    if t<=hi: return "OVERLAPS_SOURCE_SOLIDUS"
    if "liquidus_K" in c and t>c["liquidus_K"][-1]: return "ABOVE_SOURCE_LIQUIDUS"
    return "ABOVE_SOURCE_SOLIDUS"

def run(dest, raw, parent):
    expected={k.split(maxsplit=1)[1]:k.split(maxsplit=1)[0]
              for k in (raw/"SHA256SUMS").read_text().splitlines()}
    tab=rtpress(raw,expected,dest.with_name("RTpress_domain.npz"))
    old=load(parent/"sources/pure_Fe_driving_force_final.json")
    fe=[]
    for v in old["pure_Fe_hcp"]:
        t=v["T_K"]
        q=[]
        for n in PIN["Fe_review"]["orders"]:
            # Relative drive within each source. No alignment of absolute Gibbs zeros.
            q.append((k14.gibbs("Fe_liq",323e9,t,"cold_ratio",n)
                      -k14.gibbs("hcp",323e9,t,"cold_ratio",n))/96.48533212)
        fe.append(dict(prior=v,quadrature_shift_relative=abs(float(q[0]/q[1]-1))))
    row=dict(RTpress=tab,melt_controls=PIN["controls"],
             source_classes_at_135_GPa={str(t):[control(c,t) for c in PIN["controls"]]
                                        for t in PIN["classify_temperatures_K"]},
             candidate_Arcana_deep_mantle="UNKNOWN_NO_MATCHED_PTX",
             Fe=fe,Fe_attribution=dict(numerical_quadrature="bounded by order comparison",
                 other_implementation_errors="not excluded by quadrature control",
                 model_and_scientific_uncertainty="not identifiable separately from these data"),
             LAMMPS=dict(executables={x:shutil.which(x) for x in ("lmp","lmp_mpi","lammps")},
                         potential="refined Zhai EAM not found as a separately versioned setfl in archived deposit",
                         published_archive_license="CC-BY-4.0 applies to deposited files",
                         GPU="eam/alloy/gpu or eam/alloy/kk conditional on supported build; CPU double reference first",
                         executions=0),
             Quantum_ESPRESSO=dict(pw=shutil.which("pw.x"),role="possible DFT reference only",
                 prerequisites=["same XC functional","documented high pressure semicore PAW",
                                "converged k mesh, cutoff, supercell and electronic temperature"],executions=0))
    with dest.open("x") as f:
        json.dump(row,f,indent=2,allow_nan=False);f.write("\n")

if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:]))
