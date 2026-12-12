"""Prepare, execute and independently adjudicate the frozen high-order geometry coupon."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from math import pi

import numpy as np
from scipy.optimize import linear_sum_assignment

from identity import CODE, FAIR, REPO, read, require, sha, write

sys.path.insert(0,str(CODE.parent/"r6_t0_r29"))
from aspect_native import container, ROOT, OLD

PARENT29=REPO.parent/"ARCANA_R6_T0_R29_DELIVERY_NEW01/fair-fresh-restore/R6_T0_P1R29_20261212_NEW01"
OUT29=PARENT29/"aspect_native_AMR_bound_1/output"
ASPECT=OLD/"aspect/source"
DEAL=ROOT/"usr/include/deal.II"
ENV=os.environ|{"PROOT_NO_SECCOMP":"1"}


def source_preflight():
    names={
        "MappingQCache":DEAL/"fe/mapping_q_cache.h",
        "MappingFEField":DEAL/"fe/mapping_fe_field.h",
        "GeometryInfo":DEAL/"base/geometry_info.h",
        "AffineConstraints":DEAL/"lac/affine_constraints.h",
        "aspect_mapping_lifecycle":ASPECT/"simulator/core.cc",
        "aspect_manifold":ASPECT/"geometry_model/spherical_shell.cc",
        "aspect_displacement":ASPECT/"mesh_deformation/interface.cc"
    }
    cache=names["MappingQCache"].read_text()
    assert "compute_points_on_cell" in cache and "vector_describes_relative_displacement" in cache
    assert "child_to_cell_coordinates" in names["GeometryInfo"].read_text()
    assert "MappingQGeneric<dim>(4), triangulation" in names["aspect_mapping_lifecycle"].read_text()
    config=(DEAL/"base/config.h").read_text()
    assert all(f"#define DEAL_II_VERSION_{key} {value}" in config for key,value in
               (("MAJOR",9),("MINOR",6),("SUBMINOR",0)))
    optional=names["aspect_displacement"]
    if not optional.exists():
        names["aspect_displacement"]=next((ASPECT/"mesh_deformation").glob("*.cc"))
    a=read(FAIR/"adaptive.json")
    b=read(PARENT29/"aspect_1.json")
    assert a["source_mapping"]["core_sha256"]==sha(names["aspect_mapping_lifecycle"])
    parents=b["transfer"]["effective_refined_parents"]
    assert parents==b["transfer"]["mark_flags_before_balance"] and len(parents)==13
    return {"deal_II":"9.6.0","ASPECT_source":read(OLD/"build_identity.json")["source_commit"],
        "source_sha256":{k:sha(path) for k,path in names.items()},
        "selected":"Q4 parent-to-child polynomial restriction through MappingQCache support callback.",
        "existing_APIs":{"MappingQCache":"Point callback uses FE_Q hierarchical ordering. Mapping remains degree four.",
          "GeometryInfo":"Native child-to-cell reference embedding.",
          "MappingFEField":"Existing finite-element geometry option. Requires compatible geometry fields and their constraints.",
          "mesh_deformation":"ASPECT permits geometry replacement via update hooks; native deformation changes the declared target."},
        "R29_effective_parents":parents,"R30_adaptive_report_sha256":sha(FAIR/"adaptive.json"),
        "R29_raw_cells_sha256":sha(OUT29/"G45_s0_r0_CELLS.dat"),
        "applicability":"Only the static manufactured spherical shell. Exterior displacement and relative changes are separately gated."}


def command(case,script):
    return subprocess.check_output(container(case,[script]),env=ENV,text=True,stderr=None)


def build(case):
    require(case.parent,"WP1")
    expected=read(case.parent/"geometry_preflight.json")
    assert expected==source_preflight()
    shutil.copyfile(CODE/"geometry_coupon.cc",case/"coupon.cc")
    (case/"CMakeLists.txt").write_text("""cmake_minimum_required(VERSION 3.13)
find_package(deal.II 9.6.0 EXACT REQUIRED)
deal_ii_initialize_cached_variables()
project(arcana_r31_curve LANGUAGES CXX)
add_executable(coupon coupon.cc)
deal_ii_setup_target(coupon RELEASE)
""")
    text=command(case,"cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build --parallel 1")
    (case/"compile.txt").write_text(text)
    binary=case/"build/coupon"
    assert os.access(binary,os.X_OK)
    write(case/"identity.json",{"binary_sha256":sha(binary),"source_sha256":sha(case/"coupon.cc"),"preflight":expected})


def audit(case):
    cells={}
    for line in (case/"cells.txt").open():
        v,key,vol,jac,*xyz=line.split()
        cells[int(v),key]=(float(vol),float(jac),np.array(xyz,dtype=float))
    prior={}
    for line in (OUT29/"G45_s0_r0_CELLS.dat").open():
        key,_,_,*nums=line.split()
        prior[key]=np.array(nums[:24],dtype=float)
    ids=set(prior)
    assert ids=={key for v,key in cells if v==0}=={key for v,key in cells if v==1}
    vertex_error=max(float(np.max(abs(cells[0,key][2]-prior[key]))) for key in ids)
    assert vertex_error<=1e-12
    raw={}
    for line in (case/"interfaces.txt").open():
        variant,key,side,*obs=line.split()
        raw[int(variant),key,int(side)]=np.array(obs,dtype=float).reshape(49,7)
    keys={line.split()[0] for line in (OUT29/"R29_interfaces_r0.dat").open()}
    assert len(keys)==180 and set(k for _,k,_ in raw)==keys and len(raw)==720
    result=[]
    interfaces=[]
    for variant in (0,1):
        maximum=np.zeros(3)
        for key in sorted(keys):
            a,b=(raw[variant,key,i] for i in (0,1))
            ds=np.linalg.norm(a[:,None,:3]-b[None,:,:3],axis=2)
            i,j=linear_sum_assignment(ds)
            normal=np.linalg.norm(a[i,3:6]+b[j,3:6],axis=1)
            measure=abs(a[i,6]-b[j,6])/a[i,6]
            row=[float(ds[i,j].max()),float(normal.max()),float(measure.max())]
            maximum=np.maximum(maximum,row)
            interfaces.append({"variant":variant,"subface":key,"point_m":row[0],"normal":row[1],"measure_relative":row[2]})
        result.append({"point_m":float(maximum[0]),"normal":float(maximum[1]),"measure_relative":float(maximum[2])})
    bound={}
    for line in (case/"boundary.txt").open():
        v,cell,face,owner,*raw_values=line.split()
        bound[int(v),cell,int(face),int(owner)]=np.array(raw_values,dtype=float).reshape(49,7)
    ext=[set(k[1:] for k in bound if k[0]==v) for v in (0,1)]
    assert ext[0]==ext[1] and {owner for _,_,owner in ext[0]}=={0,1}
    radii=(.5,1.)
    def summarize(v):
        min_det=min(cells[v,key][1] for key in ids)
        vols=sum(cells[v,key][0] for key in sorted(ids))
        area=[0.,0.]
        error=[0.,0.]
        for _,cell,face,owner in sorted(k for k in bound if k[0]==v):
            data=bound[v,cell,face,owner]
            area[owner]+=float(data[:,6].sum())
            error[owner]=max(error[owner],float(abs(np.linalg.norm(data[:,:3],axis=1)-radii[owner]).max()))
        return {"volume":vols,"areas_by_boundary_id":area,"radial_max_m_by_boundary_id":error,"min_Jacobian_sample":min_det}
    ref,candidate=map(summarize,(0,1))
    volume=4*pi*(1.-.5**3)/3
    area=[4*pi*r*r for r in radii]
    exterior_increase=max(b-a for a,b in zip(ref["radial_max_m_by_boundary_id"],candidate["radial_max_m_by_boundary_id"],strict=True))
    relative=np.abs(np.array([candidate["volume"],*candidate["areas_by_boundary_id"]])-
                    [ref["volume"],*ref["areas_by_boundary_id"]])/[volume,*area]
    ext_motion=max(float(np.linalg.norm(bound[0,*key][:,:3]-bound[1,*key][:,:3],axis=1).max()) for key in ext[0])
    plan=read(CODE/"contract.json")["gates"]
    preserved=float((case/"native_summary.txt").read_text().strip())
    passed={"same_native_topology":True,"positive_Jacobian_at_Gauss7":candidate["min_Jacobian_sample"]>0,
        "Q4_parent_support_unchanged":preserved<=plan["geometry_face_absolute_m"],
        "physical_quadrature_on_same_face":result[1]["point_m"]<=plan["geometry_face_absolute_m"],
        "opposing_normal":result[1]["normal"]<=plan["geometry_normal_absolute"],
        "same_face_measure":result[1]["measure_relative"]<=plan["geometry_measure_relative"],
        "exterior_radius":exterior_increase<=plan["boundary_radial_max_increase_m"],
        "exterior_measure_and_volume":bool(max(relative)<=plan["shell_relative_volume_and_area_change"])}
    return {"verdict":"PASS_GEOMETRY_ONLY" if all(passed.values()) else "FAIL_GEOMETRY_ADMISSION",
        "cells":len(ids),"refined_parents":13,"coarse_fine_pairs":len(keys),"boundary_faces":len(ext[0]),
        "native_vertex_parity_error_m":vertex_error,"native_inactive_parent_support_error_m":preserved,
        "original_interface":result[0],"candidate_interface":result[1],"interface_rows":interfaces,
        "shell":{"original":ref,"candidate":candidate,"exact_volume":volume,"exact_area_by_boundary_id":area,
                 "exterior_point_change_max_m":ext_motion,"exterior_radial_error_increase_max_m":exterior_increase,
                 "volume_and_area_relative_change":relative.tolist()},
        "gate_results":passed,"gates":plan,"scope":"Gauss-7 mapped geometry on the specified shell. No Stokes solve in this coupon."}


def run(case):
    require(case.parent,"WP1")
    b=case.parent/"build_geometry_coupon"
    pin=read(b/"identity.json")
    assert sha(b/"build/coupon")==pin["binary_sha256"]
    dest=case/"coupon"
    shutil.copy2(b/"build/coupon",dest)
    assert os.access(dest,os.X_OK)
    (case/"parents.txt").write_text("\n".join(pin["preflight"]["R29_effective_parents"])+"\n")
    loader=command(case,"test -x ./coupon && command -v mpirun && ldd ./coupon")
    assert "not found" not in loader
    (case/"loader.txt").write_text(loader)
    native=command(case,"mpirun --bind-to none -np 1 /mnt/coupon")
    (case/"native_summary.txt").write_text(native)
    write(case/"report.json",audit(case))


if __name__=="__main__":
    action=sys.argv[1]
    if action=="source":
        write(Path(sys.argv[2]),source_preflight())
    elif action=="audit":
        write(Path(sys.argv[3]),audit(Path(sys.argv[2])))
    else:
        (build if action=="build" else run)(Path.cwd())
