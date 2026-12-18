# R39 — Spatial and temporal scalability

**Regional physical verdict:** PASS of one bounded extension. The upper
sensitivity GPE guard closes the usable horizon near 16.69136 s.
**Computational verdict:** PASS on the tested manufactured P1 geometry
and temporal ladder. Global physical admission remains open.

## Regional recovery

The actual R38 checkpoint at 16.691098790960254 s was reopened with its
nominal, upper and refined states, inherited cumulative uncertainties and
unchanged regional history. Twenty-four controlled guard trials cover
eight timestep sizes and three sensitivity arms. Only the upper branch
violates the unchanged 1e-6 property/forcing threshold, specifically
the whole-column GPE force drift. At 0.0027472338046432036 s the
predictor-midpoint drift is 1.000066639882222e-6, with the largest local
GPE force change on SOURCE triangle 65225. All other property guards
pass. The pressure maximum is on triangle 65226, layer 2, sample 199;
the temperature maximum is on that triangle, layer 2, sample 100.
Spatial normal pressure spread is approximately 2.472e-10, and temporal
normal drift approximately 1.238e-10 at the same rejected evaluation.
The original spatial guard remains independently enforced.

55- and 85-digit column evaluations reproduce the same guard values
and verdicts. Direct incremental GPE assembly agrees to within
approximately 1.25e-22 of the normalized force reference. The upper
forcing trend is resolved rather than attributed to floating-point
cancellation. At the retained R38 state, upper GPE drift is
9.999843864442644e-7 and its measured local rate is 5.988092052274668e-8/s,
giving a local remaining estimate of 0.00026074341541933247 s.
A conservative interior timestep of 0.0002 s passes all original
criteria, preserving cumulative upper uncertainty and the actual
uninterrupted/restarted lineage.

The last physical checkpoint is
`r6checkpoint_9989bb84a7efdbc39e51cf438086e79cdbf0aadd4e84ed7351403b3788192958`
at 16.691298790960253 s. The remaining estimate is 0.000060743416024 s,
below the historical minimum timestep 0.0001 s. The 60 s, 600 s and
3600 s physical targets remain blocked. At the last checkpoint,
upper GPE drift is 9.999963626283327e-7. The cumulative uncertainty
bound is 0.0023191768415251174 and geometry error 2.660691126055484e-7.
The next physical requirement is an independently calibrated evolving
forcing applicability contract for the upper rheological envelope.
No threshold was relaxed. Both initial diagnostic setup failures are
retained (restored-state serialization representation and exclusive
report writer); neither created a physical checkpoint.

## Spatial and temporal computational benchmark

The screened SPD manufactured spherical P1 tangent reuses the established
faceted surface strain operator. Vectorized element assembly is verified
independently against the scalar reference at 17 sampled elements
per case. Exact SOURCE subsets cover 32, 128, 512, 1024, 2048 and 8192
triangles. Two globally closed convex-hull triangulations use subsets
of SOURCE vertices (1224 and 7920 triangles); full SOURCE has 128880
triangles, 64442 vertices, 128884 tangent DOFs and 1804310 nonzeros.
Global meshes satisfy closed-manifold topology and spherical area gates.
The manufactured solver uses a continuous geometric vertex owner; the
physical plate-contact and separate material ownership contracts remain
independent. Depth samples are zero in these P1 benchmarks: the
full three-dimensional layered constitutive cost is unmeasured.

Full SOURCE single-worker assembly is 0.390 s, sparse CG solve 0.0146 s,
and equivalent matrix-free scatter solve 0.0627 s. CSR is 22.17 MB,
explicit working-array total 88.67 MB and observed process peak RSS
414 MB; observed PSS at the end of the case is 361 MB. Dense parity is
measured on small cases; a full dense matrix would require about
132.9 GB for entries alone, with factorization costs outside this
campaign. The full SOURCE threaded element assembly plus serial scatter
achieves 1.89x speedup at eight workers; efficiency declines at sixteen.
The weak scaling experiment on roughly 2048 triangles per worker shows
overhead and serial scatter limit throughput. G48 prior distributed
sparse timings and ASPECT negative evidence remain preserved. The prior
G48 48-cell assembly attained 11.93x at 32 workers; this is a different
operator and its timing is not substituted for the P1 result.

On all three global meshes, the computational temporal benchmark
integrates a manufactured semi-discrete driven linear system using
implicit midpoint to 1, 60 and 3600 s. The separate scalar extensive
stock retains its spherical cell owner. Full SOURCE takes 66 accepted
steps with zero rejects, passes the independently known analytical
endpoint, shows an error reduction ratio approximately 4.00004 when
halving steps, and restarts bitwise from the actual 60 s serialized
checkpoint. Full SOURCE endpoint relative error is 5.118e-6 and the
refined error 1.279e-6. This manufactured forcing and passive stock
test are computational; neither is a planetary reduced physical model.

The two GPUs reuse the qualified FP64 EOS, FeNi mixing and quadrature
kernel probe. FP64 error and conservation gates pass. The million-row
homogeneous kernel shows approximately 9–11x end-to-end speedup vs
one CPU core; quadrature at 65536 rows remains slower than CPU
(0.71–0.73x). FP32 and mixed diagnostic rows are retained and fail the
1e-10 requirements. No global GPU solver speedup is inferred.

## History and projections

The isolated HistoryStore fixture reaches 128 exact checkpoints and
2.85 MB of stored metadata. Query latency increases from 0.066 s at
eight checkpoints to 0.457 s at 128; indexed restart reaches 0.022 s.
An affine quadratic size fit predicts the held-out 64-checkpoint size
within 0.005%, much better than linear (34.6%). The result is a measured
finite-range relationship, not an asymptotic guarantee.

The existing durable chunk archive restores all sampled full SOURCE
manufactured states exactly. At 32 checkpoints, localized changes use
9.03 MB compared with 39.47 MB full compressed snapshots. Global
changes use 39.51 MB, showing the dependence of deduplication on
actual state variation. Event-anchored temporal reconstruction recovers
33 manufactured snapshots exactly using six anchors and explicit
conservative transfer recipes. SOURCE parent-face coarse stocks conserve
their fine total; coarse-only reconstruction has relative L2 error
0.00700336. Retaining exact residuals reconstructs every fine stock
and costs 15,228 compressed bytes versus 13,230 for fine-only in this
particular fixture.

The empirical models compare linear, quadratic, power and exponential
growth, with regional 1024 and global intermediate sizes held out.
For assembly, the linear fit has 8.9% relative holdout RMSE, versus
15.1% quadratic, 41.7% power and 58.8% exponential. Runtime versus
discretization and storage models are conditional on this operator
and software stack; full nonlinear/global constitutive scaling is open.

Conditional CPU-only schedules use measured marginal manufactured
midpoint step costs, assumed 60/10/1 s timesteps, 0/0.1/4 rejections
per accepted step, checkpoint cadences 3600/600/60 s and explicit
event/verification overhead factors. No physical century-scale
timestep has been selected.

| Simulated duration | Optimistic runtime | Nominal runtime | Conservative runtime |
| --- | ---: | ---: | ---: |
| 1 year | 0.1035 days | 1.015 days | 118.31 days |
| 10 years | 1.035 days | 10.15 days | 1183 days |
| 100 years | 10.35 days | 101.47 days | 11830.61 days |

At 100 simulated years the scenarios require approximately 52.6 million,
347 million and 15.78 billion solver invocations respectively, and
0.274, 6.575 and 65.75 TB of compressed checkpoint storage.
The nominal conditional per-rank memory estimate is 543 MB.
These projections exclude unbounded JSON read-view metadata growth,
unmeasured global contact/physics cost and new regime transitions.
The tables include CPU hours, checkpoint counts, storage and all
assumptions. Longer geological runtime forecasts remain unsupported.

Production architecture should retain a sparse assembled operator and
separate physical constitutive providers; use batched parallel assembly
with measured worker limits, matrix-free alternatives only when
measured useful, and indexed content-addressed durable state chunks
with explicit temporal/event reconstruction recipes. Keep live state,
persistent history and full scientific evidence separately owned.
Regional material assumptions may be used only in their admitted scope.
Full SOURCE computational viability motivates subsequent coupled
global physical qualification with new material and interface authority.

## Preservation and replay

CANON_R_G_SCOPE PASS; T0-R-D CLOSED_1_OF_8; M01 zero; canonical
WORLD_HISTORY advances zero. Forty-four inherited histories and twelve
checkpoints in the isolated physical regional lineage are retained.

The public extract contains derived reports, tables, figure and
identities; native inputs, full checkpoints and FAIR artifacts remain
local. The verifier accepts the R39 FAIR root, the verified R38 FAIR
root and a new output report path. All solver and benchmark scripts
are in `experiments/r6_t0_r39`. The detailed launch contract and
failure observations remain in the sealed FAIR archive.
