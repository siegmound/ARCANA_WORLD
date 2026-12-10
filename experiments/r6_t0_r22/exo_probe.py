"""Compare the first unresolved post-restart timestep using the R21 driver."""
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r21"))
from exo_continue import step,sha
from exo_audit import compare,restart,scalar

def main(e,r20,r21):
    budget=json.loads((HERE/"exo_probe_contract.json").read_text())
    root=r20/"exo_native_NEW01/MOST_EXP_crashed"
    exe=r20/"private_runtime/exoplasim-3.4.2/exoplasim/plasim/run/most_plasim_t21_l10_p1.x"
    settings=json.loads((HERE.parent/"r6_t0_r21/exo_contract.json").read_text())
    manifest_path=r21/"MANIFEST.json"
    if sha(manifest_path)!="839eb515271145be5f61bee335bc23291ab78903ca36905062455d813a07d64a":
        raise ValueError("R21 manifest")
    manifest=json.loads(manifest_path.read_text())["files"]
    split="exo_continue/split_a/model/plasim_status"
    a=root/"MOST_REST.00000";b=r21/split
    if (sha(exe),sha(a),sha(b))!=(settings["exe_sha256"],settings["parent_checkpoint_sha256"],manifest[split]):
        raise ValueError("Probe parent or runtime drift")
    out=e/"exo_probe"
    out.mkdir()
    for name,p,count in (("continuation_161",a,161),("resumed_1",b,1)):
        status=step(out/name,root,p,exe,count,budget)
        if status["exit_code"] or status["remaining"]:
            raise ValueError("ExoPlaSim diagnostic invocation failed")
    ref,res=[restart(out/name/"model/plasim_status") for name in ("continuation_161","resumed_1")]
    assert scalar(ref,"nstep")==scalar(res,"nstep")==23201
    rows=compare(ref,res,budget["threshold"],1e-14)
    body={"clock":23201,"first_post_split_step":True,"parity":"PASS" if all(v["pass"] for v in rows.values()) else "FAIL",
          "records":rows,"R21_FAIL_retained":True,"arb_segment_governed":False}
    (out/"report.json").write_text(json.dumps(body,indent=2,allow_nan=False))
if __name__=="__main__":
    main(*(Path(x).resolve() for x in sys.argv[1:]))
