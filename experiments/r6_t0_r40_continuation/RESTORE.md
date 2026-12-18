# R40 continuation replay

The full raw FAIR archive remains under local custody. Restore it using
the existing exact-inventory archive tool. The initial R40 and R39 FAIR
roots and pinned SOURCE are required by the scientific verifier.

From the scientific checkout, use the existing qualified Python environment:

```bash
source ../ARCANA_R6_T0_R40_CONTINUATION_NEW01/work/environment.sh
raw=../ARCANA_R6_T0_R40_CONTINUATION_NEW01/fair-fresh-restore/R6_T0_P1R40_CONTINUATION_20261218_NEW01
mkdir ../ARCANA_R40_AUDIT_REPLAY
python experiments/r6_t0_r40_continuation/physical_audit.py "$raw" ../ARCANA_R40_AUDIT_REPLAY/audit_final.json
python experiments/r6_t0_r40_continuation/replay_physical.py "$raw" 13 ../ARCANA_R40_AUDIT_REPLAY/replay_last.json
python experiments/r6_t0_r40_continuation/physical_projections.py "$raw" ../ARCANA_R40_AUDIT_REPLAY/projections_10y.json 10
python experiments/r6_t0_r40_continuation/plot_physical.py "$raw" ../ARCANA_R40_AUDIT_REPLAY
python experiments/r6_t0_r40_continuation/map_physical.py "$raw" ../ARCANA_R40_AUDIT_REPLAY
```

All checkpoint payloads are individually SHA256-verified and linked by
HistoryStore. Replays from the actual first, annual and final intervals
are already retained. The campaign runner preserves the original
R40 authorial model, thermal coefficient update and protected gates;
the last physical clock is exactly 315576000 seconds.
