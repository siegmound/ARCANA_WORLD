# ARCANA R46-I · Organizzazione, indice e custodia

20 dicembre 2026 · [Ingresso R6](../../PROJECT_LEDGER/README.md) · [Registro](../../PROJECT_LEDGER/STATUS.md) · [Ricevuta](../../experiments/r6_t0_r46i/receipt.json)

## Esito e perimetro

R46-I è una transazione amministrativa. Il ramo di lavoro r6/r46i-20261220 deriva da 277ea4fc0f919f2313a84ab12a77eb5f29dafe7d. Al preflight main puntava a 592b1651b405363373590092e133bd25569d99a5. L'unico run operativo è quello sperimentale fermo a R44. Nessun aggiornamento fisico, solver, promozione o riapertura di T0. La prossima decisione resta distinta.

[Stato esportabile](../../ARCANA_WORLD_CURRENT_STATE_R46I.md) e [stato JSON](../../CONTINUATION_STATE.json) sono viste derivate dalle transazioni di STATUS e dalle ricevute. La cronologia precedente rimane integralmente in Git. Gli indici storici e le priorità F2A-V, PRE-B0, R15 e INT10K conservano il contesto originario. Il registro [LEGACY_CLEANUP](../../PROJECT_LEDGER/LEGACY_CLEANUP.md) conserva la policy. I duplicati di eventi sono stati sostituiti da riferimenti alla bitácora. Per i vecchi testi usare il commit parent con git show e il percorso originale. L'export per la Library richiede sostituzione manuale.

## Misure di custodia

Blocchi allocati da 512 B, una sola volta per coppia device/inode. La scansione non segue i symlink né attraversa altri device. Controlli di processi visibili, registri worktree, riferimenti, alternates, collegamenti e consumer prima dell'isolamento. Le scansioni live includono file in scrittura, non costituiscono snapshot atomici del filesystem.

| Misura in B | R46-H | Prima R46-I | Dopo il lotto R46-I |
|---|---:|---:|---:|
| Campagna | 310735396864 | 310735437824 | 310157291520 |
| Albero | 573062717440 alla scansione clean | 573278851072 | 569545293824 |
| Workspace R46-I | assente | 10960896 | 82132992 |
| Checkout censiti | 15 | 15 | 13 |

Il primo conteggio di campagna mantiene il perimetro R46-H. Includendo lo staging iniziale R46-I risulta 310746398720 B. Dopo il lotto R46-I è incluso. Gli oggetti rimossi preesistenti ammontano a 3784871936 B, di cui 660938752 B in campagna. Il delta netto dell'albero per questo intervallo è −3733557248 B. La quarantena, i cloni di prova e i DB temporanei non generano credito di spazio. La misura di chiusura dopo il rilascio dello staging è separata nella [vista corrente](../../PROJECT_LEDGER/CURRENT_STATE.md).

Per il budget contare le consegne R40, R40 continuation, R41, R42, R43-S, R44, R45-C, R46-H, R46-I, i due Viewer e il checkout operativo. L'albero esteso supera il budget di 500 GB se questo fosse applicato a tutto. Riserva prudenziale di 20 GB e limite operativo di 10 GB per lo staging amministrativo. Il clone indipendente è una verifica sullo stesso dispositivo. Backup indipendente UNKNOWN.

### Pulizia PARTIAL_SHARED_HOLDS

- Due worktree puliti e raggiungibili dai ref remoti, un checkout R45-C e uno C06, ricostruiti separatamente su commit fissato. Confrontati 4212 e 49984 file per nome e SHA256. Il primo dry-run includeva per errore la directory di controllo Git del clone. Corretto il confronto dei file di lavoro prima dell'isolamento. Conservati branch e registri condivisi.
- Quindici directory pytest R46-H rigenerabili rimosse dopo test in quarantena. Lotto unico, nessun rollback necessario in questa fase. Nessuna cancellazione di raw, LFS, prove negative, cache condivise o copie di custodia. Il rollback R46-H di R34 rimane registrato.
- Conservati 31 work, 389 cache Python (76955648 B) e 13 pytest (581632 B) alla scansione. Il classificatore ereditato segnala 140 radici REVIEW_UNKNOWN, incluso il checkout in sviluppo. Il dettaglio privato distingue funzione e stato. Per sbloccarle, ottenere dal titolare una destinazione per modifiche non registrate, poi confrontare manifest e dipendenze in un ambiente isolato. Per le cache separare prima i percorsi scrivibili di ogni consumer, dimostrare la rigenerazione e ripetere i test. Preservare i due registri, i provider, gli ambienti e le copie condivise.
- R34/work/regression/job.json è identico alla copia FAIR. R40-continuation continua a leggerlo. Il selettore portabile conserva l'ordine del job e usa percorsi di test relativi del clone. Nessuna autorizzazione di rimozione del percorso di compatibilità.

## Indice e grafo

[CLI Python](../../scripts/arcana_index.py), SQLite schema 1. Il catalogo redatto in [catalog.json](../../experiments/r6_t0_r46i/catalog.json) contiene identità e digest, mai array. La rigenerazione verifica segment.json per HCH e freeze.json per oracle e schedule. Controllare prima i manifest. La vista logica separa file Git, artefatti, percorsi fisici, edge, eventi, checkpoint, prove, decisioni e documenti. Le categorie di directory sono euristiche. Le autorità R3, R4 e R5 sono separate. L'indice operativo dei report copre R40–R46-H e questa fase, senza pretendere di classificare scientificamente tutti i file storici.

| Profilo al commit 091052c6c7f3863f51567bf6167e2f1561314acd | Percorsi privati | DB B | Build s | RSS KiB |
|---|---:|---:|---:|---:|
| Campagna | 62687 | 31657984 | 12,53 | 76800 |
| Albero | 2321440 | 531042304 | 19,10 | 76800 |

51129 file Git alla misura, incluse voci sparse. Il totale cambia aggiungendo i documenti di chiusura. 8 ricevute (R40 separato dalla continuazione), 16 contenitori localizzati, 9 pivot, 149 checkpoint, 215 record temporali (44 accettazioni, 8 rifiuti e 163 eleggibilità). I rifiuti conservano le cause. I 139 crossing raggruppati sono stati ricontrollati, 135 interni analitici e 4 ai limiti. Nessun checkpoint interpolato. Le dipendenze numeriche e quelle raw hanno tipi separati. La presenza censita non implica validità del contenuto. I digest Git sono OID, le identità scientifiche restano quelle dei manifest. Il campo NOT_CHECKED evita di attribuire verifiche live al DB. I controlli SHA esterni hanno una ricevuta separata. Il DB indicizza il commit HEAD, senza includere edit locali o risolvere percorsi esterni.

Esempi su Linux con una directory privata nuova T e dalla radice del clone

```bash
index() { python scripts/arcana_index.py --db "$T/index" "$@"; }
index build --scope campaign
index update --scope campaign
index verify
index stats
index search R44 --domain R6
index search P03/P09
index search AnchorBridge
index search irreversible
index search job.json --phase R34
index search '' --field stress --fidelity RAW_EXACT
index checkpoint 1047434469304.6006
index artifact R46-H/FAIR
index dependencies R44
index restore-plan R44
index holds
index export --public > "$T/metadata.jsonl"
index export --public --csv > "$T/metadata.csv"
```

Per la vista privata usare un DB distinto con build --scope tree --inventory FILE, specificando lo stesso inventario in update e verify. search con --private comprende i percorsi, artifact ID --private mostra i locator. export --private è solo per FAIR. Lo scope riguarda il censimento privato. Le fonti Git restano complete. Ricerca FTS5 se presente e SQL letterale, ID esatto per checkpoint, hash o artefatto. La corrispondenza testuale non prova l'autorità. Ogni build crea un nuovo file sotto lock e lo sostituisce dopo validazione. Update invariato è idempotente. A inventario invariato riconcilia gli OID e ricostruisce le relazioni. A inventario diverso ricostruisce lo snapshot.

## Verifiche e riproduzione

Prima, durante e dopo isolamento sono passate 156 regressioni, 3 writer, 4 formato, 9 HCH, il controllo eventi e 18 frame HTTP su due Viewer. Il [catalogo Viewer](../../VIEWER_DATA_INDEX.md) distingue 105 ancore esposte da 149 censite. I test indice coprono anche rinomina, rimozione, fallback, ambiguità, parità export, clock esatto, cicli e dangling. Nessuna modifica dell'operatore, della storia, dei pivot o dello schedule. Le due catene continue R46-H rimangono la prova di replay, senza una nuova esecuzione di due ore.

[Restore e controlli locali](../../experiments/r6_t0_r46i/RESTORE.md). Il piano con allowlist, la ricevuta delle 17 operazioni, il grafo, le misure e gli inventari dettagliati sono privati. Il riscontro remoto riguarda solo Git e i metadati redatti. Nessun nuovo payload LFS.

### Controprove

Confrontati 149 record originali con HCH e con la vista redatta. Riscontrati contro SHA i 44 record di commit comuni e i 132 manifest dei tre rami. L'export pubblico dell'indice è identico partendo dai due perimetri privati a parità di commit. Il passaggio da 091052c6 a 59789c6c ha richiesto 1,21 s (campagna) e 5,28 s (albero) per l'aggiornamento. I file temporanei delle 156 regressioni hanno evidenziato contesa durante la rilettura degli archivi, con 200,70 s sul volume condiviso e 17,15 s con scratch separato. Entrambe le prove sono passate. I tempi dipendono dal carico concorrente.
