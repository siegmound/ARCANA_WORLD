"""One isolated ASPECT mapping intervention following an admitted geometry coupon."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import numpy as np
from scipy import sparse

from geometry import OUT29, PARENT29, OLD, ENV, container
from identity import CODE, FAIR, REPO, read, require, sha, write

sys.path.insert(0,str(CODE.parent/"r6_t0_r29"))
from amr_audit import audit as r29_audit, constraint, load

R29=REPO.parent/"ARCANA_R6_T0_R29_DELIVERY_NEW01/work"
NATIVE=R29/"aspect_native_AMR_bound_1"
OLD_MAP="""      triangulation.execute_coarsening_and_refinement ();
      if (MappingQCache<dim> *map = dynamic_cast<MappingQCache<dim>*>(&(*mapping)))
        map->initialize(MappingQGeneric<dim>(4), triangulation);"""
NEW_MAP="""      triangulation.execute_coarsening_and_refinement ();
      if (MappingQCache<dim> *map = dynamic_cast<MappingQCache<dim>*>(&(*mapping)))
        {
          const MappingQGeneric<dim> original(4);
          const FE_Q<dim> geometry_fe(4);
          const auto &nodes = geometry_fe.get_unit_support_points();
          map->initialize(triangulation,
            [&](const typename Triangulation<dim>::cell_iterator &cell)
            {
              std::vector<Point<dim>> points;
              points.reserve(nodes.size());
              if (cell->level() == 2 && !cell->is_artificial())
                {
                  const auto parent = cell->parent();
                  unsigned int child = 0;
                  while (child < parent->n_children() && parent->child(child)->id() != cell->id())
                    ++child;
                  AssertThrow(child < parent->n_children(), ExcInternalError());
                  for (const auto &node : nodes)
                    points.push_back(original.transform_unit_to_real_cell(parent,
                      GeometryInfo<dim>::child_to_cell_coordinates(node, child)));
                }
              else
                for (const auto &node : nodes)
                  points.push_back(original.transform_unit_to_real_cell(cell, node));
              return points;
            });
        }"""


def isolated(case,tree,command):
    args=container(case,command)
    binding=f"{OLD/'aspect'}:/home/dealii/aspect"
    args[args.index(binding)]=f"{tree}:/home/dealii/aspect"
    return args


def build(case):
    require(case.parent,"WP1")
    assert read(case.parent/"geometry.json")["verdict"]=="PASS_GEOMETRY_ONLY"
    proof=read(case.parent/"geometry_preflight.json")
    src=OLD/"aspect"
    file=Path("source/simulator/core.cc")
    assert sha(src/file)==proof["source_sha256"]["aspect_mapping_lifecycle"]
    tree=case/"aspect"
    subprocess.run(["cp","-a","--reflink=auto",src,tree],check=True)
    path=tree/file
    raw=path.read_text()
    assert raw.count(OLD_MAP)==1
    updated=raw.replace(OLD_MAP,NEW_MAP)
    if "#include <deal.II/fe/fe_q.h>" not in raw:
        updated=updated.replace("#include <deal.II/fe/mapping_q.h>",
                  "#include <deal.II/fe/mapping_q.h>\n#include <deal.II/fe/fe_q.h>")
    path.write_text(updated)
    subprocess.run(isolated(case,tree,["make -C /home/dealii/aspect/build -j1 aspect.exe.release"]),
                   env=ENV,check=True)
    pin=read(OLD/"build_identity.json")
    rel=Path(pin["binary"]["core"]["path_relative_to_build"]).relative_to("aspect")
    artifact=tree/rel
    assert os.access(artifact,os.X_OK) and sha(artifact)!=pin["binary"]["core"]["sha256"]
    write(case/"identity.json",{"core_relative":str(rel),"core_after_sha256":sha(artifact),
        "core_before_sha256":pin["binary"]["core"]["sha256"],
        "source_before_sha256":sha(src/file),"source_after_sha256":sha(path),
        "geometry_report_sha256":sha(case.parent/"geometry.json"),"isolated":True,"changes":"Static Q4 cache after first curve refinement only"})


def run(case,ranks):
    require(case.parent,"WP1")
    assert read(case.parent/"geometry.json")["verdict"]=="PASS_GEOMETRY_ONLY"
    if ranks!=1:
        assert read(case.parent/"adaptive.json")["verdict"]=="PASS_SERIAL_ADAPTIVE"
    build=case.parent/"build_adaptive"
    tree=build/"aspect"
    identity=read(build/"identity.json")
    pin=read(NATIVE/"CASE_SPEC.json")
    assert sha(tree/identity["core_relative"])==identity["core_after_sha256"]
    assert sha(NATIVE/"input.prm")==pin["parameter_sha256"]
    observer=read(R29/"aspect_build_amr/identity.json")["observer_sha256"]
    prior_plugins=pin["pinned_binaries"]
    original=(NATIVE/"input.prm").read_text()
    active=re.search(r"Additional shared libraries\s*=([^\n]+)",original)[1]
    files=[Path(n.strip()).name for n in active.split(",")]
    actual={}
    for name in files:
        release=name.replace(".so",".release.so")
        byte_source=NATIVE/release
        expected=observer if "r29_amr" in name else prior_plugins.get(release,prior_plugins["Q7_observer"])
        assert sha(byte_source)==expected,name
        shutil.copyfile(byte_source,case/release)
        actual[name]=expected
    if ranks!=1:
        original=original.replace(", ./libarcana_r23_native.so","")
    (case/"input.prm").write_text(original)
    write(case/"CASE_SPEC.json",pin|{"ranks":ranks,"name":f"R31_corrected_AMR_{ranks}",
       "parameter_sha256":sha(case/"input.prm"),"corrected_binary":identity["core_after_sha256"],"plugins":actual})
    exe="/home/dealii/aspect/"+identity["core_relative"]
    args=isolated(case,tree,['ldd "$1" > loader.txt && ! grep -q "not found" loader.txt && '
        'exec mpirun --bind-to none --mca pml ob1 --mca btl self,vader '
        '--mca btl_vader_single_copy_mechanism none -np "$2" "$1" input.prm',"r31",exe,str(ranks)])
    os.execve(args[0],args,ENV|{"ARCANA_G46_MATRIX":"1"})


def audit(case):
    prior=read(FAIR/"adaptive.json")
    original=read(PARENT29/"aspect_1.json")
    report=r29_audit(case)
    q5,q7=(report["Q5_Q7"][q] for q in ("5","7"))
    limits={"external":1e-6,"pressure_and_matrix":1e-10,"traction":1e-4}
    owned=report["owned_cell_ids"]==original["owned_cell_ids"]
    assert report["native_pressure_affine_rows"]==147 and report["interface"]["pairs"]==180
    same_parents=report["transfer"]["effective_refined_parents"]==original["transfer"]["effective_refined_parents"]
    spec=read(case/"CASE_SPEC.json")
    stdout=(case/"STDOUT.txt").read_text()
    summary=re.findall(r"Errors u_L1, p_L1, u_L2, p_L2 topo_L2: ([^\n]+)",stdout)[-1]
    raw=list(map(float,summary.split(",")))
    out=case/"output"
    def a(name):
        return load(out/f"G46_s0_r0_{name}.dat")
    state=a("STATE")
    state=state[state[:,0].argsort()]
    ids=state[state[:,1]<4,0].astype(int)
    is_p=state[ids,1]==3
    x=state[ids[is_p],2:5]
    r=np.linalg.norm(x,axis=1)
    alpha=4*(.5**-3-1)/(.5**-7-1)
    beta=-3*(.5**4-1)/(.5**7-1)
    g=-2/r**2*(-alpha/4*r**-4+beta/3*r**3+1)
    expected=6*r**3*g*x[:,2]/r+1000*(1-r)
    difference=state[ids[is_p],5]-expected
    raw_nodal_rms=float(np.linalg.norm(difference)/np.sqrt(len(r)))
    demean=float(difference.mean())
    compatible_rms=float(np.linalg.norm(difference-demean)/np.sqrt(len(r)))
    c=np.loadtxt(out/"R29_C_r0.dat")
    t,free,lift=constraint(c[c[:,3]<4,:3],ids)
    b=a("B")
    scale=a("SUMMARY")[0,4]
    coupling=sparse.coo_matrix((b[:,2]*scale,(b[:,0].astype(int),b[:,1].astype(int))),
                               shape=(len(state),len(state))).tocsr()[ids][:,ids]
    p_mode=is_p.astype(float)
    lift_work=float(p_mode@(coupling@lift))
    bare_rhs=a("ACTION")
    unlifted_work=float(bare_rhs[state[bare_rhs[:,0].astype(int),1]==3,1].sum())
    assert np.linalg.norm(t@p_mode[free]-p_mode)<1e-12
    q_operator=all(q["residual"]["final"]["aggregate"]<=limits["external"] and
                   max(q["pressure_constant"],q["RHS_compatibility"],q["residual"]["final"]["constraint"])<=limits["pressure_and_matrix"]
                   for q in (q5,q7))
    sym=report["full_native_condensed_matrix_relative"]
    traction=report["interface"]
    face_ok=max(traction["signed_integrated_force_residual"],traction["signed_integrated_work_residual"])<=limits["traction"]
    if spec["ranks"]==1:
        qualification=owned and same_parents and q_operator and sym is not None and sym<=limits["pressure_and_matrix"] and face_ok
        status="PASS_SERIAL_ADAPTIVE" if qualification else "FAIL_CORRECTED_ADAPTIVE_GATE"
    else:
        status="PARTIAL_MPI_NO_INDEPENDENT_DISTRIBUTED_CONDENSED_MATRIX"
    return {"verdict":status,"R29_fail_preserved":True,
            "matrix_custody":"Assembled from both component blocks and native affine rows. Prior matrix intentionally differs on changed geometry.",
            "same_187_owned_cells":owned,"same_13_refined_parents":same_parents,
            "left_right_mode":"The assembled Stokes operator explicitly mirrors B in both off-diagonal blocks.",
            "operator_pass":q_operator,"historical_traction_pass":face_ok,"corrected_report":report,
            "native_analytical_diagnostic":dict(zip(("velocity_L1","absolute_pressure_L1","velocity_L2",
                 "absolute_pressure_L2","topography_L2"),raw,strict=True)),
            "gauge_compatible_nodal_pressure":{"absolute_RMS_Pa":raw_nodal_rms,
                "mean_error_removed_Pa":demean,"demeaned_RMS_Pa":compatible_rms,"support":"All Q1 pressure support nodes"},
            "compatibility_attribution":{"bare_pressure_RHS":unlifted_work,"affine_lift_pressure_work":lift_work,
                "nonlinear_convergence_warning":"failed to converge" in stdout},
            "dependent_AMR_MPI":"BLOCKED_SERIAL_PREDECESSOR" if status!="PASS_SERIAL_ADAPTIVE" else "ADMISSIBLE","R30_adaptive_report_sha256":sha(FAIR/"adaptive.json")}


if __name__=="__main__":
    action=sys.argv[1]
    if action=="build":
        build(Path.cwd())
    elif action=="run":
        run(Path.cwd(),int(sys.argv[2]))
    else:
        write(Path(sys.argv[3]),audit(Path(sys.argv[2])))
