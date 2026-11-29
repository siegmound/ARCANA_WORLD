"""Limited conditional extrema and a constructive contradictory prior."""
import json
from pathlib import Path
import sys
import warnings

from scipy.optimize import OptimizeWarning

from geo_stocks import Executor, HERE, R10, lp, load, sealed
from r6env import Task


def solve(args):
    warnings.filterwarnings("ignore",category=OptimizeWarning,message="Unrecognized options.*threads")
    bulk,ferric,targets,salinity,objective,prior=args
    return lp(bulk,float(ferric),targets,salinity,objective,prior)


def run(path, dossier, r8):
    pin=load(HERE/"marginals_pin.json")
    archive=load(dossier)
    raw=load(sealed(r8,"stocks_final.json",R10["R8_manifest"]))["scenarios"]
    tasks=[]
    identifiers=[]
    for name in pin["scenario_names"]:
        case=next(x for x in archive["cases"] if x["id"]==[
            name,pin["ferric"],pin["sea_level_m"],pin["salinity"],pin["side"]])
        args=(raw[name]["bulk_kg_per_kg"],pin["ferric"],case["target_mass_kg_kg"],pin["salinity"])
        for owner,e in (("core",None),("mantle","H"),("unknown_reserve","H")):
            for sign in (1,-1):
                key=(name,owner,e,sign)
                identifiers.append(key)
                tasks.append(Task(key,(*args,(sign,owner,e),False)))
        key=(name,"negative_R8_water_prior")
        identifiers.append(key)
        tasks.append(Task(key,(*args,None,True)))
    with Executor(solve,pin["workers"],pin["LP_addendum_max_calls"],seconds=pin["seconds"]) as ex:
        rows=[{"id":key,"result":r} for key,(_,r) in zip(identifiers,ex.map(tasks),strict=True)]
    if any(r["result"]["feasible"] == (len(r["id"])==2) for r in rows):
        raise ValueError("MARGINAL_CONTROL")
    path.write_text(json.dumps(rows,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    run(*(Path(x) for x in sys.argv[1:]))
