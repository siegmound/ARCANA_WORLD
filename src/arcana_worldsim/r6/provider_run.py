"""Bounded provider execution and atomic evidence publication on the R6 core."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import inspect
import json
import math
import marshal
import os
from pathlib import Path
import secrets
import signal
import subprocess
from types import MappingProxyType
from typing import Any, Callable, Mapping, Sequence

from .identity import BranchId, HistoryId, content_hash, freeze_json, thaw_json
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
class ParentRequirement:
    provider: str
    product: str
    semantics: str
    units: Mapping[str, str]
    spatial: SpatialSupport
    mask: tuple[str, ...]
    owners: tuple[str, ...]
    authority: AuthorityClass = AuthorityClass.FIXTURE_ONLY

    def __post_init__(self) -> None:
        object.__setattr__(self, "units", MappingProxyType(dict(self.units)))


@dataclass(frozen=True, slots=True)
class SupervisorBudget:
    aggregate_pss_bytes: int
    host_available_floor_bytes: int
    sample_interval_s: float = .1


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
    parent_requirements: tuple[ParentRequirement, ...] = ()
    scientific_configuration: Mapping[str, Any] | None = None
    seed: int | None = None
    supervisor_budget: SupervisorBudget | None = None

    def __post_init__(self) -> None:
        for key in ("units", "artifacts"):
            object.__setattr__(self, key, MappingProxyType(dict(getattr(self, key))))
        object.__setattr__(self, "scientific_configuration", freeze_json(dict(self.scientific_configuration or {})))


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
        if spec.seed is not None and (isinstance(spec.seed, bool) or not isinstance(spec.seed, int)):
            raise ValueError("PROVIDER_SEED")
        if not (0 < spec.seconds <= 3600 and 0 < spec.max_output_bytes <= 100000000):
            raise ValueError("PROVIDER_BUDGET")
        if not {"runtime", "dataset", "contract", "adapter"} <= spec.artifacts.keys():
            raise ValueError("PROVIDER_MISSING_IDENTITY")
        if row.data_cache_sha256 is not None and row.data_cache_sha256 != spec.artifacts["dataset"].sha256:
            raise ValueError("PROVIDER_DATASET_BINDING")
        for value in spec.artifacts.values():
            value.verify()
        if len(spec.parent_state_ids) != len(spec.parent_requirements):
            raise ValueError("PROVIDER_PARENT_CONTRACT_REQUIRED")
        parents = [self._parent(spec, parent, requirement)
                   for parent, requirement in zip(spec.parent_state_ids, spec.parent_requirements, strict=True)]
        budget = spec.supervisor_budget
        if budget is not None and (budget.aggregate_pss_bytes <= 0 or budget.host_available_floor_bytes <= 0
                or not 0 < budget.sample_interval_s <= spec.seconds or
                not {"supervisor", "supervisor_runtime"} <= spec.artifacts.keys()):
            raise ValueError("PROVIDER_SUPERVISOR_CONTRACT")
        return dict(provider=row.to_dict(), consumer=spec.consumer, epoch=spec.epoch,
                    time=spec.time.to_dict(), available_at=spec.available_at,
                    spatial=spec.spatial.to_dict(), mask=list(spec.mask), owners=list(spec.owners), units=dict(spec.units),
                    parents=parents, budget=[spec.seconds, spec.max_output_bytes],
                    supervisor_budget=None if budget is None else [budget.aggregate_pss_bytes,
                         budget.host_available_floor_bytes, budget.sample_interval_s],
                    configuration=thaw_json(spec.scientific_configuration), seed=spec.seed, artifacts={k:v.sha256 for k,v in spec.artifacts.items()})

    def _parent(self, spec: RunSpec, parent: str, required: ParentRequirement) -> dict[str, Any]:
        state = self.store.read_state(parent)
        if state.history_id != self.history or state.branch_id != self.branch or state.time_support != spec.time:
            raise ValueError("PROVIDER_PARENT_SCOPE")
        if (state.domain != required.product or state.authority_class != required.authority or
                state.spatial_support != required.spatial or
                tuple(state.applicability.get("mask", ())) != required.mask or
                (state.applicability.get("owners") and tuple(state.applicability["owners"]) != required.owners)):
            raise ValueError("PROVIDER_PARENT_SUPPORT_OR_AUTHORITY")
        if len(state.provenance_ids) != 1:
            raise ValueError("PROVIDER_PARENT_LINEAGE")
        provenance = self.store.read_provenance(state.provenance_ids[0])
        attributes = provenance.get("attributes", {})
        binding = attributes.get("binding", {})
        provider = binding.get("provider", {})
        available_at = binding.get("available_at")
        if (provider.get("provider_id") != required.provider or provider.get("product_id") != required.product
                or provider.get("semantics") != required.semantics or binding.get("units") != dict(required.units)
                or binding.get("epoch") != spec.epoch or binding.get("owners") != list(required.owners)
                or not isinstance(available_at, (float, int)) or available_at > spec.as_of):
            raise ValueError("PROVIDER_PARENT_SEMANTICS")
        if (not isinstance(state.value, Mapping) or
                attributes.get("payload_sha256") != content_hash(thaw_json(state.value.get("variables"))) or
                state.applicability.get("provider_cache_key") != content_hash(binding)):
            raise ValueError("PROVIDER_PARENT_LINEAGE")
        return {"state_id": parent, "provenance_id": state.provenance_ids[0],
                "required_provider": required.provider, "required_product": required.product,
                "authority": required.authority.value, "semantics": required.semantics}

    @staticmethod
    def _supervised(spec: RunSpec, workdir: Path, argv: Sequence[str], env: Mapping[str, str]) -> None:
        budget = spec.supervisor_budget
        config = workdir / "supervisor-input.json"
        config.write_text(json.dumps(dict(case=str(workdir), tag=secrets.token_hex(32), argv=list(argv),
             environment=dict(env), timeout_s=spec.seconds,
             aggregate_pss_abort_bytes=budget.aggregate_pss_bytes,
             host_available_floor_bytes=budget.host_available_floor_bytes,
             sample_interval_s=budget.sample_interval_s), sort_keys=True))
        with (workdir / "supervisor.log").open("xb") as log:
            subprocess.run([str(spec.artifacts["supervisor_runtime"].path),
                            str(spec.artifacts["supervisor"].path), "--run", str(config)],
                           cwd=workdir, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                           env={"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"}, check=True)
        outcome = json.loads((workdir / "RUN_EXIT.json").read_text())
        if outcome["timeout"]:
            raise subprocess.TimeoutExpired(argv, spec.seconds)
        if outcome["exit_code"] != 0 or outcome["remaining"]:
            raise ValueError(f"PROVIDER_SUPERVISOR_EXIT:{outcome['exit_code']}:{outcome['resource_abort']}")

    def execute(self, spec: RunSpec, workdir: Path, command: Callable[[Path], Sequence[str]],
                validate: Callable[[Any], Mapping[str, Any]], *, env: Mapping[str, str]) -> dict[str, Any]:
        """Execute an isolated adapter with a deadline and publish one validated state."""
        workdir = workdir.resolve()
        output = workdir / "result.json"
        argv = tuple(map(str, command(output)))
        declared_env = dict(env)
        if "ARCANA_PROVIDER_SEED" in declared_env:
            raise ValueError("PROVIDER_RESERVED_SEED")
        if spec.seed is not None:
            declared_env["ARCANA_PROVIDER_SEED"] = str(spec.seed)
        if set(declared_env) & {"ARCANA_HPC_JOB", "HOME", "TMPDIR", "XDG_CACHE_HOME", "XDG_CONFIG_HOME"}:
            # The historical adapter supplied HOME. Override it using private storage.
            declared_env.pop("HOME", None)
            if set(declared_env) & {"ARCANA_HPC_JOB", "TMPDIR", "XDG_CACHE_HOME", "XDG_CONFIG_HOME"}:
                raise ValueError("PROVIDER_RESERVED_ENVIRONMENT")
        validator_path = Path(inspect.getfile(validate)).resolve()
        with validator_path.open("rb") as stream:
            validator_sha = hashlib.file_digest(stream, "sha256").hexdigest()
        declared_validator = spec.artifacts.get("validator")
        if declared_validator is not None and (declared_validator.path.resolve() != validator_path or
                                                declared_validator.sha256 != validator_sha):
            raise ValueError("PROVIDER_VALIDATOR_IDENTITY")
        with self.store.read_view() as view:
            identity = self._preflight(spec)
            # Preserve the exact effective strings in the cache hash while keeping
            # machine-local paths and environment values out of persistent identities.
            normalized_argv = [arg.replace(str(output), "{RESULT_FILE}") for arg in argv]
            identity.update(argv_sha256=content_hash(normalized_argv),
                            environment_sha256=content_hash(declared_env),
                            environment_keys=sorted(declared_env),
                            validator={"module_file_sha256": validator_sha,
                                "entry_point": validate.__qualname__, "line": validate.__code__.co_firstlineno,
                                "bytecode_sha256": hashlib.sha256(marshal.dumps(validate.__code__)).hexdigest()})
            cache_key = content_hash(identity)
            snapshot = view.view_id
            for state in self.store.find_states(history_id=self.history, branch_id=self.branch, domain=spec.product):
                if state.applicability.get("provider_cache_key")==cache_key:
                    return dict(state_id=str(state.state_id),cache_key=cache_key,cache_hit=True,
                                provenance_id=state.provenance_ids[0])
        workdir.mkdir(mode=0o700)
        private_env = {**declared_env, "HOME": str(workdir), "TMPDIR": str(workdir),
                       "XDG_CACHE_HOME": str(workdir / ".cache"),
                       "XDG_CONFIG_HOME": str(workdir / ".config")}
        if spec.supervisor_budget is not None:
            self._supervised(spec, workdir, argv, private_env)
        else:
            with (workdir/"adapter.log").open("xb") as log:
                process = subprocess.Popen(argv, cwd=workdir, env=private_env,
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
