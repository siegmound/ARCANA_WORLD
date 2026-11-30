"""Bounded provider execution and atomic evidence publication on the R6 core."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import math
import os
from pathlib import Path
import signal
import subprocess
from types import MappingProxyType
from typing import Any, Callable, Mapping, Sequence

from .identity import BranchId, HistoryId, content_hash
from .provenance import ProvenanceRecord
from .registry import ProviderRegistry
from .state import AuthorityClass, DomainStateEnvelope, SpatialSupport, SupportClass, TimeSupport
from .store import HistoryStore


@dataclass(frozen=True, slots=True)
class Artifact:
    path: Path
    sha256: str

    def verify(self) -> None:
        with self.path.open("rb") as handle:
            if hashlib.file_digest(handle, "sha256").hexdigest() != self.sha256:
                raise ValueError("PROVIDER_ARTIFACT_IDENTITY")


@dataclass(frozen=True, slots=True)
class RunSpec:
    provider: str
    product: str
    consumer: str
    time: TimeSupport
    epoch: str
    available_at: float
    as_of: float
    spatial: SpatialSupport
    mask: tuple[str, ...]
    owners: tuple[str, ...]
    units: Mapping[str, str]
    artifacts: Mapping[str, Artifact]
    seconds: float
    max_output_bytes: int
    parent_state_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        for key in ("units", "artifacts"):
            object.__setattr__(self, key, MappingProxyType(dict(getattr(self, key))))


class ExperimentalProviderRun:
    """Stage adapter output, validate it, then publish through HistoryStore."""

    def __init__(self, registry: ProviderRegistry, store: HistoryStore, campaign: str):
        self.registry = registry
        self.store = store
        self.history = str(HistoryId.from_payload({"evidence_campaign": campaign}))
        self.branch = str(BranchId.from_payload({"history": self.history, "scope": "experimental"}))

    def _preflight(self, spec: RunSpec) -> dict[str, Any]:
        row = self.registry.get(spec.provider, spec.product)
        if spec.consumer not in row.applicability.get("consumers", ()):
            raise ValueError("PROVIDER_CONSUMER")
        if spec.epoch not in row.applicability.get("epochs", ()) or (spec.spatial.grid_id, spec.spatial.native_resolution) != (row.native_grid, row.native_resolution):
            raise ValueError("PROVIDER_EPOCH_OR_GRID")
        if not all(math.isfinite(x) for x in (spec.available_at, spec.as_of)) or spec.available_at > spec.as_of:
            raise ValueError("CAUSAL_LOOKAHEAD")
        n = len(spec.spatial.cell_ids)
        if (not n or not spec.spatial.native_resolution or len(spec.mask) != n or len(spec.owners) != n or
                not all(spec.owners) or set(spec.mask) - {"KNOWN", "UNKNOWN"}):
            raise ValueError("PROVIDER_SUPPORT")
        if dict(spec.units) != {key: val["units"] for key, val in row.variables.items()}:
            raise ValueError("PROVIDER_UNITS")
        if not (0 < spec.seconds <= 3600 and 0 < spec.max_output_bytes <= 100000000):
            raise ValueError("PROVIDER_BUDGET")
        if not {"runtime", "dataset", "contract", "adapter"} <= spec.artifacts.keys():
            raise ValueError("PROVIDER_MISSING_IDENTITY")
        if row.data_cache_sha256 is not None and row.data_cache_sha256 != spec.artifacts["dataset"].sha256:
            raise ValueError("PROVIDER_DATASET_BINDING")
        for value in spec.artifacts.values():
            value.verify()
        for parent in spec.parent_state_ids:
            state = self.store.read_state(parent)
            if state.history_id != self.history or state.branch_id != self.branch or state.time_support != spec.time:
                raise ValueError("PROVIDER_PARENT_SCOPE")
        return dict(provider=row.to_dict(), consumer=spec.consumer, epoch=spec.epoch,
                    time=spec.time.to_dict(), available_at=spec.available_at,
                    spatial=spec.spatial.to_dict(), mask=list(spec.mask), owners=list(spec.owners), units=dict(spec.units),
                    parents=list(spec.parent_state_ids), budget=[spec.seconds, spec.max_output_bytes], artifacts={k:v.sha256 for k,v in spec.artifacts.items()})

    def execute(self, spec: RunSpec, workdir: Path, command: Callable[[Path], Sequence[str]],
                validate: Callable[[Any], Mapping[str, Any]], *, env: Mapping[str, str]) -> dict[str, Any]:
        """Execute an isolated adapter with a deadline and publish one validated state."""
        with self.store.read_view() as view:
            identity = self._preflight(spec)
            cache_key = content_hash(identity)
            snapshot = view.view_id
            for state in self.store.find_states(history_id=self.history, branch_id=self.branch, domain=spec.product):
                if state.applicability.get("provider_cache_key")==cache_key:
                    return dict(state_id=str(state.state_id),cache_key=cache_key,cache_hit=True,
                                provenance_id=state.provenance_ids[0])
        workdir = workdir.resolve()
        workdir.mkdir(mode=0o700)
        output = workdir/"result.json"
        private_env = {**env, "HOME": str(workdir), "TMPDIR": str(workdir),
                       "XDG_CACHE_HOME": str(workdir / ".cache"),
                       "XDG_CONFIG_HOME": str(workdir / ".config")}
        with (workdir/"adapter.log").open("xb") as log:
            process = subprocess.Popen(command(output), cwd=workdir, env=private_env,
                           stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
            try:
                status = process.wait(timeout=spec.seconds)
            except BaseException:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
                raise
        if status:
            raise ValueError(f"PROVIDER_EXIT:{status}")
        if output.is_symlink() or not output.is_file() or output.stat().st_size > spec.max_output_bytes:
            raise ValueError("PROVIDER_OUTPUT_BUDGET_OR_FILE")
        for item in spec.artifacts.values():
            item.verify()
        raw = output.read_bytes()
        raw_sha = hashlib.sha256(raw).hexdigest()
        payload = dict(validate(json.loads(raw)))
        if set(payload) != set(spec.units):
            raise ValueError("PROVIDER_OUTPUT_FIELDS")
        for column in payload.values():
            if not isinstance(column, list) or len(column)!=len(spec.mask) or any(
                (value is None) != (mask=="UNKNOWN") for value,mask in zip(column,spec.mask,strict=True)
            ):
                raise ValueError("PROVIDER_OUTPUT_MASK")
        payload_sha = content_hash(payload)
        provenance = ProvenanceRecord.create(activity="R6_EXPERIMENTAL_PROVIDER_RUN",
                    input_refs=tuple(v.sha256 for v in spec.artifacts.values()),
                    source_refs=(spec.provider,spec.product), attributes=dict(binding=identity,payload_sha256=payload_sha, raw_sha256=raw_sha,
                    budget_seconds=spec.seconds,output_limit_bytes=spec.max_output_bytes))
        fully_unknown = all(x=="UNKNOWN" for x in spec.mask)
        state = DomainStateEnvelope.create(history_id=self.history,branch_id=self.branch,domain=spec.product,
                    time_support=spec.time,spatial_support=spec.spatial,
                    support_class=SupportClass.UNKNOWN if fully_unknown else SupportClass.FIXTURE_ONLY,
                    authority_class=AuthorityClass.NONE if fully_unknown else AuthorityClass.FIXTURE_ONLY,
                    value=None if fully_unknown else {"variables":payload},
                    uncertainty={"physical_authority":"UNKNOWN"},provenance_ids=(str(provenance.record_id),),
                    parent_state_ids=spec.parent_state_ids,
                    applicability={"canonical": False, "provider_cache_key": cache_key, "mask": list(spec.mask),
                                   "owners": list(spec.owners)},
                    model_derived=True)
        self.store.append_transaction([provenance,state],expected_parent_view_id=snapshot)
        return dict(state_id=str(state.state_id),cache_key=cache_key,cache_hit=False,
                    provenance_id=str(provenance.record_id),payload_sha256=payload_sha)
