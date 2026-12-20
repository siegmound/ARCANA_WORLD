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

# R44 — Chiusura e pubblicazione verificata — 2026-12-19

PARTIAL_SUCCESSOR_QUALIFIED_LAST_ACCEPTED_ANCHOR; 33191.195442764991 anni cumulativi. Arresto sicuro su richiesta dell'autore. Checkpoint r6checkpoint_ad7337d039d61a10f3bf31901e5e0a091521454648da8a0d9a12d8d76eea80be, 44 nuovi checkpoint, 149 complessivi, tre rami conservati. P03/P09 continuum condizionale e precedenti crossing preservati, modello per coppia ratificato e qualificato. Risultati scientifici 541a281dfdfda3c02c8518921230e791a9adabfb, evidenza Git LFS a6375c9c44945235fed96b69b187f4bc15be5b3c, FAIR locale 11509 file, estratto GitHub 43 file. Ripristino indipendente PASS e 156 regressioni remote. Nessuna ulteriore esecuzione fisica in corso o autorizzata dalla richiesta di arresto. CANON_R_G_SCOPE PASS, T0-R-D CLOSED_1_OF_8, WORLD_HISTORY/M01 = 0.

- docs/arcana/R6_AUTONOMOUS_GLOBAL_PHYSICAL_EVOLUTION_R44_20261218.md
- docs/arcana/R6_R44_PERFORMANCE_DIAGNOSIS_20261218.md
- experiments/r6_t0_r44/receipt.json
- experiments/r6_t0_r44/RESTORE.md

---

# R44 — Ripresa ottimizzata per coppia SOURCE — 2026-12-18

Pausa su richiesta a 27881.452316626066 anni, 25 nuovi checkpoint, 75 stati verificati e replay indipendente PASS. Diagnosi mediana R42 650.66 anni/passo, R44 per-edge 25.31 anni/passo, 439 crossing residue. Ratificata la prima crossing per coppia, successive preadjudicate analiticamente con bracket e condizioni conservative. Preflight supporti 1:3 e 0:10 PASS. Primo nuovo step raggruppato e replay a bit numerici PASS; clock corrente 27925.269772026048, ultimo checkpoint r6checkpoint_2acdcb1187d094f5af58c869b9995d1de5f6a43242f935a7da81ac55cedf314d, checkpoint nuovi 26. Writer Zstd1 qualificato e adottato; proiezione ibrida più lenta conservata come prova negativa. Campagna in corso entro budget residuo. CANON_R_G_SCOPE PASS, T0-R-D CLOSED_1_OF_8, WORLD_HISTORY/M01 = 0.

- docs/arcana/R6_R44_PERFORMANCE_DIAGNOSIS_20261218.md
- experiments/r6_t0_r44/RESTORE.md

---

# R44 — Gate intermedio in corso — 2026-12-18

Stato sperimentale condizionale autorizzato: clock 27162.211442421820 anni, 8 checkpoint ammessi, ultimo r6checkpoint_d6e6ae211728e0f9dc534b86930ac8486572c46d69b6476783e5de61364f6c42. Campagna in corso con budget cumulativo di 4h. Custodia R40–R43-S verificata, P03 driver esterno finito e P09 continuum condiviso ratificati, nessuno split. Replay R42 e primo step R44 PASS; correzioni GPE/endpoint con gate invariati e kernel esteso nativo verificato bit numerici. Preservati tutti i rifiuti. CANON_R_G_SCOPE PASS, T0-R-D CLOSED_1_OF_8, WORLD_HISTORY/M01 = 0. Prossimo gate: continuare solo fino ai criteri R44 e sigillare risultato effettivo.

- experiments/r6_t0_r44/RESTORE.md

---

# R43-S — Storage storico causale — 2026-12-18

R43-S: qualificazione storage e replay della storia fisica globale R42 a 27123.405156307 anni, SOURCE_EVENT_GATE conservato. 165 stati branch ricostruiti byte per byte e 165 transizioni branch riprodotte con bit numerici identici. Sette anchor MSRS Morton conservano 2190758487 byte compressi, custodia originale e 105 checkpoint preservati. Obiettivo progettuale 210 Ma con cadenza storica variabile e UNKNOWN esplicito, proiezioni condizionali. Evidenza ea28572d12bf0abcb9961f7d46c28a39eb134df0, pubblicazione PASS_INDEPENDENT_RESTORE. Archivio FAIR locale (9355 file), estratto Git LFS revisionato (35 file). CANON_R_G_SCOPE PASS, T0-R-D CLOSED_1_OF_8, nessun avanzamento WORLD_HISTORY o M01. Commit scientifico pubblicato 4fc19890141554e9bda657b6a2c4bfc713026eec.


- docs/arcana/R6_HISTORICAL_STORAGE_R43S_20261218.md
- experiments/r6_t0_r43s/receipt.json
- experiments/r6_t0_r43s/RESTORE.md

---

# R42 — Backbone fisico globale — 2026-12-18

R42: continuazione della storia fisica globale sperimentale R41 fino a 27123.405156307 anni cumulativi. SOURCE_EVENT_GATE. Checkpoint r6checkpoint_e1a741fb020b79f9d85766ffaef19a1beb131487328b76a69caeb6fd2d9dfdd9. Tre rami conservati, 55 slab ammessi e 3 rifiutati, 156 regressioni locali. CPU multicore qualificata, archivio indicizzato content-addressed e contratto di trasferimento spaziale verificati. Evidenza 90c768860738c175ff608dbe4d1a3d281670c440, pubblicazione PASS_INDEPENDENT_RESTORE. Archivio FAIR locale (9654 file), estratto Git LFS revisionato (53 file). CANON_R_G_SCOPE PASS, T0-R-D CLOSED_1_OF_8, nessun avanzamento WORLD_HISTORY o M01. Commit scientifico pubblicato e31874f3e0c04d9bb14d38a2b31b1ae9a60444db.


- docs/arcana/R6_AUTONOMOUS_GLOBAL_PHYSICAL_EVOLUTION_R42_20261218.md
- experiments/r6_t0_r42/receipt.json
- experiments/r6_t0_r42/RESTORE.md

---

# R41 — Continuazione fisica globale — 2026-12-18

R41: continuazione della storia fisica globale sperimentale R40 fino a 1000.000000000 anni cumulativi. TARGET_COMPLETE. Checkpoint r6checkpoint_701bfb3ec87b77cb00bc996b637f5c805d4b187ebf0acd2a2edfb0bbc31c71ac. Tre rami conservati, 36 slab ammessi e 1 rifiutati, 156 regressioni locali. Evidenza 5e465d81f055be48ee3c28f2a02aef0f7858e05f, pubblicazione PASS_INDEPENDENT_RESTORE. Archivio FAIR locale (560 file), estratto Git LFS revisionato (24 file). CANON_R_G_SCOPE PASS, T0-R-D CLOSED_1_OF_8, nessun avanzamento WORLD_HISTORY o M01. Commit scientifico pubblicato 05616fe21ee36fb38993dfc7addccae13a0d590d.


- docs/arcana/R6_AUTONOMOUS_GLOBAL_PHYSICAL_EVOLUTION_R41_20261218.md
- experiments/r6_t0_r41/receipt.json
- experiments/r6_t0_r41/RESTORE.md

---

# R40 — Dieci anni fisici globali — 2026-12-18

R40 continuazione conserva 223 file FAIR e 27 file derivati revisionati via Git LFS. Receipt vincola SHA256, cronologia globale sperimentale e ultimo checkpoint.

[Chiusura](../docs/arcana/R6_AUTONOMOUS_GLOBAL_PHYSICAL_EVOLUTION_R40_CONTINUATION_20261218.md) · [Receipt](../experiments/r6_t0_r40_continuation/receipt.json) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/6e9e7b013b93cfb360ba3ce0aca029e061b30370) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/95fed5c8e1b213e1d20640e1a01fb5dfc7dbc851)

---

# R40 — Primo anno fisico globale — 2026-12-18

R40 originale pubblicato e ripristinato. La continuazione conserva lo storico globale sperimentale e i tre rami nel checkpoint annuale; evidenze complete in preparazione durante la continuazione.

[Rapporto in corso](../docs/arcana/R6_AUTONOMOUS_GLOBAL_PHYSICAL_EVOLUTION_R40_CONTINUATION_20261218.md)

---

# R40 — Qualifica fisica globale parziale — 2026-12-18

FAIR locale 65 file e estratto revisionato 14 file, inventari esatti verificati. Manifest FAIR b247c6c1bf21ce88f0235e29ed7cb2502ba4c72a7bae88437804fea5089c1e45. Receipt R40 con dati, esiti e hash.

Pubblicazione R40 autorizzata e completata. Ripristino Git LFS indipendente dei 14 file esatti, replay bitwise dei sei payload statici e 156 regressioni PASS. [Evidenza GitHub](https://github.com/siegmound/ARCANA_WORLD/tree/f546ad12ead95baa6c890229192627534c7c8237).

[Rapporto](../docs/arcana/R6_AUTONOMOUS_GLOBAL_PHYSICAL_EVOLUTION_R40_20261218.md) · [Receipt](../experiments/r6_t0_r40/receipt.json) · [Replay](../experiments/r6_t0_r40/RESTORE.md)

---

# R39 — Scalabilità spaziale e temporale — 2026-12-18

R39 conserva 1007 file FAIR e 21 file revisionati via Git LFS. Report e receipt vincolano SHA256, criteri, lineage e proiezioni.

[Chiusura](../docs/arcana/R6_SPATIAL_TEMPORAL_SCALABILITY_R39_20261218.md) · [Receipt](../experiments/r6_t0_r39/receipt.json) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/15f3263b4dcc2ba85c3b34ac632a7115d8e1db03) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/963b36de936da1537685819c2d2feac15b509141)

---

# R38 — Continuazione temporale adattiva — 2026-12-18

R38 conserva 109 file FAIR e 13 file revisionati via Git LFS. Receipt vincola gli SHA256, le identità e lo stato della pubblicazione.

[Chiusura](../docs/arcana/R6_ADAPTIVE_TEMPORAL_CONTINUATION_R38_20261218.md) · [Receipt](../experiments/r6_t0_r38/receipt.json) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/05189abf8029ccf59f0c68d6414f3f40d84a2648) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/1ba66cceb9704e164d8cf3ae0fb77e3295595608)

---

# R37 — Primo T2 regionale — 2026-12-18

R37 conserva 61 file FAIR e 13 rapporti di estratto Git LFS. Receipt vincola SHA256, storia, T0/T1/T2 e verifica indipendente.

[Chiusura](../docs/arcana/R6_PHYSICAL_REGIME_AND_FIRST_REGIONAL_T2_R37_20261218.md) · [Receipt](../experiments/r6_t0_r37/receipt.json) · [Evidenze Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/147104ff05bb3f948dbec645df085422d38f1a45) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/b2c04e6f0bdb7f7440a784a4f1c738705a644ea2)

---

# R36 — Qualifica costitutiva nonlineare — 2026-12-18

R36 conserva 23 file FAIR in custodia locale, manifest 44c6e77d6b9f450e1c6f22190db53df0a6fcc47ce7536e1d5209c076d88eca95. Receipt con SHA256, esiti, identità e replay locale.

[Chiusura](../docs/arcana/R6_NONLINEAR_CONSTITUTIVE_CLOSURE_R36_20261218.md) · [Receipt](../experiments/r6_t0_r36/receipt.json)

---

# R35 — Inizializzazione fisica originale — 2026-12-18

R35 conserva 207 file FAIR in custodia locale, manifest 83f6d260d9802be0d2e685462d203ac130eb371ba0efbfa3f2de33efa08c9f8c. Receipt con SHA256, esiti e identità. Nessuna pubblicazione R35.

[Chiusura](../docs/arcana/R6_ORIGINAL_PHYSICAL_INITIALIZATION_R35_20261218.md) · [Receipt](../experiments/r6_t0_r35/receipt.json)

---

# R34 — Chiusura fisica accoppiata — 2026-12-18

R34 conserva 272 file FAIR e 13 di estratto Git LFS. Il receipt vincola gli hash, le identità native, i tentativi e il ripristino.

[Chiusura](../docs/arcana/R6_COUPLED_PHYSICAL_CLOSURE_R34_20261218.md) · [Receipt](../experiments/r6_t0_r34/receipt.json) · [Ripristino](../experiments/r6_t0_r34/RESTORE.md) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/c1a0192148298a5ba2bd7ad2cb86a311a8fcd9dd) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/2d71de118fd4648feaf8afa5288a6acb42a0cc2a)

---

# R33 — Primo avanzamento fisico regionale — 2026-12-18

R33 conserva 217 file FAIR e 13 in GitHub LFS. Il receipt vincola gli SHA256 degli archivi, i tentativi e le identità pubblicate.

[Chiusura](../docs/arcana/R6_FIRST_REGIONAL_PHYSICAL_EVOLUTION_R33_CLOSURE_20261218.md) · [Receipt](../experiments/r6_t0_r33/receipt.json) · [Ripristino](../experiments/r6_t0_r33/RESTORE.md) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/9fd8e48ab8a54ee63cbaa3c7d5d9b99034c98bd2) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/4a50fd87689fe5a4d4bc9be97b5f73159bfaa6c4)

---

# R32 — Primo avanzamento fisico regionale — 2026-12-18

R32 conserva 174 file FAIR e 13 in GitHub LFS. Il receipt vincola gli SHA256 degli archivi e le identità pubblicate.

[Chiusura](../docs/arcana/R6_FIRST_WORLD_EVOLUTION_READINESS_R32_CLOSURE_20261218.md) · [Receipt](../experiments/r6_t0_r32/receipt.json) · [Ripristino](../experiments/r6_t0_r32/RESTORE.md) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/5f99c4498704b2fced92b66b22af0a125d236cc4) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/ba8ba8e78d26c684c163bc670d4b46bc2e40dc43)

---

# R31 — Geometria conforme, massa nativa e ammissione climatica geografica — 2026-12-12

R31 conserva 637 file FAIR e 19 nell’estratto GitHub. I quattro digest e le identità pubblicate sono nel receipt.

[Chiusura](../docs/arcana/R6_CONFORMING_GEOMETRY_NATIVE_MASS_GEOGRAPHIC_CLIMATE_R31_CLOSURE_20261212.md) · [Receipt](../experiments/r6_t0_r31/receipt.json) · [Ripristino](../experiments/r6_t0_r31/RESTORE.md) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/220ceb2bdcc94e1312418943944a17ebae34a42c) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/3abdf98e5b8b0c5ef5ea444b4f70c7f2f7fea1eb)

---

# R30 — Clima temporale, geometria adattiva e consumer fisici — 2026-12-12

R30 contiene 797 file FAIR e 20 file nell’estratto GitHub, con manifesti e SHA256 nel receipt.

[Chiusura](../docs/arcana/R6_TEMPORAL_CLIMATE_ADAPTIVE_PHYSICAL_READINESS_R30_CLOSURE_20261212.md) · [Receipt](../experiments/r6_t0_r30/receipt.json) · [Ripristino](../experiments/r6_t0_r30/RESTORE.md) [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/edb69c100a8b1556832b264c037f78b350b6edd0) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/e00568e94581f2c13caa19df58d611c3b9e1c35a)

---

# R29 — Meccanica adattiva, parità di restart e consumer fisici — 2026-12-12

La custodia R29 ripristinata contiene 945 file FAIR e 19 file nell’estratto GitHub revisionato. Il receipt registra manifesti, archivi, verifiche e ripristino LFS da cache vuota.

[Chiusura](../docs/arcana/R6_ADAPTIVE_MECHANICS_RESTART_PHYSICAL_READINESS_R29_CLOSURE_20261212.md) · [Receipt](../experiments/r6_t0_r29/receipt.json) · [Ripristino](../experiments/r6_t0_r29/RESTORE.md) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/101b07f02a75e8a3e56d9c0dc7a456ae3a3ba791) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/0798fd977acf27085cb56ce8a72eef52b20191d1)

---

# R28 — Scalabilità provider e ammissione fisica — 2026-12-11

Custodia FAIR di 1429 file ed estratto GitHub LFS di 18 file. Manifest FAIR `fcde38d8516de3a1b7ae1f87bb7ffdd24f4f3479bd20901eb2b991311c22abc2`, GitHub `7fc46f131d5f7352514964252a9676439d5c8e7769b9aec3cfde996a83dd6785`. Dodici report coincidono. Il ripristino LFS da cache vuota ha verificato ogni SHA256. Replay scientifico offline registrato nel receipt.

[Chiusura](../docs/arcana/R6_SCALABLE_PROVIDER_PHYSICAL_ADMISSION_R28_CLOSURE_20261211.md) · [Receipt](../experiments/r6_t0_r28/receipt.json) · [Ripristino](../experiments/r6_t0_r28/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/3f87a799f3390e36e0378b100ba6ebdc2a510367)

---

# R27 — Correzione provider, conservazione nativa ed energia T0 — 2026-12-11

FAIR con 715 membri e GitHub LFS con 14 membri. Manifest FAIR `231fe632aeb0a81ce763ed92e9de10ad7201e33d6537222b326e99d837b78489`, manifest GitHub `4a14d5dd86d66e14255c5691b6eeec0e8ca7e0efa3f24724433447cf19e031a3`. Dieci report sono identici tra gli archivi. Il replay FAIR riproduce byte per byte i tre report ASPECT, ExoPlaSim e NEMO.

[Chiusura](../docs/arcana/R6_PROVIDER_CORRECTION_T0_R27_CLOSURE_20261211.md) · [Receipt](../experiments/r6_t0_r27/receipt.json) · [Ripristino](../experiments/r6_t0_r27/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/3a0b8bc79579c26d72d8f56d039cdc6ea1834674)

---

# R26 — Discriminatori nativi e termodinamica T0 — 2026-12-11

Nuova custodia FAIR di 387 file e GitHub LFS di 17 file. Manifest FAIR `17635f002e2a811ae3e43b2c685c4fe15141c2a7813ad5e4d21c5483e05000de`, GitHub `8e72ab6c555914d1e0e12e7f416f305194fb68edcc3d350d914d2e1770bbbc5a`.

[Chiusura](../docs/arcana/R6_NATIVE_DISCRIMINATORS_T0_R26_CLOSURE_20261211.md) · [Receipt](../experiments/r6_t0_r26/receipt.json) · [Ripristino](../experiments/r6_t0_r26/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/e8fe7dfd8ea2ec8a9710d2ae88c761868218f6bd)

---

# R25 — Fattibilità T0 e qualificazione provider — 2026-12-11

I 77 file FAIR e i 14 file dell’estratto GitHub sono verificati per inventario e SHA256. L’estratto è ripristinato da clone fresco Git LFS. Manifest FAIR `166b8b2d9bba27d706e4d92d84c0ad487fb02d1d4b878ff4a78caeb201c0d967`, GitHub `d8161b48d1f76937d3e8f5348b1d85285165bf41bb7b818f33bf43896b04ebad`.

[Chiusura](../docs/arcana/R6_PROVIDER_T0_R25_CLOSURE_20261211.md) · [Receipt](../experiments/r6_t0_r25/receipt.json) · [Ripristino](../experiments/r6_t0_r25/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/dff6f07bb7894fa1e01737131c587d3b50b3ab12)

---

# R24 — Qualificazione discreta e review T0 — 2026-12-11

R24 conserva 104 file FAIR e 28 file nel bundle GitHub verificato da clone LFS fresco. I cinque report offline coincidono byte per byte e 156 test passano.

[Chiusura](../docs/arcana/R6_DISCRETE_PROVIDER_T0_R24_CLOSURE_20261211.md) · [Receipt](../experiments/r6_t0_r24/receipt.json) · [Ripristino](../experiments/r6_t0_r24/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/c20f0cdcb3a7ee467344920a7b2f332c14380ea8)

---

# R23 — Pubblicazione GitHub verificata — 2026-12-11

Estratto pubblico R23 su GitHub LFS, commit 3725746cec00eb9b98bbb57dd814f21bc2bf54b3. Manifest SHA256 c9de5b343a2b6a16bf566490e3e6f13662f1bfc7362035cbfd0fdf97b3109277. Archivio SHA256 7f99938d47d6d583a6777d4ad8e75b1f588c54aa4ceb0c758d4ab8b789893093. Custodia FAIR separata.

[Chiusura](../docs/arcana/R6_PROVIDER_DIAGNOSTICS_T0_R23_CLOSURE_20261210.md) · [Receipt](../experiments/r6_t0_r23/receipt.json) · [Ripristino](../experiments/r6_t0_r23/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/3725746cec00eb9b98bbb57dd814f21bc2bf54b3)

---

# R23 — Diagnostica provider e review T0 — 2026-12-10

Campagna R23 FAIR, archivio con 162 file e 155 test passati. Ripristino da un nuovo clone Git LFS locale verificato. Upload GitHub bloccato dalla revisione automatica del trasferimento.

[Chiusura](../docs/arcana/R6_PROVIDER_DIAGNOSTICS_T0_R23_CLOSURE_20261210.md) · [Receipt](../experiments/r6_t0_r23/receipt.json) · [Ripristino](../experiments/r6_t0_r23/RESTORE.md)

---

# Stato corrente — R22 ASPECT e autorità T0 — 2026-12-10

R22 conserva 261 file, fra cui assembly originale ASPECT, audit traccia, due livelli NEMO, primo passo post-restart ExoPlaSim e checkpoint/evento di scambio manufactured.

[Chiusura](../docs/arcana/R6_NATIVE_ASPECT_T0_R22_CLOSURE_20261210.md) · [Receipt](../experiments/r6_t0_r22/receipt.json) · [Ripristino](../experiments/r6_t0_r22/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/229ebe47c2e76ed4c6274bdaa50d7833eb6e838d/MANIFEST_RECEIPT.json)

---

# Stato corrente — R21 continuità climatica e NEMO Ocean — 2026-12-09

Campagna R21. Manifest immutabile con 430 file. Include checkpoint e prodotti nativi, prove NetCDF/MPI, libreria XIOS2 e binario NEMO, forcing e risultati PAPA, patologia NPZ e parità ExoPlaSim, contratti T0 e lineage HistoryStore.

[Chiusura](../docs/arcana/R6_CLIMATE_OCEAN_R21_CLOSURE_20261209.md) · [Receipt](../experiments/r6_t0_r21/receipt.json) · [Ripristino](../experiments/r6_t0_r21/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/6558e8cdf9ee7ef264b720b4d631487fe7ed2956/MANIFEST_RECEIPT.json)

---

# Stato corrente — R20 riconciliazione T0 e clima esterno — 2026-12-09

Campagna R20. Il manifest verifica 163 file, inclusi il campo climatico mensile come stato HistoryStore, log nativi, correzione G49, coupon ABI, remap T21/T42, inventari T0 e preflight NEMO/PAPA.

[Chiusura](../docs/arcana/R6_INITIAL_STATE_CLIMATE_R20_CLOSURE_20261209.md) · [Receipt](../experiments/r6_t0_r20/receipt.json) · [Ripristino](../experiments/r6_t0_r20/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/e9a0a0aad16e84f6f45d84525b53f5735dce7e4d/MANIFEST_RECEIPT.json)

---

# Stato corrente — R19 stato iniziale e provider scientifici — 2026-11-30

Bundle R19 con inventario SHA-256 esatto, postflight MPI e telemetria, closure T0, preflight dei provider, coupon Beyer, conversioni GSW e archivio HistoryStore raffinato. Conservati tentativi negativi e verifica di restore su download Git LFS.

[Chiusura](../docs/arcana/R6_INITIAL_WORLD_R19_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r19/receipt.json) · [Ripristino](../experiments/r6_t0_r19/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/e94e99ff3b05424e0313b5e515b359d1e6395498/MANIFEST_RECEIPT.json)

---

# Stato corrente — R18 G49-E e checkpoint sperimentale — 2026-11-30

Bundle R18 con 224 file e inventario SHA‑256 esatto. Contiene binding G49-E, certificato padre, log MPI e postflight FGMRES, checkpoint e recipe, tentativi negativi, evidenza di compilazione BIOME4, schema Beyer e prerequisiti NEMO. Nuovo download e restore verificati.

[Chiusura](../docs/arcana/R6_G49_E_CHECKPOINT_R18_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r18/receipt.json) · [Ripristino](../experiments/r6_t0_r18/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/65974e098ad72787f3da9cc0a44998d1dfc990c1/MANIFEST_RECEIPT.json)

---

# Stato corrente — R17 integrazione multidominio dei provider — 2026-11-30

Bundle R17 con inventario SHA-256 esatto, sorgenti, log MPI, verifica PSS e processi, HistoryStore sperimentale, controlli di cache e concorrenza, matrice BIOME4, preflight Song, plan di raffinamento e tentativi negativi. Download remoto e ripristino verificati.

[Chiusura](../docs/arcana/R6_MULTIDOMAIN_PROVIDER_INTEGRATION_R17_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r17/receipt.json) · [Ripristino](../experiments/r6_t0_r17/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/3c4d74743cedb9762b5dac3b4d001b83e5407553/MANIFEST_RECEIPT.json)

---

# Stato corrente — R16 integrazione provider e chiusura scientifica — 2026-11-30

Bundle evidenze R16 con inventario SHA-256 esatto di 135 file. Include certificato per clausola, matrici e log GAMG, gli inversi oceanici, i due runtime di superficie identificati per wheel, gli stati HistoryStore e gli esiti negativi. Il ripristino remoto verifica lʼinventario, le identità e la rilettura degli stati.

[Chiusura](../docs/arcana/R6_PROVIDER_INTEGRATION_R16_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r16/receipt.json) · [Ripristino](../experiments/r6_t0_r16/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/d5d274c3a9728f7d7178cf168d705ffa12982756/MANIFEST_RECEIPT.json)

---

# Stato corrente — R15 orchestrator-first — 2026-11-30

Bundle Git LFS ripristinato da un nuovo download, 123 file, manifest SHA256 `010f688011bc29c6e38e2d1dcc7668dc39aecf02b98c9df9ba8daa127c275086`. 73 test passati. Riprodotti byte per byte slice, GSW e postflight MPI.

[Chiusura](../docs/arcana/R6_ORCHESTRATOR_FIRST_R15_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r15/receipt.json) · [Ripristino](../experiments/r6_t0_r15/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/cb9859a01d41766f1dd23a5382115c7c60bbcc3b/MANIFEST_RECEIPT.json)

---

# Stato corrente — chiusura P1-R14, G49-R7, P2-R5 e P3-R4 — 2026-11-30

Bundle Git LFS, 90 file verificati da clone fresco, manifest SHA256 `aadf3bb797d4ef9af72685f0bbbdcffd8fada4e737e6c68db11362c36bd3b8a8`. Riprodotti byte per byte inventario, postflight G49 e audit termico. 69 test passati, incluso timeout e cleanup.

[Chiusura](../docs/arcana/R6_T0_P1R14_G49R7_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r14/receipt.json) · [Ripristino](../experiments/r6_t0_r14/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/9c2619809da8cf8dd10c2378bde32deeb31ee5a1/MANIFEST_RECEIPT.json)

---

# Stato corrente — chiusura P1-R13, P2, P3 e G49-R6 — 2026-11-30

Bundle Git LFS verificato da clone fresco con 242 file indicizzati, manifest SHA256 `470d3aadad2d7d3282dbdce28978885b243bb6963074d2dff23960ac44f73f8d`. Postflight e audit statico riprodotti dal download. 64 test superati, con il timeout dei worker verificato e nessun processo o semaforo residuo.

[Chiusura](../docs/arcana/R6_T0_P1R13_G49R6_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r13/receipt.json) · [Ripristino](../experiments/r6_t0_r13/RESTORE.md) · [Matrice WorldSim](../experiments/r6_t0_r13/WORLDSIM_DEPENDENCIES.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/cda326361faab8a5dbb7e6f528ff8bb2ea368958/MANIFEST_RECEIPT.json)

---

# Stato corrente — P1-R12, CANON_R_G_SCOPE, T0-R-D e G49-R5 — 2026-11-29

Bundle Git LFS di 511 file verificato da clone fresco, manifest SHA256 `f33ab30ea7acf2d5eed811f7858e994f535a0609580195665fd21c568d4dd243`. Comprende otto solve root-free, tentativi GAMG, quattro incroci A/RHS, scenari, certificato, termochimica e restore. 59 test ripetuti sullo snapshot.

[Handoff](../docs/arcana/R6_T0_P1R12_G49R5_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r12/receipt.json) · [Certificato](../experiments/r6_t0_r12/certificate_CANON_R_G_SCOPE.json) · [Ripristino](../experiments/r6_t0_r12/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/52eb8503bd98382067eb68f36fbe2fbb807c61bd/MANIFEST_RECEIPT.json)

---

# Stato corrente — P1-R11, T0-R-D e G49-R4 — 2026-11-29

Bundle Git LFS di 445 file verificato da clone fresco, manifest SHA256 `58b3ad08d1e741b84fbfedd6943f4849862cc8d2d9fec064baf7509e784dcd82`. Comprende geografia e LP, esiti negativi, operatori e mappe MPI, audit della base, controllo SPD e dati ATI derivati. 56 test ripetuti sullo snapshot.

[Handoff](../docs/arcana/R6_T0_P1R11_G49R4_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r11/receipt.json) · [Ripristino](../experiments/r6_t0_r11/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/d20640039ef0389467538d608f05f27de254d571/MANIFEST_RECEIPT.json)

---

# Stato corrente — P1-R10, T0-R-D e G49-R3 — 2026-11-29

Bundle Git LFS di 376 file verificato da clone fresco, manifest SHA256 `7d033ba70fdf039f4f351ca0e848390e52b03058456ca99999f7629406495d87`. Comprende matrici, RHS, dati di digitizzazione derivati, tentativi MPI e MINRES negativi, dossier e istruzioni di ripristino. 53 test ripetuti sullo snapshot.

[Handoff](../docs/arcana/R6_T0_P1R10_G49R3_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r10/receipt.json) · [Ripristino](../experiments/r6_t0_r10/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/ea891641ff3b27f41328c23d83c8ee58d7b185e9/MANIFEST_RECEIPT.json)

---

# Stato corrente — P1-R9, T0-R-D e G49-R2 — 2026-11-29

Bundle Git LFS verificato da clone fresco, 387 file, 64,595,683 byte compressi. SHA256 manifest `3d376ff53549202be485935f23f269703f42e9464c29002228dc04b767e63512`. Contiene operatori, run negativi, raw diagnostici, snapshot di codice e restore. 50 test superati sullo snapshot ripristinato con l’ambiente FAIR esistente.

[Handoff](../docs/arcana/R6_T0_P1R9_G49R2_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r9/receipt.json) · [Ripristino](../experiments/r6_t0_r9/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/e6445ca9ab1df5d805018b77e2fa976f2c4ec4b5/MANIFEST_RECEIPT.json)

---

# Stato corrente — P1-R8, T0-R-D e G49 — 2026-11-29

Bundle FAIR con 524 file, SHA256 manifest 64bffa0b9e071258834c72687be24e14e536b12ee9998bc87afc75bbeba54b55. Include output delle sette build, confronti distribuiti, maschera RTpress, inventari e restore HistoryStore.

[Handoff](../docs/arcana/R6_T0_P1R8_RADIAL_G49_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r8/receipt.json) · [Ripristino](../experiments/r6_t0_r8/RESTORE.md)

---

# Stato corrente — ratifica T0-R-D e campagna P1-R7/P2-R2/G49/P3-R2 — 2026-11-29

Bundle FAIR con 281 file verificati, inclusi dati di controllo Fe/RTpress, inventari, kernel e log delle due build, candidato locale e snapshot del codice. Manifest SHA256 `73df0b8c31978c31bcbb06631a53a40a0a3838ad4e2509c501d1f371c9347912`.

[Handoff](../docs/arcana/R6_T0_P1R7_P2R2_G49_P3R2_CLOSURE_20261129.md) · [Ratifica](../experiments/r6_t0_r7/author_ratification.json) · [Receipt](../experiments/r6_t0_r7/receipt.json) · [Ripristino](../experiments/r6_t0_r7/RESTORE.md)

---

# Stato corrente — T0 differenziato, P1-R6, P2-R1, G48-S5 e P3-R1 — 2026-11-29

Bundle FAIR con fonti, inventari, controlli, oracle, solve MPI, esiti negativi, recuperi, HistoryStore e copia del codice. Manifest indicizzato con 247 file, SHA256 `3875a7ed6d69e8af3df8f58263ced432faad703c7c81eea74031aa5c54f5aea3`.

[Handoff](../docs/arcana/R6_T0_DIFFERENTIATED_P1R6_P2R1_G48S5_P3R1_CLOSURE_20261129.md) · [Gate proposto](../experiments/r6_t0_r6/t0_r_d_gate.json) · [Receipt](../experiments/r6_t0_r6/receipt.json) · [Ripristino](../experiments/r6_t0_r6/RESTORE.md)

---

# Stato corrente — P1-R5, G48-S4 e prodotti T0 — 2026-11-29

P1-R5 preserva il fallimento Dorogokupets a 328,9 GPa e lo riproduce con un controllo indipendente in volume. Komabayashi–Fei fornisce proprietà P–V–T ad alta pressione, ma il Gibbs hcp resta bloccato sul ramo di riferimento a 1 bar oltre 2631,7 K. Li–Scandolo, Wu e PALEOS v1.2.1 mantengono qualificazioni separate. I 28 solve SLB2011 solidi al bordo convergono. Il confronto col solidus secco segnala quattro punti in possibile fusione. Lega, partizionamento e gate radiale restano aperti.

G48-S4 supera quadratura, conservazione, gauge e convergenza sulla famiglia AMR di 62/496 celle, con residuo DG in diminuzione. Il precedente verdetto negativo S3 è preservato. MPI sintetico reale a 1/2/4/8 rank supera residui e parità seriale. L'assembly MPI nativo per celle/facce e ASPECT restano da qualificare.

T0-R, T0-M e T0-C sono prodotti progettuali separati. P2 raccoglie termochimica, termica e reologia. P3 raccoglie accoppiamento e archivio causale. Entrambi restano in attesa di ratifica. SOURCE, G15-R, P1-B, canon v0.3.73, A_FULL_MANTLE_ADAPTIVE e D024/D025 sono preservati. Zero radiali, M01, spin-up, solve globali, ASPECT, nuove traiettorie regionali o avanzamento WORLD_HISTORY.

Bundle con rami KF, confronti di fonte Fe, solve solidi marginali, indicatori AMR e MPI a quattro dimensioni di rank. Verificati 150 file da un nuovo download prima e dopo 29 test. SHA256 del manifest `2202ef2cb3c86df4779ddb4cdab07d80f988dae25e719fb656f4da8bb0b6fd2c`.

[Handoff](../docs/arcana/R6_T0_P1R5_G48S4_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r5/receipt.json) · [Ripristino](../experiments/r6_t0_r5/RESTORE.md)

---

# Stato corrente — P1-R4, G48-S3 e raccordo termico T0 — 2026-11-29

P1-R4 ha eseguito 192 stati condizionali. SLB2011 risolve punti e transizioni campionate lungo due profili e tre composizioni. Tre risposte reattive Cp/alpha/KT passano con dimezzamento e identità termodinamiche. SLB2024 resta distinto e si arresta sulla radice di volume ad alta pressione. Il ferro puro riproduce il minimo comune hcp/liquido a 125 GPa, 4032,653 K. A 328,9 GPa il Gibbs fcc nella ricostruzione è inferiore di 7,053 kJ/mol all'incrocio hcp/liquido. Riferimenti Fe–Ni, partizionamento e radiale restano aperti.

G48-S3 supera i controlli conservativi in nove operatori sparse. Sulla famiglia isotropa, fino a 384 celle, i tassi finali L2 sono 3,05 per velocità, 2,19 per pressione e 2,21 per reazione non nulla. Nelle prove AMR locali peggiorano pressione e reazione nonostante il calo del residuo DG. Gate MPI chiuso. HistoryStore ripristina esattamente le evidenze via lineage senza tempo canonico. Criteri e fixture per P2/P3 e raccordo G43 disponibili, con selezioni aperte.

Canon v0.3.73, P1-B, A_FULL_MANTLE_ADAPTIVE, SOURCE, G15-R e D024/D025 preservati. T0 completo non ammesso. Zero chiusure radiali, ASPECT, MPI, M01, solve fisici globali, spin-up, avanzamenti WORLD_HISTORY e nuove traiettorie regionali. Nessuna campagna attiva.

Bundle LFS con controlli ferro, dati CC BY, risposte reattive, famiglie di operatori, fallimento memoria e retry, classificazione e catalogo HistoryStore. Verificati 211 file da un nuovo download, prima e dopo 23 test. Manifest SHA256 `f5e6fd86b5699a34b8f3a438bc8ee9ac0cc9d0e21a6690adb0c9badf2e4e1bc7`.

[Handoff](../docs/arcana/R6_T0_P1R4_G48S3_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r4/receipt.json) · [Ripristino](../experiments/r6_t0_r4/RESTORE.md)

---

# Stato corrente — runtime parallelo FAIR, P1, G48, HistoryStore e GPU — 2026-11-29

L'executor locale seriale/multiprocessing qualifica ordine, budget atomico, affinità sui core fisici, backpressure e supervisione. FAIR offre 64 core fisici e quattro NUMA. Sui 64 stati P1 misurati, 21,76× a 64 core con parità. Il batch P–T–X raggiunge 1,87× a otto core. Pseudocomposti e pricing passano in parità con R3. SLB2011 passa quattro punti P/T condizionali aggiuntivi. Una radice coesite SLB2024 è riprodotta diagnosticamente a 150 GPa, con l'albite ancora fuori dal dominio campionato. Gibbs caldo e partizionamento fisico restano aperti.

G48 sparse supera il confronto con l'oracle denso e i controlli conservativi fino a 192 celle. Assembly a 48 celle 11,93× a 32 core. Q1 continua resta candidata, con convergenza di reazione e stabilità uniforme sotto AMR aperte. HistoryStore ripristina i quattro checkpoint da entrambi i codec. SQLite supera scritture concorrenti e interruzione simulata. Le due RTX 5090 passano i prototipi FP64, con vantaggio sui batch EOS isolati rispetto a un core e rallentamento sulla quadratura end-to-end.

P1-B, A_FULL_MANTLE_ADAPTIVE, D024/D025 e canon v0.3.73 attivi. G15-R e SOURCE verificati. P2/P3 e T0 completo aperti. Zero M01, solve fisici globali, spin-up, avanzamenti WORLD_HISTORY, nuove traiettorie regionali ed espansioni native ASPECT. Nessuna campagna attiva.

Bundle LFS con tempi per 1–64 core, curve, profili, memoria, output condizionali, risultati negativi, checkpoint ripristinati e snapshot verificabile. Verificati 3097 file da download indipendente, prima e dopo 17 test. Manifest SHA256 `98b891c36fba63c2b6e7e4298cb633f799a433b784fc8eb7c8e178fa4e64adb8`.

[Handoff](../docs/arcana/R6_FAIR_PARALLEL_QUALIFICATION_20261129.md) · [Benchmark](../experiments/r6_parallel/benchmark_summary.csv) · [Receipt](../experiments/r6_parallel/receipt.json) · [Ripristino](../experiments/r6_parallel/RESTORE.md)

---

# Stato corrente — P1-R3, G48-S2, HistoryStore-R2 — 2026-11-29

P1-B confermato. Il metodo LP con pseudocomposti, pricing adattivo e KKT passa tre punti su quattro. SLB2024 a 125 GPa e 2000 K si arresta sulla radice volumetrica. Il nucleo caldo dispone di termini di miscelazione Fe-Ni e benchmark EOS liquidi, con riferimento Gibbs solido–liquido e partizionamento ancora aperti. Zero nuove chiusure radiali. P2/P3 aperti.

G48-S2 conserva L2 e norma duale spettrale. Le tre mesh AMR mostrano ancora caduta della costante. La traccia Q1 continua supera lo screen su un operatore, con residuo 0,01308 nello spazio dei momenti DG precedente. Stabilità uniforme e consistenza della reazione ancora da qualificare.

HistoryStore-R2 ripristina byte per byte i checkpoint G46 da due codec. Un restart ASPECT a un rank nel solo intervallo sintetico G46 riproduce campi e integrali esattamente. Tre checkpoint consecutivi G15-R ripristinati da ciascun codec, con 51 chunk unici su 81 e prova di recupero dopo interruzione. Nessun avanzamento regionale.

Canon v0.3.73 verificato, G15-R sigillato, A_FULL_MANTLE_ADAPTIVE e D024/D025 attivi. T0 completo ancora bloccato. Nessun M01, spin-up, solve fisico globale o avanzamento WORLD_HISTORY. Nessuna campagna attiva.

Bundle Git LFS commit `eb45446e8d489c09fbbdb9c3bbab3551da5b3eeb`. SHA256 `da100027a25923806c7d7c992a58734d2356a537e12354f6a6a6b05ac14f8e17`. Inventario e SHA256 di tutti i 362 file verificati anche dopo un download nuovo e nove test da snapshot.

[Handoff](../docs/arcana/R6_P1R3_G48S2_HISTORYSTORE_R2_CLOSURE_20261129.md) · [Receipt e manifest](../experiments/r6_r3/receipt.json) · [Ripristino](../experiments/r6_r3/RESTORE.md)

---

# Stato corrente — P1-R2, G48-S0/S1, HistoryStore — 2026-11-29

P1-B confermato. P1-R2 ha 270/282 tabelle accettate ai punti di prova, 29 controlli differenziali locali e 32 inversioni volumetriche di lega. Equilibrio stabile, copertura delle transizioni e nucleo caldo non qualificati. Zero nuove chiusure radiali. P2/P3 aperti.

G48-S0/S1 PASS su sei operatori seriali, mesh da 6/13/20 celle. Inf-sup decrescente e stabilità uniforme aperta. Zero ASPECT e MPI. HistoryStore PASS sperimentale su sei layout e recupero esatto del checkpoint dell’adapter G15-R. Nessuna qualifica di restart ASPECT o archivio storico produttivo. 27 test verificati anche da nuovo download LFS.

Canon v0.3.73 verificato, G15-R 162 anni regionali sigillato, A_FULL_MANTLE_ADAPTIVE e D024/D025 attivi. Zero M01, spin-up, assegnazioni, solve fisici globali, nuove traiettorie e avanzamenti WORLD_HISTORY.

Bundle Git LFS commit 1f7eb78eb18dd3c0b053db2db73a57cbfba090b3. SHA256 808120b8ba72e904b4ff017eaa40369ade793c713bfb8bb6fab14af5f2478edc. Tre manifest e 2397 file, tutti verificati dopo download.

[Handoff](../docs/arcana/R6_P1R2_G48_S0S1_HISTORYSTORE_CLOSURE_20261129.md) · [Receipt e manifest](../experiments/p1r2_g48_history_v1/fair_delivery_receipt.json)

---

## Registro storico

<!-- P1B_CURRENT_START -->
# CURRENT — P1-B / G48, 29 novembre 2026

P1-B SOURCE_CALIBRATED_ORIGINAL_ARCANA confermato dall’autore. Prototipo radiale statico implementato; **12 tentativi di chiusura R/g falliti** nelle famiglie ridotte, nessun interno completo ammesso. **18 test PASS**; controlli EOS indipendenti, conservazione e raffinamento nei domini dichiarati. V1 non qualificata per la radice1e-10; variante privata SLB precision v2 PASS nei punti verificati, senza promuovere i profili v1. Budget EOS4024/4096. Tre alternative composizionali e nove inventari elementali chiusi sono prior da valutare, non materiali assegnati.

G48: formulazione concreta con geometria sferica annidata, arricchimento rigido e moltiplicatore normale; confronto Nitsche/near-null e prerequisiti nel progetto. DESIGN_ONLY, zero ASPECT. G15-R162anni/198solve resta PASS e sigillato; parent integralmente riverificati. P2/P3 aperti; A_FULL_MANTLE_ADAPTIVE e D024/D025 invariati. Nessun M01, nuova traiettoria, solve fisico globale, materiale canonico o avanzamento WORLD_HISTORY. Nessun solve in corso; pubblicazione e verifica remota completate; receipt e manifest collegati sotto.

[Handoff completo](../docs/arcana/R6_P1B_RADIAL_REFERENCE_G48_CLOSURE_20261129.md) · [Codice/contratti](../experiments/p1b_radial_reference_v1/README.md) · [G48 formulazione](../experiments/g48_amr_formulation_v1/FORMULATION.md).

Nuovi root FAIR: `ARCANA_WORLD_EVIDENCE/R6/R6_T0_P1B_RADIAL_REFERENCE_20261129_NEW01` e `R6_G48_AMR_DESIGN_20261129_NEW01`. Contratti iniziali b22e9e08/f447f8eb; differenziazione e804aa54; coordinata2f47ad69; Fe0fb127d8; precisionv2 620af75a. Source/canon/parent audit,18test,EOS,12fallimenti,CSV annotati,stock,figure e controlli indipendenti conservati integralmente. I manifest finali e la receipt collegano codice, archivio e nuova verifica remota. I precedenti bundle G47/G15-R/G43 e relativa receipt restano immutabili.

[Ricevuta finale](../experiments/p1b_radial_reference_v1/fair_delivery_receipt.json). Codice e archivio GitLFS pubblicati; nuovo clone/cache vuota e inventari estratti verificati.

<!-- P1B_CURRENT_END -->

## Registro storico — non stato corrente

# CURRENT — G47/G15-R/T0 sealed evidence,2026-11-29

[Complete handoff](../docs/arcana/R6_G47_GEOMETRY_G15R_T0_CLOSURE_20261128.md). Direct FAIR results; previous G44/G45/G46 bundles and verdicts unchanged.

| Lane | Root under ARCANA_WORLD_EVIDENCE/R6 | Manifest SHA256 | Members |
|---|---|---|---:|
| A | R6_G47_GEOMETRY_COMPATIBILITY_20261128_NEW01 | `5292d2ee1ebb149dccf203d1eb6545dd1dd7d66776666c78a478a0912487c644` | 831 |
| B | R6_G15R_CORRECTED_REGIONAL_20261128_NEW01 | `826e6874f444c2b21c6633ea3a816acc1f20dec412e629ce7b5232a919b4add4` | 273852 |
| C | R6_G47_T0_DECISION_PACKS_20261128_NEW01 | `57d52d37693ede68b60f76e28fe8e692968f36fe77f7e0c87c1c63ad85c891f4` | 736 |
| VALIDATION | R6_G47_THREE_TRACK_DELIVERY_VALIDATION_NEW01 | `cef590495c21395415f453a7e9e42ee44c606f1811040298048c55dbbbfbdaea` | 3 |

Complete archive1483728629bytes, SHA256`d91c40a3e982dd643a1dbd14a5d05bdb8ce75f60885db04a26848595e62c3bdb`; original and local-extracted full inventories PASS. Every scientific failure and checker adjudication retained. Additional read-only audit REUSED_AND_RESTART_CHECKPOINT_CONTENT_AUDIT.json covers12reused+2restart, complementing84new03endpoints and2freshT0.

Native case1geometry plus198regional calls,201supervised stages incl.configure/compile;26focused tests,6geometry negatives,7initial adapter negatives plus1actual checkpoint content negative. Guard14parents+C10,15bindings,58protected files,92749historic metadata,8binaries,808PID identities, no live remaining. No source/runtime mutation or tolerance relaxation.

Delivery root ARCANA_G47_DELIVERY_NEW02; branch evidence/g47-g15r-t0-20261128-new01 published, full fresh-download and extracted-inventory verification complete. Full parent/history pointers remain in LOG and prior handoffs; no historical bundle overwritten.

Final evidence commit **`d87e06f041e47441779678bf668c9a87f82a01cd`**, [full payload and recovery commands](https://github.com/siegmound/ARCANA_WORLD/tree/d87e06f041e47441779678bf668c9a87f82a01cd). New network clone with initially empty private LFS storage:18published files and275422indexed extracted members verified. [Final receipt](../experiments/r6_thermo_provider_pilot_v1/g47_fair_receipt_v1.json) and [verification payload](../experiments/r6_thermo_provider_pilot_v1/g47_delivery_verification_v1.json). Scientific bundle bytes unchanged after seal;98generated endpoint contents plus2T0covered.


2026-11-29 — P1-B author selection confirmed and explicit static-candidate authorization received. New execution contract frozen before acquisition/evaluation: isolated radial/EOS candidates only, max64candidate cases/1024ODE integrations/4096EOS qualification points,2jobs x2GiB on56/57, benchmarks58/design59; no M01, spin-up, trajectory, ASPECT native or canonical assignment. Exact dataset/domain addendum required before candidate evaluation. G48design-only; G15-R/G47 sealed outcomes unchanged.

2026-11-29 — Exact P1-B provider/domain/case addendum frozen before EOS evaluation. BurnMan2.1 commit8175d647, SLB2011 reduced Mg-Si-O + SE2015 pureFe. Cold static diagnostic T300/1000/1500K,Mg/Si0.9/1.2/1.5; no full T0 admission and P2/P3 remain OPEN. Canonv0.3.73 archive newly located and under identity verification. Original provider preserved; private optional-JIT fallback only.

2026-11-29 — P1-B original EOS qualification FAILED: nested finite differences in Brosh compressibility and nonpositive metastable-state properties. Exact differentiation repair frozen separately before private evaluation; Gibbs potential/parameters/tolerances unchanged. No radial planet started or full T0 admitted. Negative attempts preserved.

2026-11-29 — Private Brosh differentiation trial PASS:54phase/temperature differential checks and513independent interpolation holdouts,783qualification states. Same Gibbs potential and original tolerances. Pressure-coordinate radial implementation frozen before first planet integration to prevent EOS queries at negative trial pressure. Full T0/material gates remain closed.

2026-11-29 — Original9Mg-Si-O radial cases FAILED closure at original P-domain caps; all retained, no tolerance/domain expansion. Freeze independent reduced Mg-Fe-Si-O variants with same SLB source, explicit Fe2+/pure-endmember hypothesis. Carry previous805476RHS/396integrations/9cases forward. Manufactured gate12tests PASS after correcting out-of-domain test geometry; pre-gate trial profiles remain diagnostics.

2026-11-29 — Independent EOS15checks PASS;12planet closure trials FAILED within unchanged domains. Default1e-8 and strict1e-9 rejected-boundary profiles conserve mass/hydrostatic balance; loose1e-7 mass checks fail and remain negative. Three conditional source-bracketed composition stock alternatives frozen; not EOS-qualified alloy or author numeric choices. G48 concrete weak-normal/multiplier/Nitsche/near-null design presented; nativecalls0.

2026-11-29 — Final tolerance audit separates v1EOS reference accuracy1e-6PASS from volume-root1e-10notqualified (observed1.225e-8discrepancy). Freeze source-preserving private SLB precisionv2 trial before evaluation, at most930additionalqualification states/4024total, zero additional planet integrations. Earlier profiles/source unchanged and remain rejected diagnostics.

2026-11-29 — New explicit author scope P1-R2/G48-S0S1/HistoryStore. Three-lane contract frozen before new evaluations: full-versioned solution/alloy provider qualification before any radial; max12small isolatedG48operators,2GiB/600s; HistoryStore on sealedexistinginputs only. No repetition of12oldfailedclosures. All canonical/physical/history prohibitions unchanged; new synthetic smalloperator authority supersedes older DESIGN_ONLY statement for this bounded lane only.

2026-11-29 — Exact P1-R2 provider addendum frozen: distinct SLB2011/2024 native solution models and precisionv2, ferrous sixmajoroxide reference, separate solidFeNi/FeNiSi300K Vinet and liquidFeNiS/Si lowpressureBM3 data. SourceX/PT/caloric gaps explicitly prevent wholecore substitution. Six G48finite operators6/13/20cells atGauss16/24 completed within originalgates; uniformAMR/native qualification not inferred. HistoryStore sixlayout measurements available; independent audits/negative tests pending.

2026-11-29 — Native solution grids evaluated separately. Strict chemicalequilibrium/tangent gates fail, some SLB2024endmembers unavailable at125GPa; all outcomes retained. Before only two referencepoint retries, freeze conservedcomponent energy conditioning and activeKKT polishing with identical G/physics/tolerances, within512nonlinears. Alloy volumetricdata do not cover benchmarkNi5%,fullhotcore orcaloric/solid-liquidGibbs; no radialauthorized gate met.

2026-11-29 — P1-R2/G48-S0S1/HistoryStore scientific tests concluded. P1-R2 gates block radial closure: 270/282 finite tables and 29 local derivative checks, equilibrium and full core calibration still open. G48 six finite operators pass, no native or uniform AMR qualification. HistoryStore six layouts verified, 27 tests pass. G15-R and direct P1-B parents reverified. See the [three-lane handoff](../docs/arcana/R6_P1R2_G48_S0S1_HISTORYSTORE_CLOSURE_20261129.md).

2026-11-29 — Frozen P1-R3, G48-S2 and HistoryStore-R2 isolated qualification contract. P1-B, G15-R, canon and physical scope preserved.
