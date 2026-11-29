# Ripristino delle evidenze P1-R3, G48-S2 e HistoryStore-R2

Sono richiesti accesso al repository, Git LFS, `zstd` e Python ≥3.12. Eseguire i comandi in Bash. Il percorso viene scelto in una directory temporanea nuova. Per un repository con accesso via SSH sostituire l'URL HTTPS con `git@github.com:siegmound/ARCANA_WORLD.git`.

```bash
set -euo pipefail
restore_dir="$(mktemp -d)"
remote=https://github.com/siegmound/ARCANA_WORLD.git
evidence_branch=evidence/p1r3-g48s2-historyr2-20261129-new01
code_branch=r6/g36r2-fair-repair-20261127
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --single-branch --branch "$evidence_branch" "$remote" "$restore_dir/evidence"
git -C "$restore_dir/evidence" lfs install --local
git -C "$restore_dir/evidence" lfs pull origin
(cd "$restore_dir/evidence" && sha256sum -c SHA256SUMS)
git clone --single-branch --branch "$code_branch" "$remote" "$restore_dir/code"
archive_tool=experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py
python3 "$restore_dir/code/$archive_tool" extract \
  --archive "$restore_dir/evidence/p1r3_g48s2_historyr2.tar.zst" \
  --destination "$restore_dir/extracted" --report "$restore_dir/verification.json"
cat "$restore_dir/verification.json"
```

Il [receipt](receipt.json) fissa SHA256, commit e conteggio attesi. La verifica confronta l'inventario completo e l'hash di ogni file. Il bundle contiene il checkpoint restituito dai codec, l'output del restart, i log positivi e negativi, le tabelle CC0, i contratti e uno snapshot del codice.

I runner di campagna hanno percorsi assoluti FAIR e un controllo contro output sigillati. Per una nuova prova ripartire dai manifest parent e creare nuovi root di campagna e di archivio. Per il replay nativo occorrono anche l'eseguibile e l'ambiente ASPECT G46 referenziati dal risultato `C_native.json` e dal runner `history_r2.py`. L'estrazione del bundle ricostruisce dati e prove, senza lanciare ASPECT.
