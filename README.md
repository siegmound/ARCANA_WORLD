# ARCANA R45-C · Storage evidence

The 30 reviewed derived files include no native restart payloads. From a fresh clone with an empty LFS cache run git lfs install --local, git lfs pull, git lfs checkout, git lfs fsck and sha256sum -c SHA256SUMS. Extract r45c.tar.zst in a new directory. Check MANIFEST.json against MANIFEST_RECEIPT.json, then verify every file with restore.py in experiments/r6_t0_r45c on the scientific branch. R44 remains stopped.
