# R42 experimental geodynamic backbone restoration

The exact R41 millennial checkpoint remains the starting state. R40 and R41 archives stay in existing local custody, with their SHA identities pinned in the respective receipts. R42 continues the same history and branch IDs. The first R42 execution is preserved, including thermal midpoint failures and its final accepted checkpoint. The revised launch continues that checkpoint, retaining all prior work and uncertainty.

Use the qualified ARCANA Python environment and inherited SOURCE, phase-reference and prestress inputs. Include the R42, R41, R40 continuation, and inherited experiment paths on PYTHONPATH. Set BLAS and OpenMP thread counts to one before configuring the explicit native kernel thread count.

Compile the native kernel with the recorded compiler and options:

    g++ -O3 -fopenmp -ffp-contract=off -fno-fast-math -shared -fPIC experiments/r6_t0_r42/return_kernel.cpp -o return_kernel.so

Verify the binary SHA256 against the retained runtime identity for the original build. The FAIR archive contains the compiled binary and the source. The public review includes source and artifact identities and derived results.

From extracted FAIR custody, assuming R42/campaign is the R42 campaign root, R40/work is the restored R40 continuation archive root, and R41/campaign is the restored R41 campaign root:

    python experiments/r6_t0_r42/audit_r42.py R42/campaign R40/work R41/campaign audit.json
    python experiments/r6_t0_r42/reports_r42.py R42/campaign R40/work R41/campaign report-output
    python experiments/r6_t0_r42/replay_r42.py R42/campaign R40/work R41/campaign R42/return_kernel.so replay.json

Create report-output first. The replay starts from the actual previous physical anchor and recomputes both refined half steps for every branch. Indexed content-addressed chunks are verified by raw content SHA256 at reconstruction. The HistoryStore checkpoint envelope is the authority for lineage; the SQLite index maps exact physical time and rheology mode to a content manifest. No child-grid numerical interpolation is registered as physical history.

Use experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py to verify and extract the complete FAIR archive and reviewed Git LFS extract. Canonical WORLD_HISTORY and M01 gates are preserved.
