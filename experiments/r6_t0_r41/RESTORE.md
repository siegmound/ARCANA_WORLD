# R41 global experimental continuation

The parent is the sealed R40 continuation archive identified by experiments/r6_t0_r40_continuation/receipt.json. Its history and immutable raw checkpoints are retained locally under existing custody. R41 starts from the actual ten-year checkpoint and extends the same history and branch identifiers. R41 anchors store three separately compressed NPZ payloads with both raw and compressed SHA256 identifiers. The SQLite primary key is physical clock and rheology branch. The HistoryStore checkpoint envelope is the authority for lineage.

With the qualified ARCANA Python environment and the same SOURCE and R40 physical inputs, include experiments/r6_t0_r41, experiments/r6_t0_r40_continuation, and their inherited import directories on PYTHONPATH. Set BLAS and OpenMP thread counts to one.

From an extracted local R41 FAIR archive, use:

    python experiments/r6_t0_r41/audit_r41.py R41/campaign R40/work R41-audit.json
    python experiments/r6_t0_r41/reports_r41.py R41/campaign R40/work report-output
    python experiments/r6_t0_r41/replay_r41.py R41/campaign R40/work R41-replay.json

Create the report-output directory first. The replay starts from the actual preceding physical anchor and recomputes both refined half steps for each rheology branch. The three resulting states must be bitwise equal to the retained payloads. The reviewed public evidence archive contains derived reports and identities. Full physical payloads and native inputs remain in FAIR custody. The experimental physical history does not advance canonical WORLD_HISTORY.

Use the archive utility in experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py to verify and extract the exact manifest.
