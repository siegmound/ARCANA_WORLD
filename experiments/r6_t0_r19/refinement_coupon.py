"""Run Fastscapelib at factor 2 using the recovered R18 manufactured checkpoint."""
import json
import math
from pathlib import Path
import shutil
import sys

from arcana_worldsim.r6.hierarchical_refinement import subdivide_parent_cells
from arcana_worldsim.r6.identity import content_hash,freeze_json,thaw_json
from arcana_worldsim.r6.provider_run import Artifact,ExperimentalProviderRun,ParentRequirement,RunSpec,SupervisorBudget
from arcana_worldsim.r6.query import HistoryQueryService
from arcana_worldsim.r6.registry import ProviderDescriptor,ProviderRegistry
from arcana_worldsim.r6.replay import validate_replay_inputs
from arcana_worldsim.r6.state import SpatialSupport
from arcana_worldsim.r6.store import HistoryStore
from arcana_worldsim.r6.initial_world.grid import GlobalGrid1Degree

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/"r6_t0_r12"))
from gravity import digest,load,sealed

R18="c9458a47a8a9e54c1b81b48eb5f5c57604bd18e886f7ed05befde3005aaae18c"
WHEEL="5a0d3539d261f4958d76429c0f4150c97459d7a8fbf0af2b7523f83487a4987d"
CAMPAIGN="ARCANA_R16_20261130"


def angular(bounds):
    s,n,w,e=map(math.radians,bounds)
    return (math.sin(n)-math.sin(s))*(e-w)


def run(out,r18,surface):
    out.mkdir()
    prefix="checkpoint_final/history/"
    for name in load(r18/"MANIFEST.json")["files"]:
        if name.startswith(prefix):
            target=out/"history"/name.removeprefix(prefix)
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(sealed(r18,name,R18),target)
    parent_report=load(sealed(r18,"checkpoint_final/result.json",R18))
    store=HistoryStore(out/"history")
    recipe=store.read_replay_recipe(parent_report["replay"]["recipe_id"])
    older=validate_replay_inputs(store,recipe)
    source=store.read_state(older.expected_state.parent_state_ids[0])
    terrain=thaw_json(source.value)["variables"]
    cells=source.spatial_support.cell_ids
    child=subdivide_parent_cells(parent_cell_ids=cells,subdivision_factor=2,request_scope="R19 D12 refined drainage")
    # Keep parent order from SOURCE and test bounds against the independent base grid.
    children=[c for cell in cells for c in child if c.parent_cell_id==cell]
    grid=GlobalGrid1Degree()
    columns={"area_m2":[],"candidate_kg":[],"height_m":[]}
    mask, owners=[],[]
    provenance=store.read_provenance(source.provenance_ids[0])["attributes"]["binding"]
    area_error={}
    for k,cell in enumerate(cells):
        row,col=map(int,(cell.split("-")[1][1:],cell.split("-")[2][1:]))
        parent=(grid.lat_bounds_deg[row],grid.lat_bounds_deg[row+1],grid.lon_bounds_deg[col],grid.lon_bounds_deg[col+1])
        group=[c for c in children if c.parent_cell_id==cell]
        solid=angular(parent)
        fractions=[]
        for c in group:
            s,n,w,e=c.south_deg,c.north_deg,c.west_deg,c.east_deg
            if not (parent[0]<=s<n<=parent[1] and parent[2]<=w<e<=parent[3]):
                raise ValueError("REFINED_CHILD_BOUNDARY")
            fractions.append(angular((s,n,w,e))/solid)
        area_error[cell]=abs(sum(fractions)-1.)
        if area_error[cell]>1e-12 or len(set((c.child_row,c.child_column) for c in group))!=4:
            raise ValueError("REFINED_AREA_CLOSURE")
        known=provenance["mask"][k]=="KNOWN"
        for fraction in fractions:
            mask.append(provenance["mask"][k])
            owners.append(provenance["owners"][k])
            for name in columns:
                value=terrain[name][k]
                columns[name].append((value if name=="height_m" else value*fraction) if known else None)
    if mask.count("UNKNOWN")!=4:
        raise ValueError("REFINED_D12_MASK")
    z=terrain["height_m"][:2]
    base=[[min(z)-1. for _ in range(5)] for _ in range(5)]
    base[1][1],base[1][3]=z
    base[2][2]-=16.
    base[4][2]-=8.
    blocks=[[[2*i+di,2*j+dj] for di in (0,1) for dj in (0,1)] for i,j in ((1,1),(1,3),(1,2))]
    fixture={"raster":base,"spacing_m":math.sqrt(sum(terrain["area_m2"][:2])/2),
             "source_blocks":blocks,"outlet_row":4,"outlet_col":2,"columns":columns,
             "child_ids":[c.cell_id for c in children],"mask":mask,"owners":owners}
    dataset=out/"refined_fixture.json"
    dataset.write_text(json.dumps(fixture,indent=2)+"\n")
    binding=ProviderRegistry()
    engine=ExperimentalProviderRun(binding,store,CAMPAIGN)
    product="refined_drainage_coupon"
    units={"outlet_raster_index":"index","area_m2":"m2","candidate_kg":"kg","height_m":"m"}
    support=SpatialSupport("R19_CHILD_GRID_D12",tuple(fixture["child_ids"]),"SOURCE half degree mapped to manufactured refined raster")
    time=source.time_support
    provider=ProviderDescriptor("Fastscapelib",product,"0.3.0",
        {k:{"units":v,"semantic_role":k} for k,v in units.items()},support.grid_id,support.native_resolution,
        "SNAPSHOT","static refined routing","experimental manufactured",digest(dataset),str(recipe.recipe_id),
        {"epochs":(time.time_key,),"consumers":("checkpoint_refinement",)},adapter_id="R19_refined_route")
    binding.register(provider)
    python=Path(sys.executable).resolve()
    adapter=HERE/"refined_route.py"
    paths={"dataset":dataset,"contract":Path(__file__).resolve(),"adapter":adapter,"validator":Path(__file__).resolve(),
           "runtime":next(surface.glob("fastscapelib-*.whl")),"python":python,
           "extension":next((surface/"install").glob("_fastscapelib*.so")),
           "supervisor":HERE.parent/"r6_thermo_provider_pilot_v1/arcana_hpc_supervisor.py",
           "supervisor_runtime":Path("/usr/bin/python3").resolve()}
    artifacts={k:Artifact(v,WHEEL if k=="runtime" else digest(v)) for k,v in paths.items()}
    old=older.expected_state
    old_binding=store.read_provenance(old.provenance_ids[0])["attributes"]["binding"]
    require=ParentRequirement("Fastscapelib",old.domain,old_binding["provider"]["semantics"],old_binding["units"],
                              old.spatial_support,tuple(old.applicability["mask"]),tuple(old.applicability["owners"]))
    spec=RunSpec(provider.provider_id,product,"checkpoint_refinement",time,time.time_key,0.,0.,support,
                 tuple(mask),tuple(owners),units,artifacts,30,1500000,(str(old.state_id),),(require,),
                 {"factor":2,"checkpoint":str(older.checkpoint.checkpoint_id)},supervisor_budget=SupervisorBudget(536870912,2147483648,.05))

    def validate(doc):
        if (doc["coarse_outlet"]!=22 or doc["routed"][-4:]!=[None]*4 or doc["physical_state_updated"]):
            raise ValueError("REFINED_COARSE_TOPOLOGY")
        return {"outlet_raster_index":doc["routed"],**columns}

    result=engine.execute(spec,out/"provider_run",lambda target:[python,"-s",adapter,target,dataset],validate,
        env={"PATH":"/usr/bin:/bin","PYTHONPATH":str(surface/"install"),"LC_ALL":"C.UTF-8",
             "OPENBLAS_NUM_THREADS":"1","OMP_NUM_THREADS":"1","PYTHONDONTWRITEBYTECODE":"1"})
    readback=HistoryQueryService(HistoryStore(out/"history"))
    state=readback.state_at(history_id=engine.history,branch_id=engine.branch,domain=product,time_key=time.time_key)
    if state.status!="FOUND" or str(state.state.state_id)==str(old.state_id):
        raise ValueError("REFINED_QUERY_IDENTITY")
    result_columns=thaw_json(state.state.value)["variables"]
    returned={}
    for i,cell in enumerate(cells):
        sl=slice(4*i,4*i+4)
        vals={name:result_columns[name][sl] for name in units}
        if i==2:
            if any(any(x is not None for x in col) for col in vals.values()):
                raise ValueError("REFINED_UNKNOWN_AGGREGATION")
            returned[cell]={name:None for name in units}
            continue
        area=math.fsum(vals["area_m2"])
        mass=math.fsum(vals["candidate_kg"])
        height=math.fsum(q*a for q,a in zip(vals["height_m"],vals["area_m2"],strict=True))/area
        for key,value in (("area_m2",area),("candidate_kg",mass),("height_m",height)):
            if not math.isclose(value,terrain[key][i],rel_tol=1e-12):
                raise ValueError("REFINED_AGGREGATION")
        returned[cell]=dict(area_m2=area,candidate_kg=mass,height_m=height,coarse_outlet=22)
    result_report=dict(disposition="PASS_NEW_REFINED_MANUFACTURED_EXECUTION",old_replay_id=str(recipe.recipe_id),
             state=result,source_checkpoint=str(older.checkpoint.checkpoint_id),original_state_id=str(old.state_id),
             unweighted_geometry_error=area_error,aggregated=returned,child_count=len(children),
             unknown_children=mask.count("UNKNOWN"),lineage=readback.lineage(result["state_id"]),
             physical_trajectory=False)
    (out/"result.json").write_text(json.dumps(thaw_json(freeze_json(result_report)),allow_nan=False,indent=2)+"\n")


if __name__=="__main__":
    run(*(Path(x).resolve() for x in sys.argv[1:]))
