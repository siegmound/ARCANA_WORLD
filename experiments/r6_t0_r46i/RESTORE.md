# Ripristino amministrativo R46-I

Usare un clone pulito del ramo r6/g36r2-fair-repair-20261127, con gli oggetti Git locali. Non occorre il download LFS per l'indice. Controllare il commit esternamente. Dalla radice con Python 3.11+ su Linux e una directory temporanea nuova T eseguire

```bash
sha256sum -c experiments/r6_t0_r46i/SHA256SUMS
python scripts/arcana_index.py --db "$T/index" build
python scripts/arcana_index.py --db "$T/index" verify
python scripts/arcana_index.py --db "$T/index" export --public > "$T/metadata.jsonl"
bash experiments/r6_t0_r46i/qa.sh "$T/qa"
```

Per le prove usare l'ambiente scientifico R6. Il selettore conserva l'ordine dei 12 test nel job R34, estratti da argv eliminando il prefisso macchina fino a tests/. Il consumer regress.sh di R40-continuation mantiene il job di compatibilità R34 e la copia FAIR identica. Non spostarlo. Le procedure attive e i dati unici rimangono in custodia.

In FAIR verificare l'archivio amministrativo con receipt.json, estrarre in una directory vuota e controllare MANIFEST.sha256 dalla radice estratta. custody_after_paths.csv.gz alimenta build --inventory FILE --scope tree. La vista privata appartiene al dispositivo della scansione. Non ripetere piani di cancellazione. Per controllare le fonti originali usare verify_parent.py con la radice della consegna R46-H e una directory nuova, poi extract.py con la radice del work R46-H verificato e il result.json di guard-transfer R44. Confrontare stdout con catalog.json. Il catalogo HCH è vincolato da segment.json, il catalogo originale R44 da freeze.json.

Per il cold restore consultare [R46-H](../r6_t0_r46h/RESTORE.md) e [R44](../r6_t0_r44/RESTORE.md). Verificare sempre manifest, inventario e SHA prima dell'uso. Solo la custodia FAIR contiene il raw. L'indice non conferisce autorità a rieseguire solver, replay o pulizia.

## Controlli ripetibili

```bash
python experiments/r6_t0_r46i/render.py --check
python experiments/r6_t0_r46i/validate.py
python -m pytest -q -p no:cacheprovider experiments/r6_t0_r46i/test_index.py
```

Per le prove software in ambiente R6, eseguire anche i test test_r44_restart_writer.py in tests, test_pack.py in experiments/r6_t0_r45c e test_history.py in experiments/r6_t0_r46h. L'integrazione check.sh richiede il layout FAIR e le variabili H (work R46-H) e F (radice del restore R44). Non usare staging già esistenti. archives.py confronta in sola lettura i contenitori delle otto consegne con le ricevute originali. La radice di riferimento è la directory che contiene il checkout e le consegne. I dati pubblici non contengono locator di macchina.

R46-I è un commit amministrativo su Git. Verificare anche la revisione di chiusura con git ls-remote origin refs/heads/r6/g36r2-fair-repair-20261127 e git rev-parse HEAD. La ricevuta pubblicata distingue la misura del lotto dal rilascio degli strumenti temporanei. Gli hash delle viste sono esterni ai rispettivi file per evitare autoriferimenti.

In custodia autenticata, `python experiments/r6_t0_r46i/verify_lineage.py "$F" "$H"` confronta il catalogo originale R44, la vista HCH e i metadati pubblici. Verifica gli hash dei 44 record comuni e dei 132 manifest causali dei tre rami. Il confronto non scrive negli archivi.
