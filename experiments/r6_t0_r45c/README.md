# R45-C custody and reversible storage

Start from the R44 closure worktree. The older ledger README opens with R15. The R44 receipt and exact scientific snapshot govern the stopped state. Run on the FAIR host from the repository root with a **new output directory** on the same filesystem.

    source ../ARCANA_R6_T0_R43S_DELIVERY_NEW01/work/environment.sh
    export E=experiments/r6_t0_r45c
    export PYTHONPATH=$PWD/experiments/r6_t0_r44:$PYTHONPATH
    export F=$(realpath ../ARCANA_R6_T0_R44_DELIVERY_NEW01/fair-fresh-restore/R6_T0_P1R44_20261218_NEW01)
    export W=$(mktemp -d ../r45c-check.XXXXXXXX)
    export W=$(realpath "$W")
    timeout 14400 python "$E/scope.py"
    timeout 14400 python "$E/custody.py" current
    timeout 14400 bash "$E/check.sh" restored
    timeout 900 python "$E/view.py"

The last check requires free local ports 4180 and 4182. It starts only its own loopback children, compares archived R40, R41 and R42 frames for all modes, and closes those children. Neither Viewer is assigned a new R44 graphical qualification. The separate R44 provider owns the 44 newer anchors. Disable bytecode generation as set in environment.sh. The replay uses the exact admitted final duration and two half steps, without publishing any new state.

## Custody

The one-time preflight used the additional argument verify to custody.py and ran review.py while the disposable copies existed. Repeating those checks after cleanup requires first rebuilding the disposable copies in the local plan. The post-cleanup inventory is the reference for normal operation. Match receipts in experiments to archive SHA256 before restoring. Use the per-directory recovery commands in the private FAIR plan only on absent destinations. The raw archives each have a separate extracted working restore on the same device. There is no claim of independent media redundancy.

The objects in ARCANA_WORLD_EVIDENCE include shared Git metadata. The R44 worktree depends on an alternate object database in ARCANA_WORLD. Linked worktrees, referenced historical scripts, old verification clones containing Git/LFS metadata, licenses, accepted and failed runs, executable dependencies and original receipts are retained. The R44 verification cache lives in process memory. No 6 GB disk cache was inferred. The source digests in the R44 public inventory refer to scientific commit 541a281d. The closure changed RESTORE.md and receipt.json in addition to the ledger. Verify those two against their historical revision.

Do not run either production runner. Preserve D-024, D-025, the original 210 Ma T0, P1-B, Init B, P2, P3 and A_FULL_MANTLE_ADAPTIVE as independent scope and admission decisions. Any future evolution requires a new authorization, current operator and event contracts, and the actual final restart. Storage scenarios grant no physical execution rights.

## Reproduce the storage pilots

Use a fresh scratch directory W with the environment above, on the host retaining the R44 parents. Check free space and aggregate campaign limits first. The historical source code lives under experiments/r6_t0_r40_continuation through experiments/r6_t0_r44. The R45-C files do not replace their writers.

    export PYTHONPATH=$PWD/$E:$PYTHONPATH
    timeout 14400 python -m pytest -q -p no:cacheprovider "$E/test_pack.py"
    timeout 14400 python "$E/bench.py"
    timeout 14400 python "$E/analyze.py"
    timeout 14400 python "$E/geometry.py"
    timeout 14400 python "$E/fields.py"
    timeout 14400 python "$E/schedule.py"
    timeout 14400 python "$E/migrate.py"
    mkdir "$W/heldout41"
    W="$W/heldout41" timeout 14400 python -c "from migrate import *;migrate(W/'msrs_v2',(41,))"
    timeout 14400 python "$E/compare.py"
    timeout 14400 python "$E/columns.py"
    timeout 14400 python "$E/value_tier.py"
    timeout 14400 python "$E/numeric.py"
    timeout 14400 bash "$E/replays.sh"
    timeout 14400 python "$E/replay.py" "$W/numerical" 42 "$W/numerical-replay.json"

The FAIR measurement set includes resources.jsonl and post_cleanup.json. Use those original measurements in W when recomputing metrics.py and budget.py. Measured wall rates and compressed model metadata can differ across executions. Replays use the exact two half-step clock operations. The two-wave replay script uses physical CPU sets for portability on this host. During qualification, pair 3 was already running when pair 0 rejected a one-addition clock check before computation. After correcting that check, pairs 0, 24 and 42 ran concurrently on CPUs 0–23, 64–87 and 96–119. Pair 3 used 32–55. Preserve that contention context when interpreting latency.

## Independent recovery

Use receipt.json and the project ledger for the immutable commit identities. Verify the archive SHA256 before extracting into a new empty directory. The private full archive and the public evidence use separate manifests. For the public evidence clone the named evidence branch into an empty directory with GIT_LFS_SKIP_SMUDGE=1 and check HEAD. Confirm the local LFS cache is empty, then run git lfs install --local, git lfs pull, git lfs checkout, git lfs fsck and sha256sum -c SHA256SUMS in that clone. Extract r45c.tar.zst. Run from this worktree with the environment above.

    python "$E/restore.py" "$EXTRACTED/R6_T0_P1R45C_20261220_NEW01" "$MANIFEST_SHA"

Only for the private full archive, append the argument native to compare all 33 stored branch instances against the original R44 raw archive. To replay from that independent restore, run replay.py with the restored msrs_v2 directory, index 42 and a previously unused JSON output path. Never write into a protected extraction. seal.py is the single-use producer for this measured campaign. It expects the original private operational logs and plans. It is not a restore or cleanup tool.

## Reader and custody boundary

Pack stores BLOBs, metadata and the common three-mode commit inside the same SQLite transaction. Raw hash checks, an exclusive file lock, FULL synchronization, inaccessible orphan manifests and a one-hop parent cap bound recovery. The R43-S reader API is exposed through pack.Provider. Query by history, branch, physical clock, scenario and field. Missing clocks return UNKNOWN. A dependent branch export must include nominal reference blocks reachable from its manifest. The test pack uses one immutable mesh and cannot bind a changed topology. The numerical store uses the same API with a separate FIDELITY.json and a stress manifest that records the raw parent. Its reconstructed padding has no raw authority. The negative minimal reconstruction on two states requires explicit geometry overrides, even when mass tolerances pass.
