P1-R2, G48-S0/S1 and HistoryStore run in isolated evidence roots named in
`execution_contract.json`. See the [closure handoff](../../docs/arcana/R6_P1R2_G48_S0S1_HISTORYSTORE_CLOSURE_20261129.md).

Scientific order on FAIR was preflight, frozen data addenda, tables and
equilibrium, conditioned retries, alloy and local thermal checks, operators,
HistoryStore layouts, independent audits, tests and postflight. All runners use
the existing `arcana-r6-linux` environment with BLAS and OMP set to one thread.
Historical layout results retain their original file contents. The updated
store validates the source manifest before checkpoint commit.

The evidence contains write-once attempt directories, including failed runs.
Inspect the archive and receipt before reproducing a trial in a fresh root.
Replay of G48 raw operators uses no ASPECT engine. The provider results block
new radial runs, with no fallback to earlier reduced profiles.

`history_store.Store` supports exact opaque retrieval, committed checkpoint
recovery and subarray queries by record, experimental epoch and region. See
`test_campaign.py` for executable examples of exact, derived and missing results.
