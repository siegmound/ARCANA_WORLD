"""Verify R28 immutable inventories and scoped admission offline."""
import json
from pathlib import Path
import sys

from baseline import HERE,sha,read
from native_history import verify_store


def verify(root, fair=False):
    manifest=read(root/"MANIFEST.json")
    actual={str(f.relative_to(root)):sha(f) for f in root.rglob("*")
            if f.is_file() and f!=root/"MANIFEST.json"}
    assert actual==manifest["files"]
    def report(name):
        return read(root/f"{name}.json")
    a=report("aspect_matrix")
    q=a["qualification"]
    assert a["historical_surface_normalization"]=="FAIL"
    assert all(v["verdict"]=="PASS" and v["owned_cells"]==768 and
               all(n["final"]["aggregate"]<=1e-6 for n in v["Q5_Q7"].values()) for v in q["uniform"].values())
    assert q["AMR"]["1"]["verdict"]=="BLOCKED_AMR_CERTIFICATE_COVERAGE"
    assert all(q["AMR"][r]["native_attempts"]==0 for r in ("2","4","8"))
    e=report("exo_attributed")
    assert e["native_invocations"]==2 and e["exact_control_equivalence"] and e["R27_corrected_segmented"]=="FAIL"
    assert e["causal_attribution"]["native_typed_read_matches_checkpoint"]
    assert e["causal_attribution"]["resumed_wetness_range"]==[0.,0.]
    b=report("component_mass")
    assert b["native_runs"]==0 and len(b["negative_checks"])==6 and b["NEMO_Contract_B"].startswith("BLOCKED")
    assert len(report("atmosphere")["rows"])==len(report("cryosphere")["cases"])==18
    assert all(row["total_u_J"] is None for row in report("atmosphere")["rows"])
    assert report("deep")["core"]["solidus_K"]==3110
    g=report("t0_gate")
    assert len(g["requirements"])==8 and sum(v["status"]=="PASS" for v in g["requirements"].values())==1
    assert g["T0_R_D"]=="CLOSED_1_OF_8" and g["physical_P3"]=="BLOCKED"
    rows=report("history")["branches"]
    assert len(rows)==11 and all(v["query"]=="PASS" and not v["refinement_admitted"] for v in rows.values())
    assert len(report("common_support")["rejections"])==6
    assert report("regression_summary")["total_passed"]==156
    assert report("baseline")["authority_statement"]=="rattifico tutte le proposte"
    if fair:
        verify_store(root/"history-store",rows)
        for row in rows.values():
            assert all(actual[name]==digest for name,digest in row["raw_files"].items())
        inherited=read(root/"parent-R27/history.json")["branches"]
        for row in inherited.values():
            row["cell"]=row["grid"]
            row["owned_cell_count"]=1
        verify_store(root/"history-store",inherited)
    return {"scope":"FAIR" if fair else "reviewed GitHub extract","member_files":len(actual),
            "manifest_sha256":sha(root/"MANIFEST.json"),"scientific_verification":"PASS",
            "raw_history_queries_replayed":fair}


if __name__=="__main__":
    print(json.dumps(verify(Path(sys.argv[1]),"--fair" in sys.argv[2:]),indent=2))
