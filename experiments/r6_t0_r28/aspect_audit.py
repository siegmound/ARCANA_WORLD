"""Reconcile mapped Stokes operators by native owner, polynomial rule and mesh."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import norm as sparse_norm

from baseline import HERE, PARENT, REPO, read

sys.path.insert(0,str(HERE.parent/"r6_t0_r23"))
from aspect_cycles import constraint, assemble, local_cycles
from aspect_live import audit as live_audit

LIMIT = 1e-6
PARITY = 1e-10
RANK_FIELD = 1e-4


def load(path, columns=None):
    if path.stat().st_size == 0:
        if columns is None:
            raise ValueError(f"No data in {path.name}")
        return np.empty((0, columns))
    return np.loadtxt(path, ndmin=2)


def case_audit(case, export, previous=None):
    import gc
    out = case/"output"
    spec = read(case/"CASE_SPEC.json")
    ranks = spec["ranks"]
    # Mesh count determines whether the observer uses mesh-cycle or timestep labels.
    step = max(int(match[1]) for path in out.glob("G46_s*_r0_STATE.dat")
               if (match := re.fullmatch(r"G46_s(\d+)_r0_STATE.dat",path.name)))

    def by_rank(prefix, suffix, columns=None):
        return [load(out/f"{prefix}_s{step}_r{r}_{suffix}.dat",columns) for r in range(ranks)]

    sn = by_rank("G46","STATE")
    state = np.vstack(sn)
    state = state[np.argsort(state[:,0])]
    summary = np.vstack(by_rank("G46","SUMMARY"))
    if not np.array_equal(state[:,0],np.arange(len(state))) or not np.all(summary[:,5]==len(state)):
        raise ValueError("Global DOF ownership/coverage mismatch")
    scale = summary[0,4]
    if not np.all(summary[:,4]==scale):
        raise ValueError("Inconsistent pressure scaling")
    stokes = state[state[:,1]<4]
    ids = stokes[:,0].astype(int)
    is_pressure = stokes[:,1]==3
    hanging = np.vstack(by_rank("G46","H",3))
    hanging_rows = hanging[hanging[:,1]==-1]
    pressure_hanging = set(hanging_rows[:,0].astype(int)) & set(ids[is_pressure])

    cells = []
    basis = {}
    per_ranks = []
    for rank in range(ranks):
        c = [l.split()[0] for l in (out/f"G45_s{step}_r{rank}_CELLS.dat").read_text().splitlines()]
        cells.extend(c)
        per_ranks.append(len(c))
        for line in (out/f"G46_s{step}_r{rank}_BASIS.dat").read_text().splitlines():
            cell, i, raw, comp = line.split()
            key = (cell,int(i),int(comp))
            if key in basis:
                raise ValueError("Duplicate owned local basis")
            basis[key] = int(raw)
    if len(set(cells)) != len(cells) or set(cells)!={key[0] for key in basis}:
        raise ValueError("Owned-cell coverage mismatch")
    if (spec["adaptive_cycles"]==0 and len(cells)!=768) or (spec["adaptive_cycles"]==1 and not 96<len(cells)<768):
        raise ValueError("Wrong manufactured mesh size")
    # Canonical global key = smallest owned-cell/local-shape incidence of that DOF.
    key = {}
    for address in sorted(basis):
        key.setdefault(basis[address],address)
    if set(key) != set(range(len(state))):
        raise ValueError("Incomplete rank-independent FE incidence")
    ordered = np.asarray(sorted(range(len(state)),key=key.__getitem__))
    canonical = np.empty(len(state),dtype=int)
    canonical[ordered] = np.arange(len(state))
    topology = hashlib.sha256(json.dumps(sorted((k, int(canonical[i])) for k,i in basis.items())).encode()).hexdigest()
    cdata = np.vstack(by_rank("G46","C",3))
    transform, free, lift = constraint(cdata,ids)
    pressure = is_pressure[free]
    gauge = pressure.astype(float)
    constraint_keys = sorted((int(canonical[int(a)]), -1 if b < 0 else int(canonical[int(b)]), round(w,12))
                             for a,b,w in cdata)
    constraint_sha = hashlib.sha256(json.dumps(constraint_keys).encode()).hexdigest()

    def operator(prefix, quadrature):
        obs = np.vstack(by_rank(prefix,"SUMMARY"))
        if not (np.all(obs[:,3]==quadrature**3) and np.all(obs[:,5]==len(state)) and np.all(obs[:,4]==scale)):
            raise ValueError("Unexpected mapped quadrature or ownership")
        km = np.vstack(by_rank(prefix,"KM"))
        b = np.vstack(by_rank(prefix,"B"))
        matrix = sparse.coo_matrix((np.r_[km[:,2],scale*b[:,2],scale*b[:,2]],
           (np.r_[km[:,0],b[:,0],b[:,1]].astype(int),np.r_[km[:,1],b[:,1],b[:,0]].astype(int))),
           shape=(len(state),len(state))).tocsr()
        matrix.eliminate_zeros()
        action = np.vstack(by_rank(prefix,"ACTION"))
        if len(set(action[:,0]))!=len(action) or set(action[:,0])!=set(ids[~is_pressure]):
            raise ValueError("Volume RHS ownership or coverage")
        rhs = np.zeros(len(state))
        rhs[action[:,0].astype(int)] = action[:,1]
        return matrix, rhs

    k5,b5 = operator("G46",5)
    k7,b7 = operator("R27_Q7",7)
    denominator = float(np.linalg.norm(b5))
    if not denominator>0:
        raise ValueError("Empty independently assembled volumetric load")
    pre_state = None
    live = None
    if ranks==1 and not spec["adaptive_cycles"]:
        live = live_audit(case)["cycles"][-1]
        pre_state = np.loadtxt(out/"r23_cycle_1_state.dat",skiprows=1)
        native_k,native_rhs = assemble(local_cycles(out/"r22_0_cells.dat",set(cells),len(state))[-1],len(state))
        live = {"condensed_native_relative": live["live_condensed_matrix_relative"],
            "uncondensed_native_Q5_relative": float(sparse_norm(native_k-k5)/sparse_norm(k5)),
            "independent_rhs_vs_native_relative": float(np.linalg.norm(native_rhs-b5)/denominator),
            "native_rhs_norm":float(np.linalg.norm(native_rhs))}
        del native_k, native_rhs
    gc.collect()
    operators = {}
    for order, k, b in ((5,k5,b5),(7,k7,b7)):
        k = k[ids][:,ids]
        condensed = (transform.T@k@transform).tocsr()
        f = transform.T@(b[ids]-k@lift)
        cr = np.linalg.norm(condensed@gauge)/(sparse_norm(condensed)*np.linalg.norm(gauge))
        cl = np.linalg.norm(condensed.T@gauge)/(sparse_norm(condensed)*np.linalg.norm(gauge))
        compat = abs(gauge@f)/(np.linalg.norm(gauge)*np.linalg.norm(f))

        def residual(field):
            x = field.copy()
            x[is_pressure] /= scale
            res = transform.T@(k@x-b[ids])
            return {"aggregate":float(np.linalg.norm(res)/denominator),
                    "velocity":float(np.linalg.norm(res[~pressure])/denominator),
                    "pressure":float(np.linalg.norm(res[pressure])/denominator),
                    "constraints":float(np.linalg.norm(x-transform@x[free]-lift)/np.linalg.norm(x))}

        operators[str(order)] = {"right_pressure_constant":float(cr),
               "left_pressure_constant":float(cl),"RHS_compatibility":float(compat),
               "final":residual(stokes[:,5]),"pre":None if pre_state is None else residual(pre_state)}
    def face(tag):
        data = np.vstack(by_rank("G46",tag))
        if len(set(data[:,0]))!=len(data):
            raise ValueError("Duplicate face operator owner")
        v = np.zeros(len(state))
        v[data[:,0].astype(int)] = data[:,1]
        return transform.T@v[ids]
    face_all = face("PSALL7")
    face_int = face("PSINT7")
    volume_face = {str(q):float(np.linalg.norm(face(f"PV{q}")-face_all)) for q in (5,7)}
    interior = float(np.linalg.norm(face_int))

    module_file = REPO/"experiments/r6_thermo_provider_pilot_v1/g45_distributed_cbf_v1/audit.py"
    mod = importlib.util.spec_from_file_location("r28_g45",module_file)
    module = importlib.util.module_from_spec(mod)
    mod.loader.exec_module(module)
    trace, _ = module.evaluate(case,step)
    err = re.findall(r"Errors u_L1, p_L1, u_L2, p_L2 topo_L2: ([^\n]+)",(case/"STDOUT.txt").read_text())
    errors = [float(x) for x in err[-1].split(",")]
    parent_errors = read(PARENT/"work/aspect.json")["manufactured_error_uL1_pL1_uL2_pL2_topoL2"]
    field=state[ordered,5]
    components=state[ordered,1]
    rankcheck = None
    if previous:
        other = np.load(previous)
        if str(other["topology"])!=topology or str(other["constraints"])!=constraint_sha:
            raise ValueError("Rank-independent topology or constraints mismatch")
        vel = components<3
        pr = components==3
        v0,p0 = other["field"][vel],other["field"][pr]
        p = field[pr]
        rankcheck = {"velocity_relative":float(np.linalg.norm(field[vel]-v0)/np.linalg.norm(v0)),
            "pressure_demeaned_relative":float(np.linalg.norm(p-p.mean()-p0+p0.mean())/np.linalg.norm(p0-p0.mean())),
            "pressure_arithmetic_mean_shift_Pa":float(p.mean()-p0.mean())}
    np.savez(export,field=field,components=components,topology=topology,constraints=constraint_sha)
    algebra = all(max(o[k] for k in ("right_pressure_constant","left_pressure_constant","RHS_compatibility"))<=PARITY
        and all(r["aggregate"]<=LIMIT and r["constraints"]<=PARITY for r in (o["final"],o["pre"]) if r is not None)
        for o in operators.values())
    parity = live is None or all(v <= PARITY for k,v in live.items() if not k.endswith("norm"))
    amr = None
    if spec["adaptive_cycles"]:
        parent_case = PARENT/"work/aspect_native_launch/output"
        parent_cells = {line.split()[0] for line in (parent_case/"G45_s0_r0_CELLS.dat").read_text().splitlines()}
        refined_cells = set(cells)-parent_cells
        removed = sorted(parent_cells-set(cells))
        # CellId text carries the coarse tree key, level, and the path.
        def cell_id(value):
            tree, desc = value.split("_",1)
            level, path = desc.split(":",1)
            return tree,int(level),path
        removed_keys={cell_id(value) for value in removed}
        children_by_parent={value:[] for value in removed}
        earlier={cell_id(value):value for value in removed}
        for cell in sorted(refined_cells):
            tree,level,path=cell_id(cell)
            address=tree,level-1,path[:-1]
            if address in removed_keys:
                children_by_parent[earlier[address]].append(cell)
        native_pressure_rows=0
        with (out/"r23_cycle_1_matrix.dat").open() as stream:
            for line in stream:
                rb,cb,rr,cc,value=line.split()
                if rb==cb=="1" and rr==cc and float(value)!=0:
                    native_pressure_rows+=1
        amr={"retained_owners":len(parent_cells & set(cells)), "effective_refined_parents":children_by_parent,
             "tree_complete":all(len(child)==8 for child in children_by_parent.values())
                              and sum(map(len,children_by_parent.values()))==len(refined_cells),
             "initial_flags_before_balance":"UNKNOWN: native pipeline records actual active-cell topology",
             "transfer_error":"UNKNOWN: initial refinement reinitializes at t=0 and the parent observer has no separate immediate transfer snapshot",
             "coarse_fine_traction":"UNKNOWN: G45 exports exterior traction, and the total projected interior flux replay is retained separately.",
             "pressure_projection":"BLOCKED: native condensed matrix has eliminated pressure rows; the retained G46 observer covers velocity constraints only.",
             "observed_native_pressure_eliminated_rows":native_pressure_rows,
             "external_residual_gate":"UNADJUDICATED_FULL_PROJECTION; velocity-only projected replay report is diagnostic"}
    passed = (algebra and parity and max(volume_face.values())<=PARITY and interior<=PARITY and trace["screen_pass"]
              and not pressure_hanging and (rankcheck is None or max(rankcheck["velocity_relative"],
                       rankcheck["pressure_demeaned_relative"])<=RANK_FIELD))
    return {"verdict":"BLOCKED_AMR_CERTIFICATE_COVERAGE" if amr else "PASS" if passed else "FAIL","ranks":ranks,"step":step,"owned_cells":len(cells),
            "owned_cell_ids":sorted(cells), "owned_cell_counts":per_ranks,"global_dofs":len(state),
            "owned_dof_counts":[len(s) for s in sn],"topology_sha256":topology,"constraints_sha256":constraint_sha,
            "hanging_velocity_rows":len(hanging_rows),"pressure_hanging_rows_visible":len(pressure_hanging),
            "volume_RHS_norm":denominator,"external_gate":LIMIT,"Q5_Q7":operators,"live":live,
            "Q5_Q7_matrix_relative":float(sparse_norm(k5-k7)/sparse_norm(k7)),
            "volume_face_free_norm":volume_face,"interior_opposite_face_free_norm":interior,"trace":trace,
            "manufactured_norms":dict(zip(("u_L1","p_L1","u_L2","p_L2","topo_L2"),errors,strict=True)),
            "R27_to_R28_error_ratios":[observed/base for observed,base in zip(errors,parent_errors,strict=True)],
            "manufactured_norm_scope":"Native analytical Q4 mapped quadrature independent of the Q5 solve; pressure raw gauge; no asymptotic inference.",
            "pressure_raw_mean_Pa":float(field[components==3].mean()),"rank_comparison":rankcheck,"AMR_audit":amr,
            "units":{"u":"manufactured native velocity (m/s)","p":"Pa","volume_RHS":"native full Euclidean coefficient norm"}}


if __name__=="__main__":
    case,target,export=map(Path,sys.argv[1:4])
    result=case_audit(case,export,Path(sys.argv[4]) if len(sys.argv)>4 else None)
    with target.open("x") as stream:
        json.dump(result,stream,indent=2,allow_nan=False)
        stream.write("\n")
