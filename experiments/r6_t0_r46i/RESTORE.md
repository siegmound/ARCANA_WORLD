# Ripristino amministrativo R46-I

Usare un clone pulito del ramo r6/g36r2-fair-repair-20261127, con gli oggetti Git locali. Non occorre il download LFS per l'indice. Controllare il commit esternamente. Dalla radice con Python 3.11+ su Linux e una directory temporanea nuova T eseguire

```bash
sha256sum -c experiments/r6_t0_r46i/SHA256SUMS
python scripts/arcana_index.py --db "$T/index" build
python scripts/arcana_index.py --db "$T/index" verify
python scripts/arcana_index.py --db "$T/index" export --public > "$T/metadata.jsonl"
bash experiments/r6_t0_r46i/portable.sh "$T/qa"
```

Per le prove usare l'ambiente scientifico R6. Il selettore conserva l'ordine dei 12 test nel job R34, estratti da argv eliminando il prefisso macchina fino a tests/. Il consumer regress.sh di R40-continuation mantiene il job di compatibilità R34 e la copia FAIR identica. Non spostarlo. Le procedure attive e i dati unici rimangono in custodia.

In FAIR verificare l'archivio amministrativo con receipt.json, estrarre in una directory vuota e controllare MANIFEST.sha256 dalla radice estratta. custody_after_paths.csv.gz alimenta build --inventory FILE --scope tree. La vista privata appartiene al dispositivo della scansione. Non ripetere piani di cancellazione. Per controllare le fonti originali usare verify_parent.py con la radice della consegna R46-H e una directory nuova, poi extract.py con la radice del work R46-H verificato e il result.json di guard-transfer R44. Confrontare stdout con catalog.json. Il catalogo HCH è vincolato da segment.json, il catalogo originale R44 da freeze.json.

Per il cold restore consultare [R46-H](../r6_t0_r46h/RESTORE.md) e [R44](../r6_t0_r44/RESTORE.md). Verificare sempre manifest, inventario e SHA prima dell'uso. Solo la custodia FAIR contiene il raw. L'indice non conferisce autorità a rieseguire solver, replay o pulizia.
