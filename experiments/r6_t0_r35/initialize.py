"""Source-bound, conditional plate-5 quasi-static initialization. No evolution."""
from pathlib import Path
import math
import sys
import json
from collections import Counter
import numpy as np
from scipy.optimize import linear_sum_assignment

CODE = Path(__file__).resolve().parent
sys.path.insert(0,str(CODE.parent/"r6_t0_r34"))
from r34_physical import (REPO, SOURCE, partition, pre_for_nodes, witnesses, temperature, read, sha, write,
                           G,RADIUS, column_hydrostatics)
from arcana_worldsim.r6.shellset_mesh.adapter import load_canonical_mesh
from experiments.plate58_deforming_explore_v1.prepare import EULER
from experiments.plate58_deforming_explore_v1.exterior_variational import tangent_log_map, triangle_B, integrated_viscosity_tensor
from experiments.plate58_deforming_explore_v1.spherical_exterior import frames_and_cartesian

DELIVERY = REPO.parent/"ARCANA_R6_T0_R34_DELIVERY_NEW01"
PARENT = DELIVERY/"fair-fresh-restore/R6_T0_P1R34_20261218_NEW01"
YEAR = 31557600.
RATE = 1e-15
R = 8.314462618
CASES = [("isostatic_comoving",False,1.),("isostatic_stationary",False,0.),
         ("FEG_comoving",True,1.),("FEG_stationary",True,0.)]


def baseline():
    from native_cases import exact_inventory
    pin = read(CODE.parent/"r6_t0_r34/receipt.json")
    assert pin["remote_publication"]=="PASS" and pin["scientific_commit"]=="2d71de118fd4648feaf8afa5288a6acb42a0cc2a"
    assert pin["evidence_commit"]=="c1a0192148298a5ba2bd7ad2cb86a311a8fcd9dd"
    for scope,root in (("fair",PARENT),("github",DELIVERY/"github-remote-restore"/PARENT.name)):
        expected=pin["archives"][scope]
        actual=exact_inventory(root)
        assert actual["files"]==expected["files"] and actual["manifest_sha256"]==expected["manifest_sha256"]
        assert sha(DELIVERY/f"r34-{scope}.tar.zst")==expected["archive_sha256"]
    return pin["archives"]


def quartz(P,T,rate,fugacity,branch):
    loga,Q,n = (-9.30,118000.,3.5) if branch=="low" else (-7.90,77000.,2.)
    return 1e6*math.exp((math.log(rate)-loga*math.log(10)-.49*math.log(fugacity/1e6)+(Q+P*2.59e-6)/(R*T))/n)


def column(p):
    rows=[]
    for layer,a,b,rho in ((1,0.,p["crust_thickness_m"],p["crust_density_kg_m3"]),
                          (2,p["crust_thickness_m"],p["lab_depth_m"],p["mantle_density_kg_m3"])):
        for depth in np.linspace(a,b,101)[1:]-((b-a)/200):
            P=G*(p["crust_density_kg_m3"]*min(depth,p["crust_thickness_m"])+rho*max(0.,depth-p["crust_thickness_m"]))
            T=temperature(p,layer,depth)
            pore=G*1000*depth if layer==1 else 0.
            effective=max(P-pore,0.)
            # 60 degree differential-stress relation for ideal cohesionless
            # optimally oriented Coulomb faults; explicit model assumption.
            mu=.6
            failure=2*effective*mu/(math.sqrt(1+mu*mu)-mu)
            if layer==1:
                f=max(pore*.5,1e6)
                lo,hi=(quartz(P,T,RATE,f,k) for k in ("low","high"))
                weight=np.clip((P-560e6)/140e6,0,1)
                creep=math.exp((1-weight)*math.log(lo)+weight*math.log(hi))
                regime="low" if P<560e6 else "high" if P>=700e6 else "uncalibrated_transition"
                alt=[lo,hi]
            else:
                creep=math.exp((math.log(RATE/1.1e-16)+(530000+P*14e-6)/(R*T))/3.5)
                regime="dry_olivine_benchmark_extrapolation"
                alt=[]
            sigma=min(creep,failure)
            # Finite secant limits are declared regularization, so the
            # resulting membrane is a diagnostic approximation.
            eta=float(np.clip(sigma/(3*RATE),1e19,1e25))
            rows.append(dict(layer=layer,depth_m=float(depth),dz_m=(b-a)/100,P_Pa=P,T_K=T,pore_Pa=pore,
                regime=regime,creep_differential_Pa=creep,friction_differential_Pa=failure,
                quartz_branch_stress_Pa=alt,eta_Pa_s=eta,regularized=bool(eta!=sigma/(3*RATE))))
    return rows


def prepare():
    _,deck,_,_,_=witnesses()
    domains=partition()
    tris,counts=domains[4]
    assert counts=={5:32}
    ids=sorted({n for t in tris.values() for n in t})
    pre=pre_for_nodes(set(ids))
    mesh=load_canonical_mesh(SOURCE)
    ll=mesh.vertices_lat_lon[np.array(ids)-1]
    xyz,radial,east,north=frames_and_cartesian(ll,RADIUS)
    euler=SOURCE/EULER
    omega=np.array(next(p["euler_vector_rad_per_year"] for p in read(euler)["plates"] if p["plate_id"]==5))
    v=np.cross(omega,xyz)/YEAR
    materials={n:column(pre[n]) for n in ids}
    eta={n:sum(x["eta_Pa_s"]*x["dz_m"] for x in materials[n]) for n in ids}
    h_feg=np.array([deck.nodes[n-1].elevation_m for n in ids])
    # Isostatic compensation with identical density below LAB, at common
    # reference -200 km. Solve the column mass equation analytically.
    target=np.mean([column_hydrostatics(pre[n],h,gravity_m_s2=G,reference_elevation_m=-200000.)["hydrostatic_normal_pressure_Pa"] for n,h in zip(ids,h_feg)])
    h_iso=[]
    for n in ids:
        p=pre[n]
        h0=column_hydrostatics(p,0.,gravity_m_s2=G,reference_elevation_m=-200000.)["hydrostatic_normal_pressure_Pa"]
        h=(target-h0)/(G*p["rho_asthenosphere_kg_m3"])
        assert h>=0, "wet isostatic branch needs water load"
        h_iso.append(h)
    packet={"scope":"CONDITIONAL_DIAGNOSTIC_INITIALIZATION_ONLY","nodes":ids,"triangles":tris,"central_triangles":sorted(domains[2][0]),
            "canonical_lat_lon":ll.tolist(),"euler_rad_per_year":omega.tolist(),"euler_sha256":sha(euler),
            "source_R34_report_sha256":sha(PARENT/"physical.json"),"feg_elevation_m":h_feg.tolist(),"isostatic_elevation_m":h_iso,
            "columns":materials,"integrated_viscosity_Pa_s_m":eta,"compensation_pressure_Pa":target,
            "assumptions":{"quartz":"quartz-bearing load-bearing wet effective analogue; fugacity proxy 0.5 hydrostatic pore, floor 1 MPa, uncalibrated",
                           "olivine":"dry load-bearing analogue, benchmark extrapolation explicitly unqualified",
                           "normal":"column hydrostatic reaction at -200 km, FEG branch additionally requires prescribed varying basal pressure; isostatic branch matches common pressure",
                           "GPE":"external column moment gradient only","basal_eta_Pa_s":1e19,"basal_thickness_m":70000.,
                           "constitutive_reference_rate_s":RATE,"secant_bounds_Pa_s":[1e19,1e25]},
            "sources":["https://doi.org/10.1029/2020JB021302","https://doi.org/10.1029/2018JB015853","https://doi.org/10.1029/2011GC003698"],
            "cases":[list(x) for x in CASES],"physical_acceptance":False,
            "acceptance":{"linear_residual_relative":1e-10,"work_relative":1e-10,"normal_relative":1e-12},
            "runtime":{"numpy":np.__version__,"operator_sha256":sha(Path(__file__))},
            "budget":{"max_cases":4,"wall_s_per_case":600,"PSS_GiB":16},
            "CANON_R_G_SCOPE":"PASS","T0_R_D":"CLOSED_1_OF_8","physical_T1":None,"M01":0}
    return packet


def solve(packet):
    ids=packet["nodes"]
    index={n:i for i,n in enumerate(ids)}
    tris={int(t):[index[n] for n in ns] for t,ns in packet["triangles"].items()}
    ll=np.array(packet["canonical_lat_lon"])
    xy=tangent_log_map(ll,ll.mean(axis=0))
    xyz,radial,east,north=frames_and_cartesian(ll,RADIUS)
    rigid=np.cross(packet["euler_rad_per_year"],xyz)/YEAR
    # Map vector components into the tangent plane at the centre.
    _,_,ec,nc=frames_and_cartesian([ll.mean(axis=0)],RADIUS)
    basis=np.vstack((ec,nc))
    u0=(rigid@basis.T).ravel()
    pre=pre_for_nodes(set(ids))
    edges=Counter(tuple(sorted((a,b))) for i,j,k in tris.values() for a,b in ((i,j),(j,k),(k,i)))
    boundary=sorted({n for e,c in edges.items() if c==1 for n in e})
    fixed=np.array([2*n+k for n in boundary for k in (0,1)])
    free=np.setdiff1d(np.arange(2*len(ids)),fixed)
    K=np.zeros((len(u0),len(u0)))
    mass=np.zeros(len(ids))
    elements={}
    etas={int(k):v for k,v in packet["integrated_viscosity_Pa_s_m"].items()}
    for t,ix in tris.items():
        b,area=triangle_B(xy[ix])
        dofs=np.array([2*n+k for n in ix for k in (0,1)])
        eta=np.mean([etas[ids[i]] for i in ix])
        D=integrated_viscosity_tensor(eta,2*eta)
        ke=area*b.T@D@b
        K[np.ix_(dofs,dofs)]+=ke
        mass[ix]+=area/3
        elements[t]=(dofs,b,area,ke)
    drag=np.repeat(mass*1e19/70000,2)
    A=K+np.diag(drag)
    results={}
    for name,use_feg,flow in CASES:
        h=packet["feg_elevation_m" if use_feg else "isostatic_elevation_m"]
        columns=[column_hydrostatics(pre[n],z,gravity_m_s2=G,reference_elevation_m=-200000.) for n,z in zip(ids,h)]
        p=np.array([x["hydrostatic_normal_pressure_Pa"] for x in columns])
        U=np.array([x["gpe_J_m2"] for x in columns])
        f=np.zeros_like(u0)
        forces={}
        for t,ix in tris.items():
            dofs,b,area,ke=elements[t]
            grad=np.array([b[0,::2]@U[ix],b[1,1::2]@U[ix]])
            local=np.tile(-area*grad/3,3)
            f[dofs]+=local
            forces[t]=local
        rhs=f+drag*(flow-1)*u0
        # Co-rotating increments, with exact zero increment on outer cut.
        q=np.zeros_like(u0)
        q[free]=np.linalg.solve(A[np.ix_(free,free)],rhs[free])
        reaction=A@q-rhs
        scale=max(np.linalg.norm(rhs),np.linalg.norm(A@q),1.)
        residual=np.linalg.norm(reaction[free])/scale
        basal=drag*((flow-1)*u0-q)
        work=float(q@(f+basal+reaction)-q@K@q)
        wscale=max(abs(q@f)+abs(q@basal)+abs(q@K@q)+abs(q@reaction),1.)
        assert residual<=1e-10 and abs(work)/wscale<=1e-10
        if not use_feg: assert np.ptp(p)/np.mean(p)<1e-12
        center_force=np.zeros_like(q)
        strain=[]
        for t in packet["central_triangles"]:
            ix=tris[t]
            dofs,b,area,ke=elements[t]
            center_force[dofs]+=ke@q[dofs]-forces[t]-basal[dofs]*(area/3)/np.repeat(mass[ix],2)
            strain.append((b@q[dofs]).tolist())
        central_ids=sorted({i for t in packet["central_triangles"] for i in tris[t]})
        results[name]={"normal_pressure_range_Pa":[float(p.min()),float(p.max())],"normal_pressure_span_Pa":float(np.ptp(p)),
                       "outer_reaction_N":reaction.reshape(-1,2).tolist(),"free_residual_relative":float(residual),
                       "work_relative":abs(work)/wscale,"internal_dissipation_W":float(q@K@q),
                       "basal_relative_dissipation_W":float(np.sum(drag*(q+(1-flow)*u0)**2)),
                       "central_nodes":[ids[i] for i in central_ids],"central_velocity_increments_m_s":q.reshape(-1,2)[central_ids].tolist(),
                       "central_cut_reaction_N":center_force.reshape(-1,2)[central_ids].tolist(),"central_engineering_strain_s_inverse":strain,
                       "all_velocity_increment_m_s":q.reshape(-1,2).tolist(),
                       "physical_admission":False,"physical_dt_s":None}
    return results


if __name__=="__main__":
    path=Path(sys.argv[2])
    if sys.argv[1]=="prepare":
        packet=prepare()
        packet["baseline"]=baseline()
        write(path,packet)
    else:
        packet=read(path)
        assert packet["runtime"]["operator_sha256"]==sha(Path(__file__))
        write(Path(sys.argv[3]),solve(packet))
