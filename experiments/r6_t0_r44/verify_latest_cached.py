"""Final independent replay using a bounded cache of SHA-verified blocks."""
import argparse
from pathlib import Path
from run_r41 import read
from arcana_g47_archive import sha
import verify_campaign as check
import run_r44
from verification_cache import CachedRestartWriter, CachedHistoryStore

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("contract",type=Path);p.add_argument("audit",type=Path);p.add_argument("out",type=Path)
    p.add_argument("--skip-replay",action="store_true")
    x=p.parse_args()
    check.RestartWriter=CachedRestartWriter
    check.HistoryStore=CachedHistoryStore
    report=read(x.root/"result.json")["accepted"][-1]
    kind=report.get("operator_kind","R42_PROJECTED")
    if kind in ("STABLE_GPE_ZERO_INCREMENT_ENDPOINT","STABLE_GPE_ZERO_INCREMENT_NATIVE_EXTENDED"):
        from zero_increment_endpoint import ZeroIncrementProjectedCentennial
        check.ProjectedCentennial=ZeroIncrementProjectedCentennial
        if kind=="STABLE_GPE_ZERO_INCREMENT_NATIVE_EXTENDED":
            run_r44.EXTENDED_LIBRARY=x.contract.parent/"return_extended.so"
            assert sha(run_r44.EXTENDED_LIBRARY)==report["native_extended_binary_sha256"]
    elif kind=="STABLE_GPE_HYBRID_ENDPOINT":
        from hybrid_endpoint import HybridProjectedCentennial
        check.ProjectedCentennial=HybridProjectedCentennial
        run_r44.EXTENDED_LIBRARY=x.contract.parent/"return_extended.so"
        assert sha(run_r44.EXTENDED_LIBRARY)==report["native_extended_binary_sha256"]
    elif kind=="STABLE_GPE_PRECISE_ENDPOINT":
        from precise_endpoint import PreciseProjectedCentennial
        check.ProjectedCentennial=PreciseProjectedCentennial
    elif kind=="STABLE_GPE_GAUSS":
        from stable_midpoint import StableProjectedCentennial
        check.ProjectedCentennial=StableProjectedCentennial
    elif kind!="R42_PROJECTED":
        raise ValueError("unrecognized historical operator")
    check.main(x.root,x.contract,x.audit,x.out,x.skip_replay)
