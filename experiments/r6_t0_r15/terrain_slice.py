"""Connect the governed static geology adapter and R14 exchange to the R6 core."""
from dataclasses import replace
import json
import math
from pathlib import Path
import subprocess
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
sys.path[:0]=[str(REPO/"src"),str(HERE.parent/"r6_t0_r14"),str(HERE.parent/"r6_t0_r12")]
from arcana_worldsim.r6.geological_source_t0_adapter import extract
from arcana_worldsim.r6.state import DomainStateEnvelope, TimeSupport, SpatialSupport, SupportClass, AuthorityClass
from arcana_worldsim.r6.provenance import ProvenanceRecord
from arcana_worldsim.r6.identity import BranchId,HistoryId
from arcana_worldsim.r6.registry import ProviderDescriptor,ProviderRegistry
from arcana_worldsim.r6.store import HistoryStore
from exchange import Packet, Support, remap, sha
from gravity import digest, load, sealed

PIN=load(HERE/"slice_contract.json")
HISTORY=str(HistoryId.from_payload({"campaign":"R15","scope":"experimental"}))
BRANCH=str(BranchId.from_payload({"history":HISTORY,"scope":"static-candidate"}))
TIME="T0-210Ma"


def use_packet(packet,registry,authority,support,upstream,checkpoint,as_of=0.):
    if packet.interval_s[1]>as_of:
        raise ValueError("CAUSAL_LOOKAHEAD")
    try:
        provider=registry.get(packet.provider)
    except KeyError as exc:
        raise ValueError("PROVIDER_NOT_BOUND") from exc
    if provider.product_id!=packet.exchange:
        raise ValueError("PROVIDER_PRODUCT_MISMATCH")
    packet.validate(authority,support,upstream,checkpoint,epoch=PIN["epoch"])


def bind_store(out, source_rows, packet, archive_inputs):
    derived=ProvenanceRecord.create(activity="R15_SOURCE_geology_and_terrain_exchange",
        input_refs=tuple(archive_inputs.values()),source_refs=("R6 SOURCE", "R11 triangle ledger", "R14 topography exchange"),
        attributes={"input_identity":archive_inputs,"epoch":packet.epoch,"provider":packet.provider,
                    "consumer":packet.consumer,"support_sha256":packet.support_sha256,
                    "cache_key":sha(dict(archive_inputs, support=packet.support_sha256,epoch=packet.epoch))})
    rows=[]
    for i,cell in enumerate(packet.support.cell_ids):
        known=packet.support.mask[i]=="KNOWN"
        state=DomainStateEnvelope.create(history_id=HISTORY,branch_id=BRANCH,domain="topography",
                time_support=TimeSupport(TIME,"ARCANA_T0_CANDIDATE", "SNAPSHOT"),
                spatial_support=SpatialSupport(packet.support.grid_sha256,(cell,),"SOURCE 1 degree parent"),
                authority_class=AuthorityClass.DERIVED_AUTHORITY if known else AuthorityClass.NONE,
                support_class=SupportClass.DERIVED_SUPPORTED if known else SupportClass.UNKNOWN,
                provenance_ids=(str(derived.record_id),),
                value=dict(height_m=packet.values["height_m"][i], substrate_area_m2=packet.values["substrate_area_m2"][i],
                           nominal_crust_mass_candidate_kg=source_rows[i]["nominal_crust_mass_kg"]) if known else None,
                uncertainty={"density":"authored interval, physical stock unknown","terrain": "SOURCE candidate"},
                applicability={"owner":packet.support.owner[i],"area_m2":packet.support.area_m2[i],"canonical":False},
                model_derived=True)
        rows.append(state)
    store=HistoryStore(out)
    store.append_transaction([derived,*rows])
    return rows,str(derived.record_id)


def verify_store(store, cells, expected_rows):
    states=HistoryStore(store)
    ids=[]
    for cell,expected in zip(cells,expected_rows,strict=True):
        found,=states.find_states(history_id=HISTORY,branch_id=BRANCH,domain="topography",time_key=TIME,cell_id=cell)
        if found.to_dict()!=expected:
            raise ValueError("QUERY_PARITY")
        trail=states.trace_provenance(found)
        if not trail:
            raise ValueError("MISSING_PROVENANCE")
        ids.append(str(found.state_id))
    return ids


def run(out,source,parts,r11):
    head=subprocess.check_output(["git","-C",str(source),"rev-parse","HEAD"],text=True).strip()
    if head!=PIN["source_commit"] or subprocess.check_output(["git","-C",str(source),"status","--porcelain"]):
        raise ValueError("SOURCE_IDENTITY")
    cell_ids=tuple(sorted(PIN["cells"]))
    source_geo=extract(source,list(cell_ids),plate_partition=parts)
    originals={r["parent_cell_id"]:r for r in source_geo["native_cell_source_records"]}
    manifest=PIN["R11_manifest"]
    memo=load(sealed(r11,"geography/geography.json",manifest))
    if memo["provenance"]["SOURCE"]!=head:
        raise ValueError("TRIANGLE_SOURCE_JOIN")
    ledger=sealed(r11,"geography/triangle_ledger.npz",manifest)
    with np.load(ledger) as data:
        subset=np.isin(data["parent_cell"],cell_ids)
        parent=data["parent_cell"][subset]
        omega=data["solid_angle_sr"][subset]
        heights=data["rock_top_elevation_m"][subset]
        volumes=data["solid_crust_volume_m3"][subset]
        ownership=data["crust_owner"][subset]
        thickness=data["crust_thickness_m"][subset]
        mask=data["PRE_D12"][subset] & (ownership<2)
    radius=memo["radius_m"]
    area=omega*radius**2
    overlap=np.array([(parent==cell)*area for cell in cell_ids])
    targets=overlap.sum(axis=1)
    statuses=np.where(mask,"KNOWN","UNKNOWN").tolist()
    known_height=[float(v) if ok else None for v,ok in zip(heights,mask,strict=True)]
    known_area=[float(v) if ok else None for v,ok in zip(area,mask,strict=True)]
    source_cells=[]
    mass=[]
    for cell,selection,size in zip(cell_ids,overlap>0,targets,strict=True):
        rec=originals[cell]
        own,=np.unique(ownership[selection])
        h=rec["source_authored_crustal_thickness_m"]
        if not np.all(thickness[selection]==h):
            raise ValueError("CRUSTAL_THICKNESS_JOIN")
        rho=rec["reference_crust_density_nominal_kg_m3"]
        local=selection & mask
        geocentric=radius+heights[local]
        expected=sum(omega[local]*h*(geocentric**2+geocentric*(geocentric-h)+(geocentric-h)**2)/3.)
        if not math.isclose(expected,float(volumes[local].sum()),rel_tol=1e-10):
            raise ValueError("CRUST_VOLUME")
        source_cells.append(dict(cell=cell,owner=f"SOURCE_plate_{rec['source_plate_id']}/crust_{int(own)}",
            nominal_crust_mass_kg=float(expected*rho) if local.sum()==selection.sum() else None,
            area_m2=float(size),area_geometry="G43 great-circle triangles on ratified reference sphere"))
        mass.extend((float(volumes[i]*rho) if mask[i] else None,i) for i in np.flatnonzero(selection))
    assert all((overlap>0).sum(axis=0)==1)
    m=remap(area,targets,overlap,[v for v,_ in sorted(mass,key=lambda p:p[1])],"extensive",statuses)
    topo=remap(area,targets,overlap,known_height,"intensive",statuses)
    space=remap(area,targets,overlap,known_area,"extensive",statuses)
    assert all(a is None if b is None else math.isclose(a,b,rel_tol=1e-10)
               for a,b in zip(m["values"],[x["nominal_crust_mass_kg"] for x in source_cells],strict=True))
    assert "UNKNOWN" in topo["mask"] and "KNOWN" in topo["mask"]
    support=Support(sha({"cell_ids":cell_ids,"triangle_ledger":digest(ledger)}),cell_ids,math.pi*radius/180.,
                    tuple(map(float,targets)),tuple(topo["mask"]),tuple(r["owner"] for r in source_cells))
    authority=digest(source/"R6_INITIAL_WORLD_PHYSICAL_SPECIFICATION.json")
    packet=Packet("topography","B","E",support,PIN["epoch"],TIME,(0.,0.),authority,support.digest,{},
                  {"height_m":"m","substrate_area_m2":"m2"},
                  {"height_m":tuple(topo["values"]),"substrate_area_m2":tuple(space["values"])},
                  {"height_m":"static SOURCE terrain","substrate_area_m2":"covered D12 support"})
    provider=ProviderDescriptor("B","topography",head,{name:dict(units=unit,semantic_role=mode)
        for name,unit,mode in (("height_m","m","intensive"),("substrate_area_m2","m2","extensive"))},
        "R6_GLOBAL_GEOGRAPHY_1DEG_V1","SOURCE 1 degree with G43 intersections","T0 static candidate 210 Ma",
        "signed elevation and covered area in D12","conditional evidence",digest(ledger),
        "R6 INITIAL WORLD source and R11 sealed triangle ledger",
        {"canonical":False,"output_ownership":"preserved SOURCE plate and crust class"},
        missing_variables=("discharge","physical_rock_mass"),adapter_id="geological_source_t0_adapter")
    registry=ProviderRegistry()
    registry.register(provider)
    use_packet(packet,registry,authority,support.digest,{},TIME)
    negative={}
    for tag, item, expected in (("future",replace(packet,interval_s=(1.,1.)),"CAUSAL_LOOKAHEAD"),
                                ("stale",replace(packet,support_sha256=sha("old support")),"EXCHANGE_LINEAGE_CHANGED"),
                                ("units",replace(packet,units={"height_m":"km","substrate_area_m2":"m2"}),"EXCHANGE_UNITS"),
                                ("provider",replace(packet,provider="missing"),"PROVIDER_NOT_BOUND")):
        try:
            use_packet(item,registry,authority,support.digest,{},TIME)
        except ValueError as exc:
            if expected not in str(exc): raise
            negative[tag]=str(exc)
        else:
            raise ValueError("NEGATIVE_CONTROL_ACCEPTED")
    out.mkdir()
    provenance=dict(source_field=source_geo["source_field_package_sha256"],partition=digest(parts),ledger=digest(ledger),
                    R14_topography_contract=digest(HERE.parent/"r6_t0_r14/exchange_contracts.json"),
                    source_spec=authority, adapter=digest(REPO/"src/arcana_worldsim/r6/geological_source_t0_adapter.py"),
                    bridge=digest(Path(__file__)), provider_descriptor_sha256=sha(provider.to_dict()))
    rows,pid=bind_store(out/"history",source_cells,packet,provenance)
    summaries=[row.to_dict() for row in rows]
    ids=verify_store(out/"history",cell_ids,summaries)
    with (out/"slice.json").open("x") as handle:
        json.dump(dict(cells=cell_ids,source=source_geo,exchange=dict(height=topo,area=space,conditional_mass=m),
                       provider=provider.to_dict(),provenance=provenance,provenance_id=pid,query_ids=ids,states=summaries,negative=negative,
                       physical_history_writes=0,drainage_discharge=None),handle,indent=2,allow_nan=False)
        handle.write("\n")


if __name__=="__main__":
    run(*(Path(x) for x in sys.argv[1:]))
