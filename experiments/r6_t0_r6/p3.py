"""Fail-closed product admission and exact HistoryStore re-ingestion of sealed native bytes."""
from r6env import HERE,CON,Executor,Path,save
from base import ROOT,sha
from history import Coordinator,prepare
from heat import audit as heat_audit,Volume,Transfer
from inventory import candidates
import json
import sys

RADIAL=json.loads((HERE/"t0_r_d_gate.json").read_text())
GATES={
    "T0-R":tuple(RADIAL["radial_required"]),
    "T0-M":("GEOMETRY_AND_D12","ADMITTED_3D_PTX_DENSITY","P2_RHEOLOGY_BOUNDARY",
            "NATIVE_AMR_CONSISTENCY","NATIVE_RESTART_AND_BALANCE"),
    "T0-C":("ADMITTED_THERMOCHEMICAL_STATE","ADMITTED_MECHANICAL_STATE","COMMON_SUPPORT_INTERFACE",
            "ELEMENT_AND_ENTHALPY_TERMS_CLOSED","P3_CAUSAL_ARCHIVE","CHECKPOINT_REPLAY_AUTHORITY"),
}


def admit(product,certificates,base):
    blockers=[]
    for required in GATES[product]:
        authority=certificates.get(required)
        if authority is None or authority.get("status")!="PASS":
            blockers.append(required)
            continue
        locator=base/authority.get("manifest","")
        if not locator.resolve().is_relative_to(base.resolve()) or not locator.is_file():
            blockers.append(required)
        elif sha(locator)!=authority.get("sha256"):
            blockers.append(required)
        else:
            try:
                document=json.loads(locator.read_text())
                if document.get("gate")!=required or document.get("status")!="PASS":
                    blockers.append(required)
            except (ValueError,OSError,AttributeError):
                blockers.append(required)
    if product=="T0-R" and RADIAL["approval"] is None and "AUTHOR_APPROVAL" not in blockers:
        blockers.append("AUTHOR_APPROVAL")
    return {"product":product,"admitted":not blockers,"missing":blockers}


def semantics(kind,parent,child):
    old=parent.get("checkpoint_sha")
    if not old:
        return "missing_resolution"
    if kind=="native_bytes":
        return "stored_exact" if child.get("checkpoint_sha")==parent.get("checkpoint_sha") else "missing_resolution"
    if kind=="interpolation":
        return "derived_refinement"
    if kind=="native_replay":
        if child.get("checkpoint_sha")==parent.get("checkpoint_sha"):
            return "stored_exact"
        if (child.get("validated_native_refinement") and child.get("validation_manifest_sha")
                and child.get("parent_sha")==parent.get("checkpoint_sha")
                and child.get("new_solver_scope") and child.get("smaller_resolved_scale")):
            return "physical_refinement_candidate"
    return "missing_resolution"


def energy_fixture():
    initial=next(r for r in candidates() if r["alternative"]=="REFERENCE_METAL_CONTROL"
                 and r["metal_mass_prior"]==.3)["undivided_silicate"]
    total=sum(initial.values())
    a,b=(20.,20.)
    stock={name:{k:mass*v/total for k,v in initial.items()} for name,mass in (("left",a),("right",b))}
    if any(abs(sum(vals.values())-20.)>1e-10 for vals in stock.values()):
        raise ValueError("FIXTURE_STOCK")
    return dict(stock=stock,element_exchange_fixture_kg=0.,physical_boundary_law=None,
                energy=heat_audit({"left":Volume(a,1000,997),"right":Volume(b,2000,2011)},
                [("owned_left","left",10.),("owned_right","right",8.)],
                [("outside_left","left",7.),("outside_right","right",3.)],
                [Transfer("internal_face","coupler","left","right",6.)],20.))


def run(out):
    admissions=[admit(p,{},out) for p in GATES]
    old=ROOT/"restart/zlib6"
    manifest=json.loads((ROOT/"MANIFEST.json").read_text())["files"]
    files={str(f.relative_to(old)):{"sha":sha(f)} for f in old.rglob("*") if f.is_file()}
    if not files or any(rec["sha"]!=manifest[str((old/name).relative_to(ROOT))] for name,rec in files.items()):
        raise ValueError("NATIVE_SOURCE_HASH")
    parent=sha(ROOT/"MANIFEST.json")
    experiment="G46_R3_verified_native_checkpoint"
    records=[(parent,out,dict(parents=[],files={},metadata_only=True)),
      (experiment,old,dict(parents=[parent],files=files,semantics="stored_exact",
          canonical_epoch=None,anchor=None,mask="as encoded in native payload; no physical support inferred",
          uncertainty=None,domain="G46_synthetic_seconds",time=.001,
          lineage="R3 exact bytes; historic G46 runtime evidence pinned through parent",bbox=None))]
    store=Coordinator(out/"history")
    with Executor(prepare,4,100,seconds=60) as ex:
        count=store.ingest(ex,records,"zlib6")
    dest=out/"restored_native"
    store.restore(experiment,dest)
    if any(sha(dest/name)!=meta["sha"] for name,meta in files.items()):
        raise ValueError("NATIVE_RESTORE_HASH")
    query=store.query("WORLD_HISTORY",0,[-90,90,-180,180])
    store.db.close()
    save(out/"p3.json",dict(admissions=admissions,heat_accounting=energy_fixture(),
        restored_exact_files=len(files),chunks=count,source_manifest=parent,
        WORLD_HISTORY_resolution=query["semantics"],replay_calls=0,anchors_assigned=0,
        semantic_cases={k:semantics(k,{"checkpoint_sha":"old"},{"checkpoint_sha":"old" if k=="native_bytes" else "new"})
                        for k in ("native_bytes","interpolation","native_replay")}))


if __name__=="__main__":
    run(Path(sys.argv[1]))
