# ARCANA R42 — Planetary geodynamic backbone and multiscale history

## Scientific outcome

The existing experimental R41 global physical history continued from its actual 1,000-year checkpoint to **27123.405156307 cumulative physical years** across all three independent viscosity trajectories. Campaign verdict: SOURCE_EVENT_GATE. The 10,000-year milestone is PASS. The 100,000-year milestone is NOT REACHED.

Final checkpoint: r6checkpoint_e1a741fb020b79f9d85766ffaef19a1beb131487328b76a69caeb6fd2d9dfdd9

History: r6hist_19ed2b3a3f9664f52892004dd23c5503577909d0f55010873c0695cc359b84c3

Branch: r6branch_ccc26bafa2cdefd31efb62e8385a4723b157b890aab889f52873f45fc6c3a6a1

The complete inherited history and all 44 inherited histories remain retained. Canonical scope remains PASS, T0-R-D remains CLOSED_1_OF_8, WORLD_HISTORY advancement and M01 activation remain zero.

## Model and constraints

R42 resumes the actual R41 millennial physical checkpoint and carries the three independent rheological trajectories, all material inventories, heat, prestress, basal Maxwell memory, physical coordinates and cumulative work ledgers. The experimental model remains a phase-limited coherent lithosphere over a finite-compensation reservoir, with the original 300 km diffuse SOURCE boundary driver. The selected A_FULL_MANTLE_ADAPTIVE and P3_MINIMUM_CLOSED_SUBSYSTEM_CAUSAL_STORE architectures govern future providers and history support. The reduced reservoir is a closed qualified geodynamic subsystem with explicit external work and heat, within the full mantle architecture.

Secular applicability is based on the R41 authorial temperature-dependent viscosity family, the full retained stress and thermal memory, the same three factors, and the published terrestrial analog range. GIA studies support a mean upper mantle viscosity near 3e20 Pa s and millennial relaxation regimes. Diffuse continental deformation models support more viscous plate interiors and weaker boundary zones. These are analog controls of an original ARCANA effective model; the parameters are not assigned as mineralogical observations. The physical limits remain solid phase, Coulomb strength, constitutive residual, thermal midpoint material drift, exact spherical stocks, energy balance, reference-frame angle, face-area change and independently measured three-branch truncation errors.

The R41 energy-conjugate GPE correction was recorded as a diagnostic but omitted from the force used in equilibrium. Larger R42 steps exposed a measurable midpoint work discrepancy. R42 applies the existing discrete gradient correction along the actual displacement, with the same 1e-6 relative-force bound. This yields an exactly work-conjugate force for the discrete step. The raw analytical midpoint residual is retained separately. The discrete equilibrium still meets the 1e-10 gate. The revised solver iterates the actual thermal midpoint if the inherited predictor fails the 1e-6 material-property gate. It recomputes mechanical equilibrium for every updated midpoint. A 250-year upper-viscosity probe reduced the thermal drift from 1.56e-6 to 3.13e-10. The full energy-conjugate correction passes 500 and 1000-year upper branch probes, with mechanical energy residuals near 1e-12. The previous R42 physical states, thermal failures and work are retained, and the corrected launch resumes the actual last accepted checkpoint. The cumulative execution budget incorporates time spent on the initial launch.

The earliest SOURCE event guard is 27123.405156307464 years, pair 1:3. It represents the lower 5000 m boundary-normal latent extension envelope under fixed T0 Euler forcing, with an upper threshold of 30000 m and unknown weakness. The precommitted SOURCE law requires localization at the earliest guard, with no bound for post-segment motion renewal. The diffuse material continuum shares one interface trace. A SOURCE latent eligibility event does not establish a physical discontinuous opening, plate split, or a calibrated successor mechanical law. The campaign caps any step at the earliest bound and records the event gate; any continuation beyond it requires a conservatively transferred successor forcing, physical event state and requalified contact topology. No latent or unobserved event is registered as physical WORLD_HISTORY.

Sources:
- https://doi.org/10.1002/2016JB013043
- https://esurf.copernicus.org/articles/6/401/2018/esurf-6-401-2018.html
- https://doi.org/10.1029/2007JB004953
- https://doi.org/10.1029/2020JF006003

The optimized CPU implementation uses a deterministic compiled pointwise associated return with the identical 48 bisections, arithmetic and constitutive Jacobian. Full R41 50-year physical states are bitwise equal for the tested native kernels. End-to-end six-job testing chose eight threads per job. Each process owns independent branch or refinement state and is pinned to a disjoint physical-core block. The measured sparse LU reuse coupon reduces cost while changing roundoff-level numerical results; the production configuration retains fresh numerical factorizations pending a full three-branch qualification of that separate optimization. Shared-memory point kernels qualify, while existing GPU and MPI provider qualifications do not establish parity for the current full long-double geometry and sparse mechanical operator. No GPU or distributed solve is claimed.

The content store chunks exact array bytes, addresses each by SHA256, compresses independently, and indexes exact clock and branch. Static repeated content is deduplicated; dense evolving stress fields remain the dominant cost. The event and accepted-slab anchors remain exact and reproducible. Coarse-fine SOURCE area, stock, ownership and flux transfer pass a selective refinement coupon on actual deformation support. Child physical fields remain unknown pending an adaptive provider solve. Downstream layer dependencies and unbound fluxes are recorded in the versioned backbone interface.

At the later coastal transition, the inherited implicit midpoint method exhibited a persistent endpoint equilibrium residual localized at SOURCE node 30917. The raw numerical witness had a 0.00043 relative residual at the endpoint, while collocation equilibrium remained within the frozen gate. A numerical elastic/associated-plastic endpoint projection was qualified inside the physical step. It preserves stocks, includes GPE, elastic and basal storage changes and actual plastic heat, leaves the remaining numerical work defect explicitly in the original energy tolerance, and checks thermal, phase, strength and constitutive validity. No standalone physical time or history state is created by the projection. A full three-branch 250-year qualification yielded maximum geometry refinement error 3.67e-8, stress refinement 5.87e-4 and energy residual 4.46e-9. The updated production run resumes the actual most recent prior checkpoint, and all prior accepted and failed observations remain retained.


## Physical and numerical results

New accepted slabs: 55. Rejected trials: 3. Cumulative campaign execution time: 8293.800 s. Peak aggregate measured RSS: 47.822 GB. Peak aggregate measured PSS: 20.863 GB. Compressed new checkpoint bytes: 33902039606. All retained successful slabs meet each frozen geometry, stress and displacement refinement threshold for each of the three trajectories. All new checkpoints pass content-addressed reconstruction and the final slab replays bitwise on all three branches.

| Branch | Mass relative error | Cumulative energy relative error | Independent GPE relative error | Min phase margin (K) | Coulomb ratio |
|---|---:|---:|---:|---:|---:|
| nominal | 1.348e-16 | 1.584e-11 | 3.086e-15 | 49.65 | 1 |
| lower_viscosity | 1.353e-16 | 5.519e-11 | 9.693e-15 | 49.87 | 1 |
| upper_viscosity | 1.347e-16 | 1.386e-11 | 1.257e-15 | 49.34 | 1 |

## HPC and storage

The measured fastest six-job configuration uses 8 native threads per job, 48 maximum logical workers, and completed nine physical invocations in 72.274 s with bitwise parity. The original R41 operator profile attributes the principal sequential costs to the constitutive return and sparse factorization. The separate preconditioner reuse candidate used 48.214 s versus 57.445 s for one actual nominal step. Its roundoff-level differences remain recorded. The selected production operator retains fresh LU factorization.

The nine actual R41 branch checkpoints in the storage benchmark required 1.841832 GB of new compressed chunk data versus 1.849989 GB in the prior independent archives. Exact reconstruction and indexed query pass. The weak scaling curve measures a constant actual quadrature workload per thread, replicated for computational measurement. The full six-job strong scaling curve measures the actual operator and saturates at six independent jobs. Higher logical capacities are separately evaluated and do not imply extra independent physical trajectories.

## Conditional computational projections

| Cumulative target (years) | Scenario | Wall days | Compressed storage (GB) |
|---:|---|---:|---:|
| 100000 | fastest_observed | 0.1517 | 61.11 |
| 100000 | measured_mean | 0.2666 | 95.07 |
| 100000 | slowest_with_rejections | 2.289 | 598.8 |
| 1000000 | fastest_observed | 2.025 | 812.4 |
| 1000000 | measured_mean | 3.559 | 1265 |
| 1000000 | slowest_with_rejections | 30.56 | 7994 |
| 10000000 | fastest_observed | 20.76 | 8324 |
| 10000000 | measured_mean | 36.49 | 1.296e+04 |
| 10000000 | slowest_with_rejections | 313.3 | 8.194e+04 |

The projections use measured physical slab and storage costs. Future changes of SOURCE forcing, contact physics and rheology require independent qualification. Complete raw payloads and cumulative fields remain in local FAIR custody. The reviewed public archive includes the derived field maps, uncertainty and temporal convergence reports, physical audit, performance and storage measurements, and exact history identities. Replay commands are in experiments/r6_t0_r42/RESTORE.md.
