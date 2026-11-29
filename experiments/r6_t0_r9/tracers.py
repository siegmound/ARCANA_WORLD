"""A conservative trace stock fixture and static assemblage bounds."""
from pathlib import Path
import json
import math
import shutil
import sys

from layers import digest
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r7"))
from r7_science import Executor
from history import Coordinator,prepare
from admission import state_digest

def partition(stock,mass,f,D):
    if not (mass>0 and stock>=0 and 0<f<1 and D>0):
        raise ValueError("TRACE_PARTITION_DOMAIN")
    liquid=stock/(mass*(f+(1-f)*D))
    return {"liquid_kg":mass*f*liquid,"solid_kg":mass*(1-f)*D*liquid,
            "C_liquid_kg_kg":liquid,"C_solid_kg_kg":D*liquid}

def viscosity(phases):
    if (not phases or abs(math.fsum(x[0] for x in phases)-1)>1e-12 or
            any(not math.isfinite(f+v) or f<0 or v<=0 for f,v in phases)):
        raise ValueError("ASSEMBLAGE_DOMAIN")
    return (1/math.fsum(f/v for f,v in phases),math.fsum(f*v for f,v in phases))

def run(out,stock,geo):
    out.mkdir()
    t=json.loads((HERE/"trace_pin.json").read_text())
    f=t["melt_fraction"]
    rows={}
    for elem,(lo,hi) in t["bulk_D_bounds"].items():
        checks=[partition(1e-5,100.,f,d) for d in (lo,hi)]
        for x in checks:
            if abs((x["liquid_kg"]+x["solid_kg"])/1e-5-1)>1e-10:
                raise ValueError("TRACE_CONSERVATION")
        rows[elem]=checks
    # Move a known fraction between explicit owners in the test frame.
    trace=rows["Th"][0]["liquid_kg"]
    moved=trace*.25
    ledger=dict(source_before=trace,sink_before=0.,source_after=trace-moved,sink_after=moved,
                element="Th",quantity="kg",ownership=["FIXTURE_MELT_CELL","FIXTURE_TARGET_CELL"])
    Fe,S=.055845,.032065
    reaction=dict(debit={"Fe":Fe,"S":S},credit_species={"FeS":Fe+S},
                  conserved_element_mass={"Fe":Fe,"S":S},units="kg")
    b=viscosity([(0.57,1e20),(.43,4e21)])
    report=dict(semantics="stored_exact",physical_resolution="missing_resolution",
                centroid_source=None,resolution_m=None,canonical_epoch=None,uncertainty="published D-model spread",
                assembly_viscosity_Pa_s=b,phase_viscosities="prescribed fixture, physical phase laws unqualified",
                stock_sha=digest(stock),geography_sha=digest(geo),
                partition=rows,transport=ledger,reaction=reaction,
                Deep_authority="separate",exploitable_deposits=None,physical_admission=False)
    packet=out/"trace.json"
    packet.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    additions=[packet]
    for path in (stock,geo):
        p=out/path.name
        shutil.copyfile(path,p)
        additions.append(p)
    state=state_digest(report)
    st=Coordinator(out/"history")
    try:
        files={p.name:{"sha":digest(p)} for p in additions}
        with Executor(prepare,2,8,seconds=60) as ex:
            st.ingest(ex,[(state,out,dict(parents=[],files=files,
                          domain="R9_STATIC_TRACE",semantics="stored_exact",canonical_epoch=None,
                          time=None,bbox=None,anchor=None,mask="UNKNOWN",uncertainty="model spread"))],"zlib6")
        st.restore(state,out/"restore")
        if not all(digest(out/"restore"/name)==v["sha"] for name,v in files.items()):
            raise ValueError("TRACE_RESTORE")
    finally: st.db.close()
    (out/"receipt.json").write_text(json.dumps(dict(exact_restore=True,state_id=state,files=sorted(files)),indent=2)+"\n")
if __name__=="__main__":
    run(*(Path(x) for x in sys.argv[1:]))
