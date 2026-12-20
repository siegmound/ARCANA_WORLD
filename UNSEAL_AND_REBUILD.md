# Riapertura controllata ARCANA

## Recupero pubblico da GitHub

Il tag annotato arcana-portable-seal-r46i-20261220 punta alla chiusura amministrativa. Il ramo di riferimento è r6/g36r2-fair-repair-20261127. Usare un clone nuovo su Linux con Git, Git LFS, Python 3.11+ e zstd. Non usare un checkout shallow per verificare la storia. Confrontare anche il commit risolto dal tag con la ricevuta esterna di consegna.

```bash
export GIT_LFS_SKIP_SMUDGE=1
git clone https://github.com/siegmound/ARCANA_WORLD.git arcana
cd arcana
git switch --detach arcana-portable-seal-r46i-20261220
git rev-parse HEAD
git ls-remote origin 'refs/tags/arcana-portable-seal-r46i-20261220*'
git fsck --full
sha256sum -c SHA256SUMS
python3 experiments/portable_seal/check.py
python3 experiments/portable_seal/git_inventory.py
python3 experiments/portable_seal/verify_seal.py
```

Per ottenere gli estratti pubblici usare `git lfs install --local` e `git lfs fetch --all origin`. Confrontare i 53 OID del manifest tramite `python3 experiments/portable_seal/verify_seal.py --lfs`. I branch evidence contengono le singole istruzioni. Il bundle Git privato da solo non incorpora gli oggetti LFS. Le dimensioni cambieranno se il repository acquisirà nuove evidenze. Per leggere AnchorBridge usare `git show 6e39b2aac2d82a3ef71c751c9f133d4354fde9b1:R5_17_B7_A3F2_P7Q_HRAB_BUILD_HIGH_RESOLUTION_ANCHORBRIDGE.py`. I delta storici sono in experiments/portable_seal/legacy_deltas.json. Non applicarli alla linea scientifica attiva.

Il pacchetto pubblico ARCANA_PORTABLE_CORE_PUBLIC.tar.zst è un kit di avvio con istruzioni, catalogo, manifest, runtime e controlli. Va usato con il clone per risolvere i riferimenti Git. Il tag rende scaricabile anche l'intera versione del progetto. Leggere sempre il registro della sospensione prima delle guide R46-I.

## Dati privati

Prima della perdita dell'accesso, il titolare deve trasferire prioritariamente ARCANA_PORTABLE_CORE.tar.zst e poi ARCANA_RESTART_OPTIONAL.tar.zst su supporto controllato. Verificare gli SHA del manifest su quel supporto. Non rendere pubblici canone, percorsi macchina, runtime, dati o codice extra. I pacchetti sono compressi, non cifrati. Dopo aver verificato gli hash esterni, in una directory vuota per ciascun archivio usare tar --zstd -xf FILE e sha256sum -c SHA256SUMS. Verificare inventario esatto e assenza di file estranei. Consultare il README interno.

Il core privato contiene ARCANA_WORLD.bundle e LOCAL_BRANCHES.bundle. Il secondo richiede il parent 9d9a2512d5e2aca5cc3fd04010d53ac467fe9839 incluso nel primo. Il primo fotografa le ref prima del seal. Ricostruire il checkout storico su 1fdf8b86477d502318972ef73305e6ed611e17fa. Verificare prima offline. Usare esclusivamente il remoto ufficiale per recuperare gli aggiornamenti di sospensione. Non scambiare le copie di lavoro con il codice del commit.

Per T0 leggere inputs/T0/modes.json, verificare il digest e ripristinare separatamente i nomi logici indicati sotto physical_campaign/payloads. I tre nomi puntano allo stesso contenuto iniziale. Mantenere i tre rami distinti. Preservare anche inputs/R40, history e inventory. Il mapping SOURCE usa i nomi relativi di source_lock.json. I vecchi path assoluti, la dipendenza dal checkout geometrico e le radici sorelle R32/R40/R42/R44 richiedono un ambiente di compatibilità isolato. Non riutilizzare i locator privati come comandi. Per la demo Viewer usare le directory dist ripristinate, secondo il README del core.

Per l'opzionale R44 eseguire soltanto `PYTHONPATH='' python -B check_anchor.py` dalla radice estratta, con Python, NumPy e libzstd compatibili. Verificare gli SHA dei file, i tre envelope, i 78 campi e il checkpoint del registro. Il test di lettura non avvia il solver. Se manca qualunque elemento segnalare UNKNOWN_OR_BLOCKED. Il pacchetto non dimostra l'autonomia di un restart produttivo. Non ricostruire artificialmente T*.

## Condizioni di riapertura

Confrontare [lock](RUNTIME_LOCK.md), ABI, fixture, licenze e [risorse](RESOURCE_READINESS.md). Verificare il canone autoriale separatamente. Se gli input sono incompleti, recuperarli o riqualificarli prima di proseguire. Senza T* usare solo uno starter realmente recuperato dopo nuova autorizzazione. Non promettere equivalenza bitwise. Mantenere questo seal e gli hash originali immutabili. Ogni ripresa richiede una nuova transazione e un mandato distinto.
