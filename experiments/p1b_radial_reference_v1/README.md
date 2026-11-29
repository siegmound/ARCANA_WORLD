# P1-B — static radial reference prototype

Isolated experimental code. Author selection: SOURCE_CALIBRATED_ORIGINAL_ARCANA. **No complete ARCANA interior admitted.** The12 tested reduced-composition boundary closures failed within unchanged EOS pressure domains. Positive manufactured, constitutive, conservation and refinement checks qualify only their stated numerical scopes. Read the closure handoff before using any values.

The fixed execution contract was committed in b22e9e08 before acquisition/evaluation; exact provider/domain addendum in f447f8eb; private differentiation trial in e804aa54; pressure-coordinate implementation contract in2f47ad69; Fe-bearing variants in0fb127d8. Each change retained earlier failures. Source/licensing and the three composition-prior alternatives are separate from EOS qualification. G15-R remains sealed; no native ASPECT or regional call exists in this experiment.

## Environment and reproducible validation

Reuse `/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python` (Python3.12,NumPy/SciPy/pytest/Matplotlib already available). BurnMan2.1 source and isolated SymPy/mpmath dependencies are in the evidence archive; no system/Conda package was installed. Original BurnMan source is preserved beside the private runtime and all patches. Optional autograd/cvxpy warnings do not affect the pure-endmember code path; those packages were not installed.

After restoring both evidence roots from the published archive and verifying its receipt:

```bash
cd /home/jlpfritas/HPC-POMDP/Arcana/ARCANA_WORLD_G36R2_DEV
export PYTHONNOUSERSITE=1
export PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
export ARCANA_P1B_EVIDENCE_ROOT=/home/jlpfritas/HPC-POMDP/Arcana/ARCANA_WORLD_EVIDENCE/R6/R6_T0_P1B_RADIAL_REFERENCE_20261129_NEW01
taskset -c 56 /home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python -m pytest -q experiments/p1b_radial_reference_v1/test_radial.py
/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py verify --root "$ARCANA_P1B_EVIDENCE_ROOT" --root /home/jlpfritas/HPC-POMDP/Arcana/ARCANA_WORLD_EVIDENCE/R6/R6_G48_AMR_DESIGN_20261129_NEW01 --report /home/jlpfritas/HPC-POMDP/Arcana/ARCANA_P1B_VERIFY_NEW01.json
```

Choose an unused verification-report filename. For a relocated extraction, set the environment root to that copy (same campaign basename); G48 must be its sibling. These commands read sealed scientific evidence. pytest's temporary files must remain outside the sealed roots. Full campaign entrypoints use write-once attempt directories; acquisition refuses sealed roots. Never delete a manifest/output or reuse a failed directory to replay a campaign. A new numerical replay requires a new isolated root and a new frozen execution identity, preserving the original.

## Executed entrypoints and order

`preflight.py` verified all five parent inventories and the frozen SOURCE. `acquire.py` retains all19requests including errors. `setup_provider.py` creates a private runtime; `repair_brosh_derivatives.py` freezes the candidate patch before activation. `qualify_provider.py`, `fe_provider.py`, `independent_eos.py`, `check_gibbs_tables.py`, `check_boundary_derivatives.py` retain separate qualification results. Endpoint one-sided differential checks supersede the earlier centered external probes at the envelope edges; old logs are retained. `test_radial.py` covers manufactured spheres/layers and nine fail-closed negatives. `run_candidates.py` and `run_fe_candidates.py` retain12failed R/g closures. `verify_profiles.py` independently checks the rejected static states; default and tighter cases pass, loose1e-7mass checks fail. `benchmark.py` integrates PREM/REM1D independently. `analyze_compositions.py` builds nine element-closed decision-prior stocks; it performs no new EOS or material assignment. `export_profiles.py` adds phase/element fractions and explicit masks to derived copies. `plot_profiles.py` creates standalone PNG/PDF scientific figures.

The phase minimization is exact over the declared nonnegative pure-endmember vertices for interpolated Gibbs functions. It does **not** model complete solid solutions, melts, redox, alloy mixing, kinetics or all planet components. Gibbs interpolation has finite holdout validation, not a certified uniform bound at every phase transition. K/Cp/alpha are branch properties, not derivatives through first-order transitions. h retains the source formation-energy convention; it is not a thermal-history energy budget.

Mass and hydrostatic conservation use independent radius-space quadrature of the pressure-coordinate solution. The interface pressure is one shared shooting variable by construction; this proves continuity, not an independent traction/restart/AMR qualification. Positive central-state regularization is tested by100→50m. No artificial pressure offset or density scale is fitted.

Third-party original sources and licenses are in the full evidence archive. Preserve BurnMan GPL2-or-later, dependency BSD notices, georefdatar MIT and REM1D CC-BY4 attribution. Primary-paper URLs/DOIs are references; inaccessible PDFs were not redistributed or claimed fully reviewed.

Final precision gate: v1 radial diagnostics do not qualify the frozen1e-10 volume-root requirement, despite passing1e-6 reference checks. The separately frozen `slb_precision_v2_addendum.json` and `qualify_precision_v2.py` retain a source-identical-equation tighter Brent trial in `runtime_precision_v2`;459inverse checks and12independent roots pass1e-10. No v1radial state is relabelled as v2. `Planet.close()` now fails closed for v1tables before any ODE. Rebuild/qualify consistent v2tables in a future frozen provider campaign; do not bypass this guard to rerun old failed closures. Total EOS qualification upper bound4024/4096.
