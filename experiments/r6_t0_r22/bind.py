"""Bind the two committed R21 authorial decisions to exact FAIR evidence."""
import json
from pathlib import Path
import subprocess
import sys
HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/"r6_t0_r12"))
from gravity import checked, digest, load, sealed

AUTH="47cf7d95e3b16c7c5ff497e2c6958a1720f85558"
FILE="experiments/r6_t0_r21/author_ratifications.json"

def git(*args):
    return subprocess.check_output(["git","-C",str(REPO),*args])

def bind(base):
    receipt=REPO/FILE
    if receipt.read_bytes()!=git("show",f"{AUTH}:{FILE}"):
        raise ValueError("Authorial receipt drift")
    auth=load(receipt)
    a,b=(auth["decisions"][key] for key in ("A","B"))
    if (a["authorial_status"],b["authorial_status"])!=("RATIFIED_CANDIDATE_REFERENCE","RATIFIED_CONDITIONAL_MANUFACTURED_QUALIFICATION"):
        raise ValueError("Authorial scope")
    for item in (a["contract"],b["proposal"]):
        rev=f"{item['commit']}:{item['path']}"
        if git("rev-parse",rev).decode().strip()!=item["git_blob"] or git("show",rev)!=(REPO/item["path"]).read_bytes():
            raise ValueError("Contract identity")
    ev=a["evidence"]
    parents={n:next((base/f"ARCANA_R6_T0_R{n}_DELIVERY_NEW01/extracted").iterdir()) for n in (14,20,21)}
    p14=sealed(parents[14],"isotope.json",ev["R14_manifest_sha256"])
    p20=sealed(parents[20],"isotope_reconciliation.json",ev["R20_manifest_sha256"])
    checked(p14,ev["isotope_json_sha256"])
    checked(p20,ev["R20_isotope_reconciliation_sha256"])
    abi=b["ABI_evidence"]
    checked(sealed(parents[20],"aspect_abi_NEW01/build/libarcana_r20_abi.release.so",abi["R20_manifest_sha256"]),abi["coupon_binary_sha256"])
    old=auth["R21_evidence"]
    checked(base/"ARCANA_R6_T0_R21_DELIVERY_NEW01/fresh/r21.tar.zst",old["archive_sha256"])
    if git("rev-parse",f"{auth['baseline_commit']}:experiments/r6_t0_r21/receipt.json").decode().strip()!=old["receipt_git_blob"]:
        raise ValueError("R21 receipt identity")
    checked(parents[21]/"MANIFEST.json",old["manifest_sha256"])
    rows=load(p20)["cases"]
    if len(rows)!=6 or any(c["R13_R19"]["verdict"]!="FAIL" for c in rows):
        raise ValueError("Candidate cohort drift")
    return {"receipt_sha256":digest(receipt),"authority_commit":AUTH,"A":a["authorial_status"],"B":b["authorial_status"],
       "scientific_PASS_inferred":False,"physical_authorized":False,"selected_case":None,"cases":rows,
       "PRE":{"action":"REVIEWED_REPLACEMENT_ONLY","production_W_m3":None,"flux_W_m2":None,
          "accumulation_J":None,"power_W":"owner totals in direct_T0. Require disjoint volumes and a source-to-volume mapping before replacement.",
          "unbound":["initial daughters","disequilibrium","transport","retention","speciation"]}}

if __name__=="__main__":
    with Path(sys.argv[2]).open("x") as stream:
        json.dump(bind(Path(sys.argv[1])),stream,indent=2,allow_nan=False)
