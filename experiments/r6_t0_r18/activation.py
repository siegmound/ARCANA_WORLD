"""Resolve the ratified G49-E authority on a specific archived operator."""
import json
import re
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "r6_t0_r12"))
from gravity import checked, load, sealed

RATIFICATION = "e5902c68a6053f941cf7dfaf76e3e915275407f5d16dc772022d6321d0a5f03c"
HEAD = "f949ad234615c2a264ca715b1f8dad9ed8fc7cec"
RAT = HERE.parent / "r6_t0_r17/g49_e_author_ratification.json"


def binding(r16):
    checked(RAT, RATIFICATION)
    bank = load(RAT)
    proof = bank["scientific_evidence"]
    proposal_file = REPO / bank["proposal"]["path"]
    proposal_id = checked(proposal_file, bank["proposal"]["sha256"])
    proposal = load(proposal_file)
    certificate = sealed(r16, proof["certificate_path_in_bundle"], proof["manifest_sha256"])
    checked(certificate, proof["certificate_sha256"])
    report = load(certificate)
    scope = bank["scope"]
    if (bank["decision"] != "RATIFY_AND_ACTIVATE_G49_E_SCOPED_NUMERICAL_EQUIVALENCE"
            or bank["authorial_status"] != "RATIFIED_ACTIVE_FOR_CERTIFIED_SCOPE"
            or proposal["applied_to_gate"] or proposal["status"] != "PROPOSED_INACTIVE"
            or report["equivalence_review_status"] != proof["verdict_as_archived"]
            or report["equivalence_review_status"] != "PASS_EVIDENCE_ONLY"
            or report["proposal_sha256"] != proposal_id or report["active"]
            or report["shared_with_S5"] != scope["shared_discretization_components"]
            or report["historical_S5"] != {"verdict":"FAIL","threshold":proposal["historical"]["threshold"]}
            or scope["cells"] != proposal["coverage"]["manufactured_cells"]
            or scope["MPI_ranks"] != proposal["coverage"]["ranks"]
            or scope["quadrature_orders"] != proposal["quadrature"]["independent_orders"]):
        raise ValueError("G49_E_AUTHORITY_JOIN")
    operators = {}
    for cells in scope["cells"]:
        row = report["meshes"][str(cells)]
        if (sorted(map(int, row["coverage"])) != scope["quadrature_orders"]
                or any(result["verdict"] != "PASS" for result in row["coverage"].values())):
            raise ValueError("G49_E_QUADRATURE_SCOPE")
        if [item["rank"] for item in row["ranks"]] != scope["MPI_ranks"]:
            raise ValueError("G49_E_RANK_SCOPE")
        operators[str(cells)] = {}
        for case in row["ranks"]:
            if case["rank_operator_identity"] != "PASS":
                raise ValueError("G49_E_RANK_OPERATOR_IDENTITY")
            operators[str(cells)][str(case["rank"])] = case["A_RHS_sha256"]
    return dict(authority="RATIFIED_ACTIVE_FOR_CERTIFIED_SCOPE", ratification_sha256=RATIFICATION,
                baseline=HEAD, proposal_sha256=proposal_id, R16_manifest=proof["manifest_sha256"],
                certificate_sha256=proof["certificate_sha256"], scope=scope, operators=operators,
                historical_S5=bank["historical_S5"], separate_gates=bank["separate_gates"],
                archived_verdict=proof["verdict_as_archived"], quadrature_or_repeat_solves=0)


def authorize(r16, *, cells, rank, orders, operator_sha256):
    authority = binding(r16)
    if (not isinstance(operator_sha256,str) or not re.fullmatch(r"[a-f0-9]{64}",operator_sha256)
            or tuple(orders) != tuple(authority["scope"]["quadrature_orders"]) or
            authority["operators"].get(str(cells), {}).get(str(rank)) != operator_sha256):
        raise ValueError("G49_E_REQUEST_OUTSIDE_CERTIFIED_SCOPE")
    return authority


if __name__ == "__main__":
    r16, out = map(Path, sys.argv[1:])
    with out.open("x") as stream:
        json.dump(binding(r16), stream, indent=2)
        stream.write("\n")
