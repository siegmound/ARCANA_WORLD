# Ripristino R16 su FAIR

Dal checkout R16, su FAIR con `arcana-r6-linux` e Git LFS:

```bash
set -euo pipefail
export PATH="$HOME/.local/arcana-git-lfs/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
suite=experiments/r6_t0_r16
d=$(mktemp -d)
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --single-branch \
  --branch evidence/r6-t0-p1r16-20261130-new01 https://github.com/siegmound/ARCANA_WORLD.git "$d/evidence"
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
"$py" experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract \
  --archive "$d/evidence/r16.tar.zst" --destination "$d/unpacked" --report "$d/inventory.json"
cmp "$d/evidence/MANIFEST_RECEIPT.json" "$d/inventory.json"
export ARCANA_R16_RESTORE_ROOT="$d/unpacked/R6_T0_P1R16_20261130_NEW01"
"$py" "$suite/verify.py" "$ARCANA_R16_RESTORE_ROOT"
"$py" -m pytest -q -p no:cacheprovider "$suite/test_r16.py"
```

Il verificatore rilegge la vista atomica di HistoryStore, ricalcola gli hash degli output e controlla gli esiti scientifici. Il manifest richiede lʼinventario esatto. Il bundle conserva i tentativi diagnostici e i risultati fuori soglia. `PACKAGING.json` delimita i binari temporanei, le cache e le installazioni di terze parti che si ripristinano dalle fonti.

Dalle evidenze padre estratte e verificate, `certificate.py OUT R11 R12 S5 R15` ricontrolla le clausole senza riassemblare le quadrature. `coarse.py OUT R15` rilegge gli interpolanti. `install_surface.sh OUT` ricostruisce il runtime superficie e `gsw_contract.json` R15 identifica la wheel GSW da installare isolatamente sotto `GSW/install`. Con `PYTHONPATH=src`, `bindings.py OUT R11 R12 R13 R15 GSW SURFACE` riesegue GSW e gFlex e ripubblica SOURCE dal pacchetto sigillato. Ogni OUT deve essere nuovo. Il report gFlex comprende il tempo di esecuzione e il suo hash grezzo può variare a parità di valori fisici. `thermo.py OUT EPMA_data.xlsx R15 R6_THERMO_EXTERNAL_OFFICIAL_NEW02` usa il workbook Zenodo e verifica lʼidentità del runtime installato a partire dal manifest R15. Il confronto termodinamico si ferma al preflight documentato.
