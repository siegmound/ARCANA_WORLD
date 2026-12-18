# R40 local FAIR replay

Run from the R39 scientific repository lineage with SOURCE and the R32/R39 local FAIR roots available. Use a fresh output directory for each replay. The R39 environment supplies the pinned Conda Python and existing provider imports.

```bash
source ../ARCANA_R6_T0_R39_DELIVERY_NEW01/work/environment.sh
export PYTHONPATH="$PWD/experiments/r6_t0_r40:$PWD/experiments/r6_t0_r33:$PYTHONPATH"
work=../ARCANA_R6_T0_R40_DELIVERY_NEW01/work
mkdir "$work/replay_new"
python experiments/r6_t0_r40/replay_static.py "$work" "$work/replay_new"
python experiments/r6_t0_r40/verify.py "$work" "$work/replay_new/independent.json"
```

Full computational recovery uses the same bounded single-worker diagnostic jobs. The arguments select the number of nonlinear iterations, the raw branch, the optional spherical inventory, and the optional contact reference. Output directories must be new.

```bash
mkdir "$work/nonlinear_replay" "$work/raw_replay" "$work/raw_unscaled_replay" "$work/material_replay"
python experiments/r6_t0_r40/mechanical_screen.py "$work/nonlinear_replay" "$work/stock_conserving" 40
python experiments/r6_t0_r40/mechanical_screen.py "$work/raw_replay" "$work/stock_conserving" 40 raw "$work/spherical" "$work/contact/width_300000.npz"
python experiments/r6_t0_r40/mechanical_screen.py "$work/raw_unscaled_replay" "$work/stock_conserving" 40 raw "$work/spherical" - unscaled
python experiments/r6_t0_r40/material_applicability.py "$work/material_replay" "$work/stock_conserving" "$work/nonlinear_replay"
```

Use the existing `arcana_hpc_supervisor.py` with the stored local job configuration as a reference, disjoint case paths and tags, 600 s maximum per diagnostic solve and 8–16 GiB per process. The static replay monitors disk and uses child address-space limits. The complete FAIR archive can be verified without running the solver using `arcana_g47_archive.py extract` with a fresh destination and `verify` on the extracted root. The verified numerical configurations have no global elapsed physical time.
