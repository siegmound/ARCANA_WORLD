"""R43-S writer for a three-mode checkpoint with common commit visibility.

An archive is private until a durable receipt reconciles it with HistoryStore.
An unsealed checkpoint is deliberately unqueryable through this adapter.
"""
from pathlib import Path
import json
import numpy as np
from causal_archive import CausalArchive, durable_install, json_bytes
from codec import digest
from chunks import flatten

MODES = ("nominal", "lower_viscosity", "upper_viscosity")
BLOCK_BYTES = 8 * 1024 * 1024
CODECS = (("raw", 1), ("shuffle", 6), ("xor_shuffle", 6))

class RestartWriter:
    def __init__(self, root, readonly=False, codecs=CODECS):
        self.codecs=tuple(codecs)
        self.root = Path(root)
        self.archive = CausalArchive(self.root / "causal", max_depth=4, readonly=readonly)

    def close(self):
        self.archive.close()

    def marker(self, checkpoint):
        if not checkpoint or Path(checkpoint).name != checkpoint:
            raise ValueError("invalid checkpoint identity")
        return self.root / "committed" / (checkpoint + ".json")

    def committed(self, checkpoint):
        path = self.marker(checkpoint)
        if not path.is_file():
            raise KeyError("checkpoint has no common commit marker")
        result = json.loads(path.read_bytes())
        if digest(json_bytes(result["body"])) != result["sha256"]:
            raise ValueError("checkpoint marker corruption")
        return result["body"]

    def prepare(self, identity, parent, states, envelope, previous=None):
        """Write all full restart arrays, including any new restart state."""
        history, branch, clock = identity
        if set(states) != set(MODES):
            raise ValueError("three rheological modes are required")
        if not {"mesh_sha256", "operator_sha256", "forcing", "event_state", "controller", "authority"} <= set(envelope):
            raise ValueError("incomplete restart envelope")
        previous = previous or {}
        if previous and self.committed(parent)["manifests"] != previous:
            raise ValueError("uncommitted or incompatible parent manifests")
        prepared = {}
        with self.archive.db:
            for mode in MODES:
                state = states[mode]
                if float(state["clock"]) != clock:
                    raise ValueError("branch clock disagreement")
                fields = {}
                old = self.archive.manifest(previous[mode]) if mode in previous else {}
                if old:
                    prior_envelope = json.loads(self.archive.read_field(previous[mode], "restart_envelope").tobytes())
                    if any(prior_envelope[k] != envelope[k] for k in ("mesh_sha256", "operator_sha256")):
                        old = {}
                fields_to_store = dict(flatten(state))
                fields_to_store["restart_envelope"] = np.frombuffer(json_bytes(envelope), dtype=np.uint8)
                for name, value in sorted(fields_to_store.items()):
                    array = np.ascontiguousarray(value) if np.ndim(value) else np.asarray(value)
                    if array.dtype.hasobject:
                        raise TypeError("object field is not portable")
                    raw = memoryview(array.reshape(-1)).cast("B")
                    width = array.dtype.itemsize
                    stride = max(width, BLOCK_BYTES // width * width)
                    prior = old.get(name)
                    compatible = prior is not None and prior["dtype"] == array.dtype.str and prior["shape"] == list(array.shape) and "layout" not in prior
                    blocks = []
                    for i, offset in enumerate(range(0, len(raw), stride)):
                        part = bytes(raw[offset:offset+stride])
                        parent_key = None
                        parent_raw = None
                        if compatible and i < len(prior["chunks"]) and prior["chunks"][i]["bytes"] == len(part) and self.archive.db.execute("select 1 from objects where digest=?",(digest(part),)).fetchone() is None:
                            parent_key = prior["chunks"][i]["sha256"]
                            parent_raw = self.archive.read_block(parent_key)
                        key, _ = self.archive.put(part, width, self.codecs, parent_key, parent_raw)
                        if self.archive.read_block(key) != part:
                            raise ValueError("restart readback bytes differ")
                        blocks.append({"sha256": key, "bytes": len(part)})
                    fields[name] = {"dtype": array.dtype.str, "shape": list(array.shape), "chunks": blocks}
                prepared[mode] = fields
        return prepared

    @staticmethod
    def manifest_keys(prepared):
        return {mode:digest(json_bytes({"schema":"ARCANA_R43S_CAUSAL_MANIFEST_V1","fields":fields})) for mode,fields in prepared.items()}

    def publish(self, identity, checkpoint, parent, prepared):
        history,branch,clock=identity
        if self.marker(checkpoint).exists():
            raise FileExistsError(checkpoint)
        if set(prepared)!=set(MODES):
            raise ValueError("incomplete prepared bundle")
        with self.archive.db:
            references={mode:self.archive.publish((history,branch,mode,str(clock),clock),prepared[mode],checkpoint,parent) for mode in MODES}
        if references!=self.manifest_keys(prepared):
            raise ValueError("prepared manifest identity changed")
        return references

    def stage(self, identity, checkpoint, parent, states, envelope, previous=None):
        prepared=self.prepare(identity,parent,states,envelope,previous)
        return self.publish(identity,checkpoint,parent,prepared)

    def reconcile(self, identity, checkpoint, parent, references, history_store, report):
        """Expose a prepared bundle only after the history record is visible."""
        history, branch, clock = identity
        if set(references) != set(MODES):
            raise ValueError("incomplete mode manifests")
        cp = next((c for c in history_store.checkpoints() if str(c.checkpoint_id)==checkpoint),None)
        if cp is None or str(cp.parent_checkpoint_id) != parent or float(cp.time_key)!=clock or str(cp.history_id)!=history or str(cp.branch_id)!=branch:
            raise ValueError("history reconciliation failed")
        from arcana_worldsim.r6.identity import thaw_json
        expected = thaw_json(cp.restart_compatibility).get("payloads_sha256")
        if expected != references and (report.get("kind") != "EXACT_PARENT_RESTORATION" or expected != report.get("source_manifests")):
            raise ValueError("HistoryStore restart references do not match")
        for mode, key in references.items():
            row = self.archive.query(history,branch,mode,clock)
            if row["manifest"] != key or row["checkpoint"] != checkpoint or row["parent_checkpoint"] != parent:
                raise ValueError("archive reconciliation failed")
            for field in self.archive.manifest(key).values():
                for block in field["chunks"]:
                    if len(self.archive.read_block(block["sha256"])) != block["bytes"]:
                        raise ValueError("restart block length mismatch")
        body = {"schema":"ARCANA_R44_COMMON_COMMIT_V1","history":history,"branch":branch,"clock_s":clock,"checkpoint":checkpoint,"parent_checkpoint":parent,"manifests":references,"report":report}
        durable_install(self.marker(checkpoint),json_bytes({"body":body,"sha256":digest(json_bytes(body))}))
        return body

    def query(self,checkpoint,mode,field,indices=None):
        commit = self.committed(checkpoint)
        key = commit["manifests"][mode]
        row = self.archive.query(commit["history"],commit["branch"],mode,commit["clock_s"])
        if row["checkpoint"]!=checkpoint or row["manifest"]!=key:
            raise ValueError("committed archive disagrees with marker")
        return self.archive.read_field(key,field,indices)
