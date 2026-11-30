"""Independent postflight of preserved 1/2/4/8-rank states on both meshes."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu

from quadrature import inputs, amr, geometry, tabulate, integrate, Executor, reduced, PIN
from gravity import sealed
from accuracy import refine, components

R12="f33ab30ea7acf2d5eed811f7858e994f535a0609580195665fd21c568d4dd243"
S5="3875a7ed6d69e8af3df8f58263ced432faad703c7c81eea74031aa5c54f5aea3"
TOL=1e-10


def fields(cells,d,states,reference):
    """Return independent L2 and force/work checks for all preserved states."""
    nv,npres=d["nv"],d["npres"]
    p_end=nv+npres
    D=np.column_stack([reference,*[x-reference for x in states]])
    z,w,N,_,Q=tabulate(24,None)
    phys=np.zeros((4, D.shape[1]))
    cross=np.zeros(D.shape[1])
    p_norm=np.zeros(D.shape[1])
    for i,c in enumerate(cells):
        X,J=geometry(c,z)
        E,Ep,*_=d["cell_data"][i]
        local=E@D[:nv]
        wq=w*np.linalg.det(J)
        nodal=np.einsum("qi,iad->qad",N,local[:81].reshape(27,3,-1),optimize=True)
        rot=np.cross(np.eye(3)[:,None,:],X).transpose(1,2,0)@local[81:]
        for index,v in enumerate((nodal+rot,nodal,rot)):
            phys[index]+=np.einsum("qad,qad,q->d",v,v,wq,optimize=True)
        cross+=2*np.einsum("qad,qad,q->d",nodal,rot,wq,optimize=True)
        p_norm+=wq@(Q@(Ep@D[nv:p_end]))**2
    coeff=d["Lift"]@D[p_end:-4]
    tr_norm=np.zeros(D.shape[1])
    full=d["Lift"]@np.column_stack(states)[p_end:-4]
    n=len(states)
    f,m=np.zeros((3,n)),np.zeros((3,n))
    work=np.zeros(n)
    test=np.sin(np.arange(nv)+.234)
    for i,(E,_,H,mu,wf,normal,X) in enumerate(d["face_data"]):
        span=slice(4*i,4*i+4)
        tr_norm+=wf@(mu@coeff[span])**2
        l=mu@full[span]
        f+=-(normal.T*wf)@l
        m+=-(np.cross(X,normal).T*wf)@l
        work+=-(wf*(H@(E@test)))@l
    net=d["F"][:nv-3].reshape(-1,3).sum(axis=0)
    results=[]
    for k,x in enumerate(states):
        react=-d["Dc"].T@x[p_end:-4]
        delta=x[:nv]-reference[:nv]
        energy=max(0.,float(delta@(d["A"]@delta)))
        base_energy=float(reference[:nv]@(d["A"]@reference[:nv]))
        scale=max(1.,np.linalg.norm(react))
        j=k+1
        norm=lambda arr:float(np.sqrt(arr[j])/max(1.,np.sqrt(arr[0])))
        results.append(dict(velocity_L2=norm(phys[0]),energy=float(np.sqrt(energy)/max(1.,np.sqrt(base_energy))),
                       pressure_L2=norm(p_norm),trace_L2=norm(tr_norm),Q2_delta_L2=float(np.sqrt(phys[1,j])),
                       rotation_delta_L2=float(np.sqrt(phys[2,j])),Q2_rotation_cross=float(cross[j]),
                       cancellation_ratio=float(np.sqrt(phys[0,j]/max(phys[1,j]+phys[2,j],np.finfo(float).tiny))),
                       force=float(np.linalg.norm(react[:-3].reshape(-1,3).sum(axis=0)-f[:,k])/scale),
                       moment=float(np.linalg.norm(react[-3:]-m[:,k])/scale),
                       work=float(abs(test@react-work[k])/scale),
                       net_force=float(np.linalg.norm(net+f[:,k])/max(1.,np.linalg.norm(f[:,k]))),
                       DG=float(np.linalg.norm(d["D"]@x[:nv])/max(1.,np.linalg.norm(x[:nv])))))
    return results


def run(out,r11,r12,s5):
    matrices=inputs(r11,r12)
    report={}
    for base, n, folder in ((2,62,"oracle"),(4,496,"oracle_full")):
        layout,_,_,A,b,hashes=matrices[n]
        nv=layout["nv"]
        cases=PIN["G49_E"]["ranks"]
        states=[np.loadtxt(sealed(r12,f"mpi/state_{base}_{r}",R12))[:,2] for r in cases]
        ref=np.load(sealed(s5,f"{folder}/{base}_state.npy",S5))
        dg=json.loads(sealed(s5,f"{folder}/{base}.json",S5).read_text())["DG_residual"]
        if base==2:
            same,traces=refine(A.astype(np.longdouble),b,splu(A.tocsc(),permc_spec="MMD_AT_PLUS_A"))
            same=same.astype(float)
        else:
            same=np.load(sealed(r12,"G49_G49_refined.npy",R12)).astype(float)
            traces=None
        cells=amr(base)
        with Executor(integrate,PIN["limits"]["quadrature_workers"],3*n,seconds=PIN["limits"]["seconds_per_mesh_order"]) as e:
            d=reduced(cells,24,e)
        audits=fields(cells,d,states,ref)
        M=d["M"].tocsc()
        X=splu(M[:-3,:-3]).solve(M[:-3,-3:].toarray())
        # Three nodal-projected rotations; retained coefficient/physical sensitivity.
        basis=np.vstack((-X,np.eye(3)))
        projected=[]
        for x in states:
            delta=x[:nv]-ref[:nv]
            projected.append((np.linalg.lstsq(basis,delta,rcond=None)[0]).tolist())
        near_coeff_norms=np.linalg.norm(basis,axis=0)
        kernel=float(np.linalg.norm(A[:nv,nv-3:nv].data)/np.linalg.norm(A.data))
        for k,(r,x,metrics) in enumerate(zip(cases,states,audits,strict=True)):
            residual=np.asarray(A.astype(np.longdouble)@x.astype(np.longdouble)-b,np.longdouble)
            metrics.update(rank=r,operator_sha256=hashes[k],frozen_residual=float(np.linalg.norm(residual)/np.linalg.norm(b)),
              original_S5_coefficients=components(x,ref,nv),same_operator=components(x,same,nv),
              gauge=float(np.linalg.norm(residual[-4:])/max(np.linalg.norm(b),1.)),
              near_rotation_mode_coefficient_projection=projected[k],
              gauge_multiplier_delta=float(np.linalg.norm(x[-4:]-ref[-4:])/max(1.,np.linalg.norm(ref[-4:]))),
              kernel=kernel,DG_delta=abs(metrics["DG"]-dg))
            metrics["mechanics_pass"]=max(metrics[q] for q in ("force","moment","work","net_force","gauge","kernel","DG_delta"))<=TOL
            metrics["historical_S5_pass"]=metrics["original_S5_coefficients"]["original_velocity"]<=TOL
        report[n]=dict(ranks=audits,independent_order=24,matrix_hashes_identical=len(set(hashes))==1,
                        independent_small_refinement=traces,rank_executions_reused=True,
                        projected_rotation_coefficient_norms=near_coeff_norms.tolist())
    with out.open("x") as f:
        json.dump(report,f,indent=2,allow_nan=False)
        f.write("\n")


if __name__=="__main__":
    run(*(Path(x) for x in sys.argv[1:]))
