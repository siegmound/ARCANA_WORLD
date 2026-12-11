# ARCANA WorldSim R23 — Physical provider diagnostics and T0 review

10 December 2026, Europe/Rome. The FAIR worktree started clean at scientific baseline dc1e58a1a234c473ab2af43a0de8aac641baa4a2, matching the remote scientific branch. R20, R21 and R22 archive hashes, manifests and every extracted entry were verified. The R14 candidate-reference and conditional ASPECT authorizations were rebound against R22.

| Scope | R23 outcome |
| --- | --- |
| ASPECT two uniform cycles | Identical matrix/RHS and independently checked live condensation. Native pre-datum residual 7.76386e-7 passes at 1e-6. Surface normalization shifts pressure by −9.43978 Pa and raises the residual to 3.17652e-6. Uniform postprocessed FAIL. |
| NEMO external PAPA | The independently reconstructed partial-cell salinity initialization shift accounts for the common offset. Reconstructed SP-only residuals 2.8004e-10 / 2.6850e-10 SP·m, gate 1e-4 SP·m. The earlier global trend crash activates an unallocated r3t access in the key_linssh build. R21/R22 FAIL entries and physical salt-mass gap preserved. |
| ExoPlaSim | Read/init/write inventory and annual wrapper contract documented. First internal divergence blocked on matched in-memory phase evidence. Arbitrary segmentation FAIL and complete budgets UNBOUNDED. |
| T0 | Twelve witnesses and both correlated scenarios retained. Conditional ocean integrations use the actual sealed triangle support and fixed parent datum. Authorial choices and a 2×2 diagnostic design prepared. |
| P3 and history | Consumer-level authority, property and conservation matrix. R22 manufactured checkpoint restored and used to specify the future external common-support benchmark. |

One read-only instrumented ASPECT control ran at the R22 tolerance in the pinned native runtime. Stopping accuracy clears the pre-datum gate, so no tighter run was needed. No AMR, MPI expansion or restart qualified. The static TEOS-10 review computes fixed-datum sensitivities using a homogeneous reference-composition solute assumption and an approximate atmospheric surface pressure. The exact initial NEMO binary64 tracer was reconstructed from pinned source and mesh, with the archived binary32 XIOS first sample insufficient to distinguish mapped from unmapped inputs.

R23 sealed 162 files, including native logs, assemblies, pre/post state evidence, parent pins and retained diagnostic failures. The 155 scoped tests passed. A fresh clone from the local FAIR Git LFS remote retrieved the LFS archive, verified every entry and reran the scientific verdict checks. Recalculated ASPECT live, NEMO and T0 reports were byte-identical. The local bundle omits duplicate build objects and native binaries and records upstream source hashes.

CANON_R_G_SCOPE remains PASS. T0-R-D remains CLOSED_1_OF_8. R14 remains RATIFIED_CANDIDATE_REFERENCE. A_FULL_MANTLE_ADAPTIVE, P1-B, differentiated B, P2/P3, Newtonian gravity, Independent Earth-like Twin Planet, Orchestrator-First, Canon v0.3.73, SOURCE, G15-R, D024/D025 and G49-E's R16 scope remain binding. Deep retains separate authority. Zero M01, physical planetary integrations, spin-up, global physical solves, physical restarts, stock allocations, production BIOME4, unauthorized regional trajectories, and WORLD_HISTORY advancement.

## GitHub evidence publication

11 December 2026, Europe/Rome. The approved publication extract contains 52 files with scientific outputs, reproducibility inputs, version pins, and audit receipts. Diagnostic logs were reduced to scientific and exit summaries. Workstation metadata, upstream source code, native binaries and private runtimes were excluded. The immutable FAIR bundle retains its separate identity. A fresh GitHub LFS clone restored the archive and verified its full inventory and hashes. The R23 verifier passed, the ASPECT, NEMO and T0 reports recomputed byte for byte, and all 155 scoped tests passed. This publication added no simulations and changed no scientific verdicts. [GitHub evidence commit](https://github.com/siegmound/ARCANA_WORLD/commit/3725746cec00eb9b98bbb57dd814f21bc2bf54b3)

[Receipt](../../experiments/r6_t0_r23/receipt.json) · [Provider audits](../../experiments/r6_t0_r23/provider_audits.md) · [T0 decisions](../../experiments/r6_t0_r23/t0_decisions.md) · [P3 and benchmark](../../experiments/r6_t0_r23/admission_and_exchange.md) · [Restore](../../experiments/r6_t0_r23/RESTORE.md)
