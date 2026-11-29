"""Authority validation for candidate T0 states. The historical proposal is immutable."""
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "r6_t0_r6/t0_r_d_gate.json"
CONTRACT = HERE / "contract.json"
RATIFICATION = HERE / "author_ratification.json"
TRUST = HERE / "authorities.json"

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def state_digest(payload):
    data = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(data.encode()).hexdigest()


def load(path):
    return json.loads(path.read_text())

def valid_number(x):
    return type(x) in (float, int) and math.isfinite(x)

def within(point, domain):
    if not isinstance(point, dict) or not isinstance(domain, dict):
        return False
    for key in ("p_pa", "t_k"):
        limits = domain.get(key)
        value = point.get(key)
        if (not isinstance(limits, list) or len(limits) != 2
                or not all(map(valid_number, limits)) or not valid_number(value)
                or limits[0] > value or value > limits[1]):
            return False
    return (isinstance(domain.get("composition_ids"), list)
            and isinstance(point.get("composition_id"), str)
            and point["composition_id"] in domain["composition_ids"])

def ratified():
    rat = load(RATIFICATION)
    return (rat["gate_path"] == "experiments/r6_t0_r6/t0_r_d_gate.json"
            and rat["baseline"] == load(CONTRACT)["baseline"]
            and rat["gate_sha256"] == digest(ORIGINAL)
            and rat["decision"] == "APPROVED_CANDIDATE_CONTRACT"
            and rat["scientific_admission"] is False)

REQUIRED = {
    "T0-R": tuple(load(ORIGINAL)["radial_required"]),
    "T0-M": ("GEOMETRY_AND_D12", "ADMITTED_3D_PTX_DENSITY", "P2_RHEOLOGY_BOUNDARY",
             "NATIVE_AMR_CONSISTENCY", "NATIVE_RESTART_AND_BALANCE"),
    "T0-C": ("ADMITTED_THERMOCHEMICAL_STATE", "ADMITTED_MECHANICAL_STATE",
             "COMMON_SUPPORT_INTERFACE", "ELEMENT_AND_ENTHALPY_TERMS_CLOSED",
             "P3_CAUSAL_ARCHIVE", "CHECKPOINT_REPLAY_AUTHORITY"),
}

def checked_file(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError("PAYLOAD_PATH")
    return path

def verify_certificate(root, record, gate, state, points):
    path = checked_file(root, record["path"])
    if digest(path) != record["sha256"]:
        raise ValueError("CERTIFICATE_SHA")
    doc = load(path)
    for key, expected in (("gate", gate), ("status", "PASS"),
                          ("state_id", state["state_id"]), ("support_id", state["support_id"]),
                          ("contract_sha256", state["contract_sha256"])):
        if doc.get(key) != expected:
            raise ValueError("CERTIFICATE_" + key.upper())
    manifest = checked_file(root, doc["manifest"])
    if digest(manifest) != doc["manifest_sha256"]:
        raise ValueError("MANIFEST_SHA")
    files = load(manifest)["files"]
    members = {p.relative_to(manifest.parent).as_posix() for p in manifest.parent.rglob("*")
               if p.is_file() and p != manifest}
    if not files or set(files) != members or not all(
            digest(checked_file(manifest.parent, name)) == sha for name, sha in files.items()):
        raise ValueError("MANIFEST_INVENTORY")
    inputs = doc["dependencies"]
    if not isinstance(inputs, dict) or any(state["dependencies"].get(k) != v for k, v in inputs.items()):
        raise ValueError("DEPENDENCIES")
    if not points or not all(within(p, doc["domain"]) for p in points):
        raise ValueError("STATE_DOMAIN")
    return doc

def preflight(product, root, state, points):
    trust = load(TRUST)
    expected = digest(ORIGINAL if product == "T0-R" else CONTRACT)
    if (state.get("contract_sha256") != expected or not state.get("state_id")
            or not state.get("support_id") or not isinstance(state.get("dependencies"), dict)):
        return dict(product=product, preflight_pass=False, blockers={"STATE": "IDENTITY"})
    blockers = {}
    payload = state.get("payload")
    try:
        identity_ok = (isinstance(payload, dict) and state_digest(payload) == state["state_id"]
                       and payload.get("support_id") == state["support_id"]
                       and payload.get("dependencies") == state["dependencies"])
    except (ValueError, TypeError):
        identity_ok = False
    if not identity_ok:
        blockers["STATE_PAYLOAD"] = "MISSING_OR_MISMATCHED_STATE_DIGEST"
    for gate in REQUIRED[product]:
        if gate == "AUTHOR_APPROVAL":
            if not ratified():
                blockers[gate] = "RATIFICATION"
            continue
        try:
            verify_certificate(root, trust[product][gate], gate, state, points)
        except KeyError:
            blockers[gate] = "MISSING_AUTHORITY"
        except (TypeError, ValueError, OSError) as exc:
            blockers[gate] = str(exc)
    return dict(product=product, preflight_pass=not blockers, blockers=blockers)
