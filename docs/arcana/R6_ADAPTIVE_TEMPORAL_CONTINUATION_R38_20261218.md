# R38 — Regional adaptive temporal continuation

**Verdict:** qualified partial extension, temporal ladder incomplete.

The actual R37 checkpoint at 13.33649737934052 s was continued on its
existing isolated regional lineage. The last qualified checkpoint is
`r6checkpoint_9035288a1fb0e3888ffbb581a99688dc33d7a7d1132fe0d59f6feed8aa51c1c1`
at 16.691098790960254 s from regional T0. The extension is 3.3546014116197345 s.
Eight accepted slabs and 32 rejected trials exhaust the authorized rejection
budget. Both actual continuation segments reproduced their final state
exactly using uninterrupted nominal replay from their respective starting
checkpoints.

## Physics and admission

The reconstructed parent contains 32 cells and 19,200 depth samples.
Pressure spans approximately 3.849 MPa to 2.447 GPa, temperature 284.76 to
1669.72 K. The initial minimum tangent relaxation time is 2667.30749 s,
elastic crossing time 181.65265 s and squared inertial scale 0.00463807.
The cumulative conservative horizon authorized from T0 is 143.87071556 s.
R37 uncertainty is retained. The final cumulative bound is 0.00231910186
and the actual upper sensitivity is 0.00130856454. The accumulated
geometry error is 2.66075517e-7 against 1e-6 and the state error is
5.57016625e-10 against 0.01.

The adaptive midpoint operator updates parent thermodynamic properties,
normal support, spherical column masses, GPE and heat ownership. External
basal dissipation remains assigned to the asthenosphere. The geometry
gate is enforced independently of the stress-increment gate. The R37
geometry observations also satisfy the independent historical threshold.

The first setup encountered a field-name typo before physical stepping.
The first physical segment suffered excessive geometry error during
step doubling. The GPE calculation was subsequently changed to high
precision column moment differences around the original reference;
previous accepted checkpoints, errors and rejected attempts were retained.
The second segment admitted three additional slabs. Fourteen trials
failed the parent property/forcing validity guard; eighteen failed
geometry halving. The 60 s target remains incomplete. The 600 s and
3600 s targets exceed the authorized cumulative physical horizon and
were not executed.

The next scientific requirement is a quantified attribution of the
property/forcing drift guard at the retained checkpoint, including
conditioning of the evolving GPE and normal-support calculation.
A new numerical budget and any revised physical horizon must be governed
before further continuation. No acceptance criterion was relaxed.

## Scope and reproducibility

The authorized regional model continues the existing R37 history.
CANON_R_G_SCOPE remains PASS, T0-R-D remains CLOSED_1_OF_8, M01 and
canonical WORLD_HISTORY advances remain zero. Native provider
qualifications and negative observations are retained.

The FAIR archive contains the full raw checkpoints, receipts, failed setup,
first segment and source snapshots under local custody. The publication
extract contains derived reports and identities. Run
`experiments/r6_t0_r38/verify_r38.py <FAIR-root> <report.json>`
in the qualified ARCANA environment with the pinned R37 baseline available.
The verifier audits every retained step and query without rerunning physics.
