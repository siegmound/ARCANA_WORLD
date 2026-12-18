"""Read-only reconstruction and virtual work audit at the actual SOURCE guard."""
import argparse
import json
from pathlib import Path
import time
import numpy as np
from arcana_g47_archive import sha, verify
from causal_archive import CausalArchive
from msrs import load_original, reconstruct
from replay_msrs import bits_state
from run_r41 import Centennial, MODES, read, restore, YEAR, ACCEPT
from physical_audit import energy_audit, interface_audit
from secular import vm
from centennial import basal_viscosity
from global_initialization import SOURCE, RADIUS
from experiments.plate58_deforming_explore_v1.spherical_exterior import frames_and_cartesian
from arcana_worldsim.r6.store import HistoryStore
from arcana_worldsim.r6.query import HistoryQueryService

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT.parent
CHECKPOINT = "r6checkpoint_e1a741fb020b79f9d85766ffaef19a1beb131487328b76a69caeb6fd2d9dfdd9"

def paths(stage, tag, archive):
    delivery = BASE / ("ARCANA_R6_T0_" + stage + ("_NEW01" if stage == "R40_CONTINUATION" else "_DELIVERY_NEW01"))
    return delivery / "fair-fresh-restore" / tag, delivery / archive

def receipt(stage):
    return read(ROOT / "experiments" / stage / "receipt.json")

def verify_parent(root, archive, pin):
    result = verify(root)
    assert result["manifest_sha256"] == pin["manifest_sha256"]
    assert result["files"] == pin["files"] and result["bytes"] == pin["bytes"]
    result["archive_sha256"] = sha(archive)
    assert result["archive_sha256"] == pin["archive_sha256"]
    return result

def range_of(x):
    return [float(np.min(x)), float(np.max(x))]

def main(out):
    start = time.monotonic()
    r42, tar42 = paths("R42", "R6_T0_P1R42_20261218_NEW01", "r42-fair.tar.zst")
    r43, tar43 = paths("R43S", "R6_T0_P1R43S_20261218_NEW01", "r43s-fair.tar.zst")
    r41, tar41 = paths("R41", "R6_T0_P1R41_20261218_NEW01", "r41-fair.tar.zst")
    r40, tar40 = paths("R40_CONTINUATION", "R6_T0_P1R40_CONTINUATION_20261218_NEW01", "r40-continuation-fair.tar.zst")
    pins = {}
    for key, root, tar in (("r6_t0_r40_continuation", r40, tar40), ("r6_t0_r41", r41, tar41), ("r6_t0_r42", r42, tar42), ("r6_t0_r43s", r43, tar43)):
        pins[key] = verify_parent(root, tar, receipt(key)["archives"]["fair"])
        print("CUSTODY_PASS", key, flush=True)
    source = r42 / "campaign"
    result = read(source / "result.json")
    pin = receipt("r6_t0_r43s")
    assert result["final_checkpoint"] == pin["final_checkpoint"] == CHECKPOINT
    assert result["clock_s"] == pin["clock_s"] and result["history_id"] == pin["history_id"] and result["branch_id"] == pin["branch_id"]
    assert sha(source / "result.json") == "10a714a0f60689eac8bfcc154090581160137a281fdb5f7034400f422c2b6751"
    assert sha(r42 / "return_kernel.so") == read(source / "contract.json")["native_binary_sha256"]
    model = Centennial(r40 / "phase_reference", r40 / "prestress_volume16")
    m = model.m
    mesh = m.columns.mesh
    assert mesh.normalized_sha256 == "6f7804ca22130a183c0abf317dce300bcdcf3328cfe6469ba0540386f98cd5ad"
    labels = mesh.triangle_plate_id
    edges = np.asarray(mesh.boundary_edge_nodes) - 1
    xyz, radial, east, north = frames_and_cartesian(m.ll)
    with np.load(m.parent / "contact/width_300000.npz") as data:
        weights = data["weights"]
    segments = {x["boundary_id"]: x for x in read(SOURCE / "R6_T0_SHARED_BOUNDARY_STATE_MANIFEST.json")["segments"]}
    census = read(SOURCE / "R6_T0_EVENT_ELIGIBILITY_CENSUS_V3.json")
    euler = np.asarray([p["euler_vector_rad_per_year"] for p in sorted(read(SOURCE / "R6_T0_CANONICAL_PLATE_KINEMATICS.json")["plates"], key=lambda p:p["plate_id"])])
    rates = np.asarray([segments[k]["relative_normal_velocity_m_per_year"] for k in mesh.boundary_ids])
    pairs = np.asarray([segments[k]["ordered_plate_pair"] for k in mesh.boundary_ids])
    progress = np.maximum(0, rates) * result["clock_s"]/YEAR
    # Match each edge to its two actual material-face owners.
    incidence = {tuple(sorted(edge)): [] for edge in edges}
    for face_id, face in enumerate(m.faces):
        for a,b in zip(face,np.roll(face,-1)):
            key = tuple(sorted((a,b)))
            if key in incidence:
                incidence[key].append(face_id)
    adjacent = []
    for edge, pair in zip(edges, pairs):
        adjacent.append(sorted(incidence[tuple(sorted(edge))], key=lambda j:labels[j]))
        assert list(labels[adjacent[-1]]) == list(pair)
    adjacent = np.asarray(adjacent)
    pair_rows = []
    for row in census["candidates"]:
        mask = np.all(pairs == [row["plate_a"], row["plate_b"]],axis=1)
        assert np.count_nonzero(mask) == row["boundary_edge_count"]
        assert np.count_nonzero(rates[mask] > 0) == row["positive_opening_edge_count"]
        pair_rows.append({"pair":row["pair_id"],"edges":int(mask.sum()),"opening_edges":int(np.count_nonzero(rates[mask]>0)),"max_progress_m":float(progress[mask].max()),"lower_envelope_reached":bool(progress[mask].max()>=5000-1e-8),"weakness":"UNKNOWN"})
    # Virtual velocity map from Euler degrees of freedom to the exact diffuse
    # reference. Q^T b is torque ON the exterior driver (N m).
    cross = np.cross(np.eye(3)[None,:,:],xyz[:,None,:])
    Q = np.stack((np.einsum("nik,nk->ni",cross,east),np.einsum("nik,nk->ni",cross,north)),axis=1)
    Q = (Q[:,:,None,:]*weights[:,None,:,None]).reshape(2*m.n,36)
    assert np.allclose(Q @ (euler.ravel()/YEAR),m.basal_reference,rtol=0,atol=2e-23)
    archive = CausalArchive(r43 / "causal_archive",readonly=True)
    last = result["checkpoints"][-1]
    store = HistoryStore(source / "history")
    cp = {str(c.checkpoint_id):c for c in store.checkpoints()}
    assert len(cp)==105 and str(cp[CHECKPOINT].parent_checkpoint_id)==result["checkpoints"][-2]["checkpoint"]
    query = HistoryQueryService(store).state_at(history_id=result["history_id"],branch_id=result["branch_id"],domain="global_geodynamics_restart",time_key=cp[CHECKPOINT].time_key)
    assert str(query.state.state_id)==str(cp[CHECKPOINT].restart_state_ids[0])
    initial_refs = read(r40 / "physical_campaign/result.json")["checkpoints"][0]["payloads"]
    branches = {}
    edge_rows = [{"boundary_id":str(k),"pair":list(map(int,p)),"source_normal_m_per_year":float(v),"latent_E_m":float(E),"face_ids":list(map(int,f)),"actual_physical_rift_state":None} for k,p,v,E,f in zip(mesh.boundary_ids,pairs,rates,progress,adjacent)]
    for mode,factor in MODES.items():
        anchor = archive.query(result["history_id"], result["branch_id"],mode,result["clock_s"])
        assert anchor["checkpoint"] == CHECKPOINT and anchor["manifest"]
        key = anchor["manifest"]
        minimum = {n:archive.read_field(key,n) for n in ("u","v","stress","basal","heat","prestrain","ledger","clock")}
        minimum["clock"] = float(minimum["clock"])
        minimum["geo"] = {n:archive.read_field(key,"geo/"+n) for n in ("b","sea","mass")}
        state = reconstruct(minimum,m.columns)
        raw = load_original(source/"chunks",last["payloads"][mode]["manifest"])
        assert bits_state(state)==bits_state(raw)
        initial = restore(r40/"physical_campaign/payloads"/initial_refs[mode]["file"],initial_refs[mode]["sha256"])
        energy = energy_audit(model,initial,state)
        interface = interface_audit(model,initial,state)
        assert energy["cumulative_energy_relative"] <= ACCEPT["energy"] and energy["direct_GPE_relative"] <= ACCEPT["energy"]
        mass = float(np.max(abs(state["geo"]["mass"]/m.columns.mass0-1)))
        assert mass <= ACCEPT["mass"]
        force = state["basal"]
        torque = (Q.T @ force).reshape(12,3)
        power = -np.einsum("ij,ij->i",torque,euler/YEAR)
        assert np.isclose(power.sum(),-force @ m.basal_reference,rtol=1e-12)
        drag = m.foundation*basal_viscosity(state["clock"],factor)/(m.columns.rm.repeat(2).astype(float)*4480.**2)
        resistance = Q.T @ (drag[:,None]*Q)
        eigenvalues = np.linalg.eigvalsh(resistance)
        coeff = np.linalg.solve(resistance,torque.ravel())
        # This is the scale of a torque-feedback correction under the
        # inherited drag metric, NOT an admitted change of Euler rates.
        correction = (Q @ coeff).reshape(-1,2)*YEAR
        stress_ratio = np.zeros(m.nt)
        phase_min = float("inf"); thermal_min=float("inf"); thermal_max=0.
        resultant = np.zeros((m.nt,3))
        for index,sample in enumerate(model.samples):
            C,cap,w,T,P,margin,V = model.coefficients(sample,state["geo"],state["heat"]/model.capacity,factor)
            valid=w>0
            phase_min=min(phase_min,float(margin[valid].min()))
            thermal_min=min(thermal_min,float(T[valid].min()));thermal_max=max(thermal_max,float(T[valid].max()))
            stress_ratio[valid]=np.maximum(stress_ratio[valid],vm(state["stress"][index][valid])/cap[valid])
            resultant += w[:,None]*state["stress"][index]
        assert phase_min > 0 and stress_ratio.max()<=1+1e-12
        residual = np.asarray(state["geo"]["force"],float).ravel()-m.internal(resultant)-force
        area_ratio=np.asarray(state["geo"]["face"],float)/np.asarray(m.columns.geometry(m.columns.zero)[1],float)
        # Relative centroid motion across real adjacent faces, evaluated on
        # the initial conormal; a coarse deformation diagnostic, never slip.
        midpoint=radial[edges].mean(axis=1);midpoint/=np.linalg.norm(midpoint,axis=1)[:,None]
        centres=radial[m.faces].mean(axis=1)
        normal=np.cross(midpoint,radial[edges[:,1]]-radial[edges[:,0]])
        normal/=np.linalg.norm(normal,axis=1)[:,None]
        normal*=np.where(np.einsum("ij,ij->i",normal,centres[adjacent[:,1]]-centres[adjacent[:,0]])>0,1,-1)[:,None]
        u=state["u"].reshape(-1,2);v=state["v"].reshape(-1,2)
        U=u[:,0,None]*east+u[:,1,None]*north
        V=v[:,0,None]*east+v[:,1,None]*north
        face_u=U[m.faces].mean(axis=1);face_v=V[m.faces].mean(axis=1)
        opening=np.einsum("ij,ij->i",face_u[adjacent[:,1]]-face_u[adjacent[:,0]],normal)
        rate=np.einsum("ij,ij->i",face_v[adjacent[:,1]]-face_v[adjacent[:,0]],normal)*YEAR
        selection=np.all(pairs==[1,3],axis=1)
        for i,row in enumerate(edge_rows):
            row[mode]={"centroid_normal_relative_displacement_m":float(opening[i]),"centroid_normal_relative_rate_m_per_year":float(rate[i]),"adjacent_area_ratio":area_ratio[adjacent[i]].tolist(),"adjacent_max_yield_ratio":stress_ratio[adjacent[i]].tolist()}
        branches[mode]={"numeric_bits":True,"energy":energy,"interface":interface,"mass_relative":mass,"phase_margin_K":phase_min,"temperature_K":[thermal_min,thermal_max],"max_yield_ratio":float(stress_ratio.max()),"driver_torque_Nm_by_owner":torque.tolist(),"driver_power_W_by_owner":power.tolist(),"driver_power_W":float(power.sum()),"drag_metric_eigenvalues":range_of(eigenvalues),"torque_feedback_equivalent_euler_rate_rad_per_year":(coeff.reshape(12,3)*YEAR).tolist(),"torque_feedback_equivalent_surface_speed_m_per_year":range_of(np.linalg.norm(correction,axis=1)),"independent_force_residual_relative":float(np.linalg.norm(residual)/max(np.linalg.norm(force),1)),"pair_1_3_centroid_displacement_m":range_of(opening[selection]),"pair_1_3_centroid_rate_m_per_year":range_of(rate[selection]),"pair_1_3_yield_ratio":range_of(stress_ratio[adjacent[selection]]),"pair_1_3_area_ratio":range_of(area_ratio[adjacent[selection]]),"source_manifest":last["payloads"][mode]["manifest"],"causal_manifest":key}
        print("MODE_PASS",mode,branches[mode]["driver_power_W"],branches[mode]["pair_1_3_centroid_displacement_m"],flush=True)
    archive.close()
    report={"checkpoint":CHECKPOINT,"clock_s":pin["clock_s"],"history_id":pin["history_id"],"branch_id":pin["branch_id"],"mesh_sha256":mesh.normalized_sha256,"custody":pins,"branches":branches,"pair_census":pair_rows,"edge_count":len(edges),"edge_rows":edge_rows,"source_semantics":"latent fixed-T0 Euler progress, no reset, actual rift unknown","new_physical_times":0,"elapsed_s":time.monotonic()-start}
    out.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print("GUARD_AUDIT_PASS",flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    if args.out.exists():raise FileExistsError(args.out)
    main(args.out)
