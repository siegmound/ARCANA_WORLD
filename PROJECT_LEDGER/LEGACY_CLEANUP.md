# R46-H · Chiusura della pubblicazione · 2026-12-20

Scienza ed640442dd16f03a19cdafbcc11a413f378b1496, pulizia e freeze 4db3d08d115135066242a09448f5b3e651e0398e, evidenza Git LFS d64138f99340baafb80f35ada63409494278009c. Chiusura sul ramo r6/g36r2-fair-repair-20261127. Verifiche indipendenti completate localmente sul FAIR e dal clone remoto sull'estratto pubblico.

| Custodia | Manifest SHA256 | Archivio SHA256 |
|---|---|---|
| github | 745a2d7518c3f82b21bb454e0f0f14d767fcb0cfae6e2da42ba91796658407c2 | 607258e204cc7e301ca70d10aac30e2fe9ae454118a9e8719b63ecadc17fc95d |
| fair | e5896f13fca749b6c310f44eb219a6ca687564fb4f51183f40ef179dd4826a61 | 1e0809e0e2e1023dab9d55342a6b9e7cc961fa65c6e33571a08abcb638dee704 |

Custodia finale misurata 310735396864 B. Proiezione centrale aggiornata a 384,21 GB per 100 ka e 471,89 GB per 1 Ma. Il profilo lean supera 500 GB già a 21 Ma. Nessuna autorizzazione di prosecuzione. R44 r6checkpoint_ad7337d039d61a10f3bf31901e5e0a091521454648da8a0d9a12d8d76eea80be rimane l'ultimo checkpoint operativo. Preservare CANON_R_G_SCOPE PASS e T0-R-D CLOSED_1_OF_8. Non attivare M01 o WORLD_HISTORY.

# R46-H · Verifica scientifica e ripristino · 2026-12-20

Completate due catene continue su 43 transizioni R44 e tre rami, 258 confronti di transizione, più il ponte di ingresso. PASS per lo schedule registrato, PARTIAL sul controller. Conservare il raw, incluse tutte le evidenze negative. Tre lotti hanno liberato 175909875712 B preesistenti. Ramo evidence/r6-t0-p1r46h-20261220-new01, commit d64138f99340baafb80f35ada63409494278009c. Clone indipendente con cache LFS inizialmente vuota, fsck, confronto dei 22 file e riproduzione delle proiezioni riusciti. FAIR privato con 283 file e nove pivot verificati. Vedere docs/arcana/R6_R46H_CAUSAL_HISTORY_20261220.md ed experiments/r6_t0_r46h/receipt.json. Nessuna autorizzazione di avanzamento oltre il checkpoint R44 a 33191,195442765 anni. Nessuna attivazione di M01 o WORLD_HISTORY. CANON_R_G_SCOPE PASS e T0-R-D CLOSED_1_OF_8.

# R46-H · Primo lotto e verifica storica · 2026-12-20

Ramo isolato r6/r46h-20261220 da b323cb9d20c35f38b947cc9394337ac5bbc9d58e. Conservare il checkpoint R44 ad7337d0… a 33191,195442765 anni. Nessuna autorizzazione di avanzamento. Primo piano annullato automaticamente perché il runner richiede R34/work/regression/job.json. Piano rivisto 5d338303049565932bb396afea338316537f076d109a2ddadfc2753647146b3f, 103 duplicati verificati e 10 checkout detached rimossi, 44647301120 byte allocati. Le prove prima e durante l’isolamento confermano 156 regressioni, 3 writer, 4 formato, 18 frame, replay dei tre rami e 132 stati. Ricevute private in ARCANA_R46H/work/batch-a. In corso il controllo delle ulteriori copie e del replay senza reiniezioni. Non ripetere la pulizia. CANON_R_G_SCOPE PASS, T0-R-D CLOSED_1_OF_8, WORLD_HISTORY e M01 invariati.

# R45-C · Pubblicazione e ripristino Git LFS · 2026-12-20

L'autore ha autorizzato la pubblicazione. Il blocco riportato nella precedente chiusura locale è risolto. Su siegmound/ARCANA_WORLD, ramo evidence/r6-t0-p1r45c-20261220-new01, il commit 64e3a39e1b8e5576a9d838321f0b0db64e762d85 contiene i 30 file derivati. Clone indipendente con cache LFS inizialmente vuota, fsck e tutti gli SHA256 verificati. Proiezioni JSON riprodotte bit per bit con la misura locale di custodia. Il FAIR completo e gli inventari privati restano locali.

Scienza 47ccd363da616ec974d95f8cace988d3ff56dad4, pulizia 9f9d064b33b1d72043efc17c0f0b4b85b8f16357, chiusura locale e41758a2b9a8af784ca5fb03efb51911f5c5a025. Vedere experiments/r6_t0_r45c/receipt.json. CODEC_PARTIAL sul sottoinsieme provato. Conservare il formato R44 e attendere autorizzazione distinta per la prosecuzione fisica. Clock fermo a 33191,195442765 anni giuliani. CANON_R_G_SCOPE PASS, T0-R-D CLOSED_1_OF_8, WORLD_HISTORY e M01 invariati.

# R45-C · Verifica locale conclusa · 2026-12-20

Arresto R44 preservato a 33191,195442765 anni giuliani. Nessun nuovo istante fisico. Attendere nuova autorizzazione prima della prosecuzione. CANON_R_G_SCOPE PASS, T0-R-D CLOSED_1_OF_8, WORLD_HISTORY e M01 invariati. Restano 149 checkpoint, 44 storie ereditate, tre modalità e tutta l'evidenza negativa.

Pulizia 9f9d064b33b1d72043efc17c0f0b4b85b8f16357, scienza 47ccd363da616ec974d95f8cace988d3ff56dad4. FAIR verificato con 154 file e 33 istanze ripristinate. Estratto derivato di 30 file preparato in 64e3a39e1b8e5576a9d838321f0b0db64e762d85. Controllo automatico di pubblicazione sospeso in attesa di autorizzazione specifica per dati e branch. Nessuna verifica remota R45-C dichiarata.

CLEANUP_PASS entro il perimetro di campagna. Liberati 10,224 GB preesistenti. Rimossi anche 5,460 GB di staging temporaneo della nuova campagna. La custodia R40–R45-C inclusi worktree e Viewer è circa 404,50 GB dopo i nuovi prodotti, picco circa 409,96 GB. Archivio e ripristino indipendente locale R45-C conservati. CODEC_PARTIAL, mantenere gli originali. 100 ka condizionale, 1 Ma solo nel profilo leggero, 21 e 210 Ma oltre il budget. Ricevuta experiments/r6_t0_r45c/receipt.json, istruzioni experiments/r6_t0_r45c/README.md, rapporti docs/arcana/R6_R45C_STORAGE_20261220.md e docs/arcana/R6_R45C_ENTROPY_20261220.md.

# R45-C · Misure storiche · 2026-12-20

CODEC_PARTIAL sul sottoinsieme, CODEC_NO_GAIN nello stress raw. Non sostituire R44. Nove ancore verificate, 132 verifiche di geometria con due eccezioni conservate integralmente. Quattro replay su tre rami e replay numerico finale esatti. Il profilo centrale è condizionale a 100 ka e supera il budget a 1 Ma. Blocco anche leggero a 21 e 210 Ma. Rapporto docs/arcana/R6_R45C_STORAGE_20261220.md e analisi docs/arcana/R6_R45C_ENTROPY_20261220.md. Istruzioni experiments/r6_t0_r45c/README.md. Chiusura della custodia e verifica remota ancora da registrare. Nessuna prosecuzione fisica.

# R45-C · Consolidamento verificato · 2026-12-20

CLEANUP_PASS entro il perimetro R40–R44, due Viewer e worktree attivo. Confronto di sei archivi FAIR con ricevute, manifest e ripristini. Rimossi 18 duplicati, 17 directory di test e una cache dopo quarantena. Allocazione da 403550236672 a 393326727168 B, recupero 10223509504 B. I riferimenti Git e LFS condivisi, gli originali, le esecuzioni con evidenza unica e le dipendenze Viewer restano protetti. Piano e comandi di recupero in FAIR R45-C, file reviewed.json. I 156 test, tre fixture writer, 18 frame e replay finale su tre rami coincidono prima e dopo isolamento.

Il checkpoint R44 ad7337d0 resta fermo a 33191,195 anni. CANON_R_G_SCOPE PASS, T0-R-D CLOSED_1_OF_8, WORLD_HISTORY e M01 invariati. Passo successivo limitato alla qualificazione dello storage. Nessuna autorizzazione di avanzamento. Vedere experiments/r6_t0_r45c/README.md.

# Audit documenti legacy e proposta di pulizia
**Stato:** prima ricognizione, non autorizza cancellazione indiscriminata. La precedente wave C0 ha già rimosso in sicurezza molte centinaia di entrypoint inutilizzati; vedere `docs/arcana/C0_E_CLEANUP_LEDGER.md`, `docs/arcana/CLEANUP_POLICY.md`, `docs/arcana/LEGACY_ARCHIVE_MAP.md`.

## Superfici che confondono la continuazione
| Path | Osservazione al commit df670c8 | Disposizione |
|---|---|---|
| `docs/arcana/ARCANA_CURRENT_STATE.md` | titola PRE-B0 e dice che B0 è prossimo, mentre B0/B6 sono già documentati e F2A-V è l'attività attuale | **SUPERSEDED_OPERATIONAL**; sostituire con pointer a `PROJECT_LEDGER/STATUS.md`, ma recuperabilità Git storica |
| `docs/arcana/ARCANA_BOOTSTRAP.md` | legge il vecchio current-state e parla PRE-B0 | **SUPERSEDED_ENTRYPOINT**; aggiornare il pointer, conservare procedure tecniche ancora valide come storico |
| `README.md`, `ARCANA_WORLD_CURRENT_STATE.md` | rinviano allo stato PRE-B0 | puntare alla nuova cartella |
| `R6_SHELLSET_FAIR_RUNTIME_QUALIFICATION.json` | evidenza parallela upstream di successo | **KEEP_AUTHORITY/EVIDENCE**, mai cancellare perché apparentemente legacy |
| `R3/R4/R5` authority/results, manifests, `outputs/`, `local_runs/`, `SIMULATION_RESULTS/` | consumer e valore scientifico variabili | `REVIEW_UNKNOWN`, conservare senza audit file-by-file |
| `ARCANA_EXECUTION_REFERENCE_INDEX.*` | navigation aggregata, potenzialmente stale | `KEEP_REFERENCE`; non usarla come stato o seal |

## Policy per la prossima cleanup wave
1. Inventario dei candidati con percorsi esatti; no delete per semplice prefisso/età.
2. Verificare usi in `src/`, `scripts/`, `tests/`, contracts, manifests, provider bindings, hard anchors, license e ricostruibilità.
3. Per ogni candidato: `KEEP_RUNTIME`, `KEEP_AUTHORITY`, `KEEP_REUSABLE`, `KEEP_REFERENCE`, `DELETE_OBSOLETE`, `DELETE_SUPERSEDED`, `DELETE_TEMPORARY`, `REVIEW_UNKNOWN`.
4. Eseguire test/links e controllare diff e hash; conservare nel ledger path e reason, commit prima/dopo, mezzi per `git show` o recovery; nessuna modifica alle evidenze immutabili.
5. Solo allora eliminare file `DELETE_*`; gli `UNKNOWN` restano. Non imporre un dump di migliaia di file come contesto di nuova chat.

**In questa prima modifica del ledger:** nessun file legacy scientifico viene cancellato. I documenti di navigazione obsoleti possono essere reindirizzati con pointer senza alterare contratti o file di evidenza.
