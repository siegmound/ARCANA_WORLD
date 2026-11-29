"""Audit canonical and G43 source coverage without assigning stock values."""
from pathlib import Path
import json
import re
import sys
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"r6_t0_r7"))
from admission import digest,load,ratified

CANON="58ce3ccdef7a1e395877446948b5e4a06c1316bc1b5a79e9af679b66448778fd"
KEYS={
 "crust":r"crust|crosta|lithosphere|litosfera",
 "hydrosphere":r"hydrosphere|idrosfera|ocean|water inventory|water stock",
 "atmosphere":r"atmospher|atmosfer|partial pressure",
 "volatiles":r"volatil|hydrogen budget|carbon budget|nitrogen budget",
 "soils":r"soil|pedogen|suol[oi]",
 "resources":r"natural resources|mineral resources|ore deposit|risorse naturali|giaciment",
}
def run(dest,workspace,g43):
    zips=list(workspace.glob("ARCANA_UNIVERSE_CANON_v0_3_73*.zip"))
    canon=next((p for p in zips if digest(p)==CANON),None)
    if canon is None or not ratified():
        raise ValueError("CANON_OR_RATIFICATION")
    candidates={k:[] for k in KEYS}
    with ZipFile(canon) as z:
        names=[p for p in z.namelist() if "/CANON/" in p and p.endswith(".md")]
        for p in names:
            lines=z.read(p).decode("utf-8","replace").splitlines()
            for key,expression in KEYS.items():
                exact=[i for i,line in enumerate(lines,1) if re.search(r"\b(?:"+expression+r")\w*",line,re.I)]
                if exact:
                    candidates[key].append({"path":p.split("/CANON/",1)[1],"lines":exact})
    manifest=g43/"MANIFEST.json"
    if digest(manifest)!="44bac8b010a6fbdcf31ba1bcb1ab4dd7cada7148d0f7960b4a8135a561d43a62":
        raise ValueError("G43_MANIFEST")
    p=g43/"MANTLE_INITIALIZER_CONTRACT.json"
    if digest(p)!=load(manifest)["files"][p.name]:
        raise ValueError("G43_CONTRACT")
    c=load(p)
    record=dict(canon_sha256=CANON,documents_scanned=len(names),ratification_valid=True,
                search_hits=candidates,G43=dict(geometry=c["geometry"],D12=c["D12"],
                                absolute_pressure=c["pressure"]["absolute_pressure"] if "pressure" in c else None),
                status=dict(crust="PRE geometry and source footprints; globally bound T0 elemental stock UNKNOWN",
                            hydrosphere="Earth analogue candidate; ARCANA stock UNKNOWN",
                            atmosphere="Earth analogue candidate; ARCANA inventory/speciation UNKNOWN",
                            volatiles="Earth bulk analogue, no ARCANA shell speciation",
                            soils="no admitted T0 stock on source-coupled support",
                            resources="transported element tracers candidate; no deposit grades or stock admission"),
                method="canonical corpus indexed by term, with G43 geometry and D12 bindings checked; text hits do not themselves establish stock authority")
    with dest.open("x") as f: json.dump(record,f,indent=2);f.write("\n")
if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:]))
