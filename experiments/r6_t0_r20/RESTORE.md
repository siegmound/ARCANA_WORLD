# Ripristino della campagna R20

Dal checkout R20 con il runtime `arcana-r6-linux`, Git LFS e Zstandard.

```bash
set -euo pipefail
export PATH="$HOME/.local/arcana-git-lfs/bin:$PATH"
export PYTHONPATH="$PWD/src" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
py=python
d=$(mktemp -d)
GIT_LFS_SKIP_SMUDGE=1 git clone --single-branch --depth 1 \
  --branch evidence/r6-t0-p1r20-20261209-new01 \
  https://github.com/siegmound/ARCANA_WORLD.git "$d/evidence"
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
"$py" experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract \
  --archive "$d/evidence/r20.tar.zst" --destination "$d/unpacked" --report "$d/inventory.json"
cmp "$d/evidence/MANIFEST_RECEIPT.json" "$d/inventory.json"
"$py" experiments/r6_t0_r20/verify.py "$d/unpacked/R6_T0_P1R20_20261130_NEW01"
```

Per ricostruire il dossier a partire da estrazioni sigillate, usare `reconcile.py OUT R12 R13 R14 R16 R19`, `initial_inputs.py OUT R11 R12 R13 R16 R19` e `remap.py R11 OUTDIR`. Per NEMO, `nemo_inputs.py TAR OUT` legge soltanto i file da Zenodo. Per ExoPlaSim, `exo_archive.py --report DIR EXIT_CODE` legge il risultato pubblicato in HistoryStore. Usare nuove directory per esperimenti o ricostruzioni. Consultare i contratti e la ricevuta per i digest di runtime, riferimenti e verdetti.

Il bundle comprende prodotto grezzo regolare ExoPlaSim, namelist, log, postprocessing, stato HistoryStore, checkpoint finale nativo come artefatto e sorgente GPL upstream verificato. Il file snapshot ad alta frequenza, i duplicati dei runtime e i file oggetto di compilazione restano su FAIR. Gli input di ownership del supervisore sono conservati con il tag effimero oscurato. Il ripristino verifica inventario, stato e dati mensili, senza rilanciare alcun motore.
