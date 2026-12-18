"""Select the exact published numerical operator for the final replay."""
import argparse
from pathlib import Path
from run_r41 import read
import verify_campaign as check

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("contract",type=Path);p.add_argument("audit",type=Path);p.add_argument("out",type=Path)
    p.add_argument("--skip-replay",action="store_true")
    x=p.parse_args()
    r=read(x.root/"result.json")
    kind=r["accepted"][-1].get("operator_kind","R42_PROJECTED")
    if kind=="STABLE_GPE_PRECISE_ENDPOINT":
        from precise_endpoint import PreciseProjectedCentennial
        check.ProjectedCentennial=PreciseProjectedCentennial
    elif kind=="STABLE_GPE_GAUSS":
        from stable_midpoint import StableProjectedCentennial
        check.ProjectedCentennial=StableProjectedCentennial
    elif kind!="R42_PROJECTED":
        raise ValueError("unrecognized historical operator")
    check.main(x.root,x.contract,x.audit,x.out,x.skip_replay)
