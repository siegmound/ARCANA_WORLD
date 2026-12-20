# ARCANA R46-H · Offline causal history

This experiment works on the accepted global R44 history only. No campaign runner is called. No result or history entry is written under any previous campaign. The final time is 1047434469304.6006 s. Original FAIR, raw hashes, inherited negative evidence and R44 controls retain authority.

## Reproduction on the custodial host

Use the scientific checkout with its inherited experiments and the receipt-pinned local restorations. Use a fresh, empty scratch root below the campaign budget. Commands assume Bash, the original Miniforge ABI and the CPU set on the qualification host. Set W and F to absolute paths. BLAS is single-threaded. Run commands with Python assertions enabled. Use a fresh R46-H scratch area and monitor the aggregate 500 GB campaign and RAM caps. Each command is capped at four hours. Stop on timeout. Never relaunch a timed-out chain in segments.

```bash
source ../ARCANA_R6_T0_R43S_DELIVERY_NEW01/work/environment.sh
export E=experiments/r6_t0_r46h
export F=$(realpath ../ARCANA_R6_T0_R44_DELIVERY_NEW01/fair-fresh-restore/*)
export PYTHONPATH=$PWD/$E:$PWD/experiments/r6_t0_r45c:$PWD/experiments/r6_t0_r44:$PYTHONPATH
```

For normal use see RESTORE.md. Historical cleanup plans in the private archive are receipts only. Never reapply them. The discovery and quarantine programs are historical audit code with destructive operations guarded by exact plans and prior isolation. The regression launcher depends on the R34 job list. A first isolation uncovered this dependency and rolled back. Preserve the recovery map for old work paths.

## Qualification sequence

The following stages describe the recorded campaign. They are separate research workloads. W in an isolated reproduction receives the restored private inputs, including the freeze, resources, oracle, isolated PASS and controller records. To regenerate selected outputs use a fresh directory, copying just the prerequisites from the verified FAIR. The replay supervisor requires live sampling from monitor.py redirected to W/resources.jsonl. Do not copy stale samples. For full-chain comparisons use the archived replay_window.py identity and the same CPU allocation.

```bash
timeout 14400 python -m pytest -q -p no:cacheprovider "$E/test_history.py"
timeout 14400 bash "$E/check.sh" final
timeout 14400 python "$E/oracle.py"
timeout 14400 python "$E/freeze.py"
timeout 14400 python "$E/catalog_hch.py"
timeout 14400 python "$E/bench_codec.py"
timeout 14400 python "$E/materialize.py"
timeout 14400 python "$E/optimizer.py" closure
timeout 14400 python "$E/querybench.py"
timeout 14400 python "$E/provider_hch.py"
timeout 14400 python "$E/comparator.py"
timeout 14400 python "$E/parity.py"
timeout 14400 python "$E/export_pivots.py"
timeout 14400 python "$E/replay_window.py" launch raw 0 43 raw 0
timeout 14400 python "$E/replay_window.py" launch numeric 0 43 numeric 24
```

The two replay launches overlapped on disjoint CPUs. The matched cold launches use indices −1, 0, 3, 24 and 42, each with its immediate successor and tag control followed by the index. The −1 launch is the transferred R42 state. The offline query benchmark uses the separate sparse_query.py path with an extracted numeric pivot and the immutable event segment. The full packs are regenerable QA scratch. All 44 frame manifests and block dependency costs are measured before release. Only the nine numerical pivots are in the private package. R45-C Morton ordering and the one-hop reference policy remain preferable to the tested native-order XOR chain.

## Formats

HCH1 identifies mesh, schema, field name, unit, shape, dtype and bytes. Frames publish three modes together under a SQLite transaction. Block references are sealed with length, depth, width, parent and compressed digest. The maximum chunk is 4 MiB and decode traverses at most eight parent edges. The test service uses one 640 MB process-local LRU with no authority. The retained pivots use the R45-C SQLite schema and common marker with 8 MiB blocks. Both are numeric only. A complete raw copy remains local. The log is a sealed append-only segment with ordered JSON records, big-endian size and CRC32, record SHA256, predecessor hash and final marker. All schedule and controller data remain tied to the raw manifest. The segment records an inherited eligibility crossing at the R42 boundary.

The DP uses standalone closure costs. MILP recomputes the reachable union with one binary per equal dependency mask and one flow path. Exactness concerns the measured sizes plus a conservative fixed metadata allowance. Soft SLA scenarios do not modify the execution cap. The reserved event pivots cover entry, operator changes, pair-policy transition, geometry exceptions and terminal restart. Eligibility crossings alone are not new physical ruptures.
