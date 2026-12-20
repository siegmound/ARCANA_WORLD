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
