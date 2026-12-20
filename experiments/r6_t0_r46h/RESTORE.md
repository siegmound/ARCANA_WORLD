# Restore and verification

Use an empty directory and an initially empty Git LFS cache. Check the evidence branch and SHA identities in PROJECT_LEDGER. The remote extract contains exactly the derived files in public.txt plus its manifest. The private restoration additionally requires the original custodial environment. Never run cleanup on restored paths.

```bash
GIT_LFS_SKIP_SMUDGE=1 git clone --single-branch --branch evidence/r6-t0-p1r46h-20261220-new01 https://github.com/siegmound/ARCANA_WORLD.git evidence
git -C evidence lfs install --local
git -C evidence lfs pull
git -C evidence lfs checkout
git -C evidence lfs fsck
(cd evidence && sha256sum -c SHA256SUMS)
mkdir extracted
tar --zstd -xf evidence/r46h.tar.zst -C extracted
python3 experiments/r6_t0_r46h/restore.py extracted/R6_T0_P1R46H_20261220_NEW01 "$(jq -r .manifest_sha256 evidence/MANIFEST_RECEIPT.json)"
```

For private FAIR verify both hashes from receipt.json. Extract r46h-fair.tar.zst to a different empty root. Follow README for environment setup. Set W to the extracted R6_T0_P1R46H_20261220_NEW01 absolute directory, F to the original R44 fresh FAIR root. Run restore.py with W, the private manifest hash and --native. It verifies all files, the immutable log, nine pivots in three modes, the optimization and the projection tables. The forecast calculations reuse measured inputs, never fresh wall times. The optional historical replay command below uses the recorded step from index 1 to 2 on all modes, then rereads the cached numerical result. Use a new output directory outside W.

```bash
timeout 14400 bash experiments/r6_t0_r46h/window.sh "$W" 2 "$PWD/../r46h-window-check"
```

No remote raw recovery is implied. The primary restart remains the R44 FAIR and its authenticated contracts, runtime, manifests, inherited archives and envelopes.

To reproduce the separate closeout sensitivity after the private staging directories were released, replace only custody in the extracted budget_inputs.json in a temporary copy with campaign_after_release from receipt.json. Run horizon_budget.py with that copy and a new existing output directory. Compare total and shortfall to closeout_totals. Keep the published inputs unchanged for checksum verification.
