"""Discriminate AMR pressure and interface defects from R29 raw evidence."""
from collections import defaultdict, deque
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy import sparse
from scipy.optimize import linear_sum_assignment
from scipy.sparse.linalg import norm as sparse_norm

from identity import CODE, FAIR, REPO, read, sha, write

sys.path.insert(0,str(CODE.parent/"r6_t0_r23"))
from aspect_cycles import constraint

REF1=np.array(list(product((0.,1.),repeat=3)))[:,::-1]
REF2=np.array(list(product((0.,.5,1.),repeat=3)))
LINE=(np.polynomial.legendre.leggauss(5)[0]+1)/2
FACE=np.array(list(product(LINE,repeat=2)))


def norm(x):
    return float(np.linalg.norm(x))


def q1(x):
    return np.prod(np.where(REF1[None,:,:],x[:,None,:],1-x[:,None,:]),axis=2)


def q2(x):
    shape=np.stack((2*(x-.5)*(x-1),4*x*(1-x),2*x*(x-.5)),axis=2)
    order=(2*REF2).astype(int)
    return np.prod(shape[:,np.arange(3)[None,:],order],axis=2)


def pair_points(a,b):
    dist=np.linalg.norm(a[:,None,:]-b[None,:,:],axis=2)
    i,j=linear_sum_assignment(dist)
    return j,dist[i,j]


def local_transfer_faces(out, vertices, incidence, state, project):
    pairs=defaultdict(lambda:{0:[],1:[]})
    for line in (out/"R29_interfaces_r0.dat").open():
        key,side,*record=line.split()
        pairs[key][int(side)].append(list(map(float,record)))
    assert len(pairs)==180
    q1_points=q1(REF2)
    basis_cache={}
    def basis(cell):
        if cell in basis_cache:
            return basis_cache[cell]
        expected=q1_points@vertices[cell]
        velocity=[]
        for c in range(3):
            maps=np.array([i for i in incidence[cell] if state[i,1]==c])
            assert len(maps)==27
            order,_=pair_points(expected,state[maps,2:5])
            velocity.append(maps[order])
        coordinates=state[velocity[0],2:5]
        for ids in velocity[1:]:
            assert np.array_equal(state[ids,2:5],coordinates)
        basis_cache[cell]=(velocity,coordinates)
        return basis_cache[cell]

    def support(cell, face, records, is_coarse):
        dofs,coords=basis(cell)
        direction=face//2
        free=[i for i in range(3) if i!=direction]
        shifts=list(product((0,.5),repeat=2)) if is_coarse else [(0,0)]
        best=None
        for shift in shifts:
            points=np.empty((25,3))
            points[:,direction]=face%2
            points[:,free]=FACE/(2 if is_coarse else 1)+shift
            vals=q2(points)
            idx,errors=pair_points(records[:,3:6],vals@coords)
            score=norm(errors)
            if best is None or score<best[0]:
                best=(score,vals[idx])
        vals=best[1]
        reconstructed=np.stack([vals@state[ids,5] for ids in dofs],axis=1)
        return dofs,vals,float(np.max(abs(reconstructed-records[:,9:12])))

    channels={n:np.zeros(len(state)) for n in ("traction","pressure_geometry","shear_and_pressure_variation","constant_pressure")}
    pmax=nmax=jmax=trace_error=0.
    pos_square=area=coarse_area=fine_area=work_geo=work_shear=0.
    mismatch=[]
    for key,sides in sorted(pairs.items()):
        c_name,c_face,_,f_name,f_face=key.split("/")
        c,f=np.array(sides[0]),np.array(sides[1])
        j,distance=pair_points(c[:,3:6],f[:,3:6])
        f=f[j]
        pmax=max(pmax,distance.max())
        normal=np.linalg.norm(c[:,6:9]+f[:,6:9],axis=1)
        nmax=max(nmax,normal.max())
        jmax=max(jmax,max(abs(c[:,1]-f[:,1])/c[:,1]))
        pos_square+=float(c[:,1]@distance**2)
        area+=c[:,1].sum()
        coarse_area+=c[:,1].sum()
        fine_area+=f[:,1].sum()
        mean_p=.5*(c[:,2]+f[:,2])
        for name,face,values,is_coarse in ((c_name,c_face,c,True),(f_name,f_face,f,False)):
            dofs,test,err=support(name,int(face),values,is_coarse)
            trace_error=max(trace_error,err)
            n=values[:,6:9]
            traction=values[:,12:15]
            force_terms=(traction,-mean_p[:,None]*n,traction+mean_p[:,None]*n,-n)
            for vec,term in zip(channels.values(),force_terms,strict=True):
                for a,ids in enumerate(dofs):
                    np.add.at(vec,ids,test.T@(values[:,1]*term[:,a]))
            work_geo-=float(values[:,1]@(mean_p*np.sum(n*values[:,9:12],axis=1)))
            work_shear+=float(values[:,1]@np.sum(force_terms[2]*values[:,9:12],axis=1))
        mismatch.append({"key":key,"position_max_m":float(distance.max()),"normal_max":float(normal.max()),
                         "coarse_area":float(c[:,1].sum()),"fine_area":float(f[:,1].sum())})
    if trace_error>1e-9:
        raise ValueError(f"Independently reconstructed Q2 trace disagrees with observer: {trace_error}")
    return channels,{"pairs":len(pairs),"position_max_m":float(pmax),"position_area_RMS_m":float(np.sqrt(pos_square/area)),
        "normal_max":float(nmax),"JxW_max_relative":float(jmax),
        "area_coarse_fine":[float(coarse_area),float(fine_area)],
        "Q2_native_velocity_validation_abs_max":trace_error,
        "work_common_pressure_geometry":work_geo,"work_shear_plus_pressure_variation":work_shear,
        "weak_Q2_homogeneous_projected_l2":{k:norm(project(v)) for k,v in channels.items()},
        "support":mismatch}


def main():
    case=FAIR/"aspect_native_AMR_bound_1"
    out=case/"output"
    prior=read(FAIR/"aspect_1.json")
    def load(name,prefix="G46"):
        return np.loadtxt(out/f"{prefix}_s0_r0_{name}.dat",ndmin=2)
    state=load("STATE")
    state=state[state[:,0].argsort()]
    assert np.array_equal(state[:,0],np.arange(len(state)))
    ids=np.flatnonzero(state[:,1]<4)
    rows=np.loadtxt(out/"R29_C_r0.dat")
    t,free,lift=constraint(rows[rows[:,3]<4,:3],ids)
    def project(value):
        return t.T@value[ids]
    vertices={}
    for line in (out/"G45_s0_r0_CELLS.dat").open():
        key,_,_,*nums=line.split()
        vertices[key]=np.array(nums[:24],dtype=float).reshape(8,3)
    incidence=defaultdict(list)
    for cell,local,dof,component in (line.split() for line in (out/"G46_s0_r0_BASIS.dat").open()):
        incidence[cell].append(int(dof))
    value=q1(np.array(list(product((.07,.3,.8),repeat=3))))
    assert np.allclose(q1(REF1),np.eye(8),rtol=0,atol=0)
    full=np.zeros(len(state))
    corner_error=0.
    for cell,corners in vertices.items():
        p=[i for i in incidence[cell] if state[i,1]==3]
        assert len(p)==8
        _,errors=pair_points(corners,state[p,2:5])
        corner_error=max(corner_error,max(errors))
        full[p]=1.
    assert corner_error<1e-12
    mode=full[ids][free]
    pressure=state[ids,1]==3
    assert np.array_equal(np.flatnonzero(full),ids[pressure])
    errors={"Q1_partition_of_unity_max_abs":float(np.max(abs(value.sum(axis=1)-1))),
            "mapped_pressure_node_corner_max_m":float(corner_error),
            "homogeneous_affine_constant_l2":norm(t@mode-full[ids]),
            "pressure_lift_l2":norm(lift[pressure])}
    assert max(errors.values())<1e-12
    groups={key:np.zeros(len(state)) for key in ("unrefined","refined_children","interface","interior","exterior")}
    cells={}
    parents=defaultdict(lambda:np.zeros(len(state)))
    native_rhs=np.zeros(len(state))
    observed=np.zeros(len(state))
    face_dofs={l.split()[0] for l in (out/"G46_s0_r0_BOUNDARY.dat").open()}
    fine_faces={a["cell_face_subface_neighbor"].split("/")[3] for a in prior["interface"]["pair_integrals"]}
    coarse_faces={a["cell_face_subface_neighbor"].split("/")[0] for a in prior["interface"]["pair_integrals"]}
    with (out/"r22_0_cells.dat").open() as stream:
        last=deque(stream,maxlen=len(vertices))
    parents_refined=set(prior["transfer"]["effective_refined_parents"])
    for line in last:
        label,cell,count,raw=line.split(maxsplit=3)
        n=int(count)
        a=np.fromstring(raw,sep=" ")
        local=a[:n].astype(int)
        rhs=a[n:2*n]
        k=a[2*n:].reshape(n,n)
        assert label=="cell" and n==89 and cell in vertices and cell not in cells
        local_mode=full[local]
        action=k@local_mode
        lifted_rhs=rhs-k@lift[local]
        np.add.at(observed,local,action)
        np.add.at(native_rhs,local,rhs)
        root,level=cell.split("_")
        depth,path=level.split(":")
        candidate=f"{root}_{int(depth)-1}:{path[:-1]}"
        parent=candidate if candidate in parents_refined else None
        if parent:
            np.add.at(parents[parent],local,action)
        labels=("refined_children" if parent else "unrefined",
                "interface" if cell in coarse_faces|fine_faces else "interior")
        if cell in face_dofs:
            labels+=("exterior",)
        for group in labels:
            np.add.at(groups[group],local,action)
        lifted=local_mode@lifted_rhs
        cells[cell]={"refined_parent":parent,"groups":labels,
                     "rhs_signed_local_compatibility":float(lifted),
                     "action_raw_component_l2":[norm(action[state[local,1]==c]) for c in range(4)]}
    assert len(cells)==187 and len(parents)==13
    scale=load("SUMMARY")[0,4]
    modes={}
    q5_projected=None
    for q,prefix in ((5,"G46"),(7,"R27_Q7")):
        km,b,action=(load(s,prefix) for s in ("KM","B","ACTION"))
        k=sparse.coo_matrix((np.r_[km[:,2],scale*b[:,2],scale*b[:,2]],
           (np.r_[km[:,0],b[:,0],b[:,1]].astype(int),np.r_[km[:,1],b[:,1],b[:,0]].astype(int))),
           shape=(len(state),len(state))).tocsr()[ids][:,ids]
        condensed=t.T@k@t
        body=np.zeros(len(state))
        body[action[:,0].astype(int)]=action[:,1]
        rhs=t.T@(body[ids]-k@lift)
        right=condensed@mode
        left=condensed.T@mode
        denom=sparse_norm(condensed)*norm(mode)
        modes[str(q)]={"right_relative":norm(right)/denom,"left_relative":norm(left)/denom,
                       "rhs_compatibility":float(abs(mode@rhs)/(norm(mode)*norm(rhs))),
                       "unlifted_rhs_signed_pressure_work":float(full@body),
                       "lift_added_rhs_pressure_work":-float(full[ids]@(k@lift)),
                       "free_component_l2":[norm(right[state[ids[free],1]==c]) for c in range(4)]}
        if q==5:
            q5_projected=right
            modes[str(q)]["local_matrix_projection_difference_l2"]=norm(project(observed)-right)
            modes[str(q)]["local_load_difference_l2"]=norm(project(native_rhs-body))
            modes[str(q)]["constrained_action_l2"]=norm((k@full[ids])[np.setdiff1d(np.arange(len(ids)),free)])
            modes[str(q)]["unconstrained_before_projection_l2"]=norm((k@full[ids])[free])
            modes[str(q)]["local_rhs_sum_difference"]=abs(sum(v["rhs_signed_local_compatibility"] for v in cells.values())-mode@rhs)
    traces,geom=local_transfer_faces(out,vertices,incidence,state,project)
    def flux(name):
        a=load(name)
        v=np.zeros(len(state))
        v[a[:,0].astype(int)]=a[:,1]*(scale/10)
        return project(v)
    q5,q7,ext,orient,intface=(flux(k) for k in ("PV5","PV7","PS7","PSALL7","PSINT7"))
    sub=scale*project(traces["constant_pressure"])
    mods={"volume_Q5_Q7_delta_l2":norm(q5-q7),"Q5_matrix_vs_volume_l2":norm(q5_projected-q5),
          "Q7_volume_total_face_delta_l2":norm(q7-orient),"exterior_l2":norm(ext),
          "native_interior_l2":norm(intface),"native_face_split_l2":norm(orient-ext-intface),
          "independent_Q5_coarse_fine_l2":norm(sub),"independent_subface_vs_native_full_interior_l2":norm(sub-intface)}
    pinned=REPO.parent/"ARCANA_R6_T0_R27_DELIVERY_NEW01/work/aspect_build/aspect"
    mapping=pinned/"source/simulator/core.cc"
    text=mapping.read_text()
    assert "make_unique<MappingQCache<dim>>(4)" in text
    assert "map->initialize(MappingQGeneric<dim>(4), triangulation);" in text
    return {"verdict":"R29_AMR_FAIL_GEOMETRIC_NONCONFORMITY_OBSERVED","constant_FE_mode":errors,"modes":modes,
            "projected_integration_attribution":mods,"cells":cells,
            "projected_cell_group_norms":{k:norm(project(v)) for k,v in groups.items()},
            "projected_refined_parent_norms":{k:norm(project(v)) for k,v in parents.items()},
            "geometry_and_weak_test":geom,
            "R29_preserved_metrics":{k:prior["interface"][k] for k in ("signed_integrated_force_residual","signed_integrated_work_residual")},
            "intervention":"BLOCKED_NO_SOURCE_BOUND_CONFORMING_MAPPING_CANDIDATE_ON_IDENTICAL_TARGET",
            "source_mapping":{"core_sha256":sha(mapping),
                "curved":"MappingQCache degree 4 initialized from MappingQGeneric after topology refinement.",
                "rejected_intervention":"Quadrature already agrees at fixed map. The MappingQ1 and rectangular branches change the curved target and have no supported child-face restriction.",
                "admission_test":"Demonstrate native common parametrization after AMR and preserve the same shell and 13 parents before any corrective solve."},
            "native_corrected_serial_attempts":0,"MPI_ranks_2_4_8":"BLOCKED_SERIAL_PREDECESSOR",
            "qualification_note":"Face stress consistency has global weak and discretization error contributions. Homogeneous Q2 projection localizes the interface effect; it is not an alternate PASS.",
            "history_and_physical_authority":False}


if __name__=="__main__":
    write(Path(sys.argv[1]),main())
