# R44 conditional experimental continuum restoration

Use the original R40 continuation, R41, R42 and R43-S FAIR roots at the
identities pinned by the R44 launch contract. The latest R44 archive contains
all full guard-transfer/archive restart states and guard-transfer/history.
The model resumes the actual retained R42 state.

The physical solver uses the pinned R42 return binary and the R44 extended
point kernel. Compile the latter with the recorded toolchain.

    g++ -O3 -fopenmp -fno-fast-math -ffp-contract=off -shared -fPIC experiments/r6_t0_r44/return_extended.cpp -o return_extended.so

The recorded native binary SHA256 and environment are the runtime authority.
Run in the existing arcana-r6-linux environment with one BLAS thread and the
R43-S Python paths. The verified historical replay command is:

    python experiments/r6_t0_r44/verify_latest_cached.py RESTORED/guard-transfer RESTORED/launch_contract_v7.json RESTORED/guard_audit.json NEW_VERIFICATION.json

The restored archive requires the original FAIR parent roots. The viewer uses
viewer_delivery_manifest.json and provider_r44.py with common commit markers.
Data on an unavailable clock has UNKNOWN authority. Restore does not advance
physical time or promote canonical WORLD_HISTORY. The recorded final
checkpoint is the starting point for a future, independently authorized continuation.

For a fresh GitHub evidence clone, verify the initially empty LFS object cache, then run git lfs install --local, git lfs pull, git lfs checkout and git lfs fsck before checking SHA256SUMS and the exact archive manifest. The first remote clone without local LFS filters retained the pointer. The corrected fresh clone passed all checks.
