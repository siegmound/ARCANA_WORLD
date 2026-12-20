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

Conservare il checkpoint decennale e le incertezze cumulative. Qualificazione predittiva globale, contatti discreti, trasporto di fusione e regimi oltre il decennio richiedono estensione governata. Nessuna promozione WORLD_HISTORY o M01.

[Chiusura](../docs/arcana/R6_AUTONOMOUS_GLOBAL_PHYSICAL_EVOLUTION_R40_CONTINUATION_20261218.md) · [Receipt](../experiments/r6_t0_r40_continuation/receipt.json) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/6e9e7b013b93cfb360ba3ce0aca029e061b30370) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/95fed5c8e1b213e1d20640e1a01fb5dfc7dbc851)

---

# R40 — Primo anno fisico globale — 2026-12-18

Proseguire dal checkpoint annuale effettivo con rivalutazione termica al midpoint, rami di sensibilità e verifica cumulativa. Nessuna promozione WORLD_HISTORY o M01.

[Rapporto in corso](../docs/arcana/R6_AUTONOMOUS_GLOBAL_PHYSICAL_EVOLUTION_R40_CONTINUATION_20261218.md)

---

# R40 — Qualifica fisica globale parziale — 2026-12-18

La ripresa scientifica richiede una legge costitutiva di lungo periodo che chiuda il gate raw sui domini P–T–tasso globali e una legge dissipativa di contatto con bilanci accoppiati. Usare il candidato sferico e i fallimenti R40 come basi sperimentali, con GPE evolutivo, bilancio energetico e verifica implicita indipendente prima di ammettere il primo anno. Nessun avanzamento canonico.

[Rapporto](../docs/arcana/R6_AUTONOMOUS_GLOBAL_PHYSICAL_EVOLUTION_R40_20261218.md) · [Receipt](../experiments/r6_t0_r40/receipt.json) · [Replay](../experiments/r6_t0_r40/RESTORE.md)

---

# R39 — Scalabilità spaziale e temporale — 2026-12-18

Conservare il checkpoint R39. Qualificare una legge di validità del forcing GPE evolutivo nel ramo reologico superiore prima di un nuovo passo fisico. L'architettura globale richiede autorità materiale e contatti indipendenti.

[Chiusura](../docs/arcana/R6_SPATIAL_TEMPORAL_SCALABILITY_R39_20261218.md) · [Receipt](../experiments/r6_t0_r39/receipt.json) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/15f3263b4dcc2ba85c3b34ac632a7115d8e1db03) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/963b36de936da1537685819c2d2feac15b509141)

---

# R38 — Continuazione temporale adattiva — 2026-12-18

Ripartire dal checkpoint R38 conservato dopo attribuzione quantitativa del gate proprietà/forcing e nuova autorizzazione del budget. Preservare errori cumulativi e lineage.

[Chiusura](../docs/arcana/R6_ADAPTIVE_TEMPORAL_CONTINUATION_R38_20261218.md) · [Receipt](../experiments/r6_t0_r38/receipt.json) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/05189abf8029ccf59f0c68d6414f3f40d84a2648) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/1ba66cceb9704e164d8cf3ae0fb77e3295595608)

---

# R37 — Primo T2 regionale — 2026-12-18

Conservare T2 isolato e i tre checkpoint. Prima di ampliare il dominio temporale occorre ricalcolare proprietà, meccanismi, validità, forcing ed errori. Nessuna promozione WORLD_HISTORY o M01.

[Chiusura](../docs/arcana/R6_PHYSICAL_REGIME_AND_FIRST_REGIONAL_T2_R37_20261218.md) · [Receipt](../experiments/r6_t0_r37/receipt.json) · [Evidenze Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/147104ff05bb3f948dbec645df085422d38f1a45) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/b2c04e6f0bdb7f7440a784a4f1c738705a644ea2)

---

# R36 — Qualifica costitutiva nonlineare — 2026-12-18

Conservare il forcing isostatico ratificato. Calibrare inviluppo quarzo freddo e transizione 560–700 MPa, fugacità e fasi, più meccanismo olivina-portante al tasso risultante con granulometria. Dichiarare la massa di riferimento iniziale. Ripetere l'operatore ammesso entro il gate 5% e derivare il passo fisico.

[Chiusura](../docs/arcana/R6_NONLINEAR_CONSTITUTIVE_CLOSURE_R36_20261218.md) · [Receipt](../experiments/r6_t0_r36/receipt.json)

---

# R35 — Inizializzazione fisica originale — 2026-12-18

Decisione sul modello isostatico con mantello fermo, quarzo-portante umido e olivina-portante secco. Qualificare la legge nonlineare, la fugacità e le fasi sulla finestra osservata; derivare il passo fisico. Integrare gli stock climatici nel restart e nei processi superficiali nativi.

[Chiusura](../docs/arcana/R6_ORIGINAL_PHYSICAL_INITIALIZATION_R35_20261218.md) · [Receipt](../experiments/r6_t0_r35/receipt.json)

---

# R34 — Chiusura fisica accoppiata — 2026-12-18

Sul padre 4×4 della placca 5 vincolare supporto normale, legge tangenziale, moto relativo e trazioni o cinematica differenziale al taglio con bilanci e scadenza. Completare la legge per strato e la composizione fisica, derivare il passo. ASPECT richiede attribuzione delle trazioni e del lavoro. Il Fortran frazionario richiede il collegamento al provider ExoPlaSim.

[Chiusura](../docs/arcana/R6_COUPLED_PHYSICAL_CLOSURE_R34_20261218.md) · [Receipt](../experiments/r6_t0_r34/receipt.json) · [Ripristino](../experiments/r6_t0_r34/RESTORE.md) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/c1a0192148298a5ba2bd7ad2cb86a311a8fcd9dd) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/2d71de118fd4648feaf8afa5288a6acb42a0cc2a)

---

# R33 — Primo avanzamento fisico regionale — 2026-12-18

Vincolare una legge di resistenza locale crosta/mantello e i carichi al taglio e alla base, con proprietà fisica del termine GPE, incertezza e scadenza. Derivare il passo fisico dall'intervallo ammesso e riusare l'aggiornamento e il checkpoint R33.

[Chiusura](../docs/arcana/R6_FIRST_REGIONAL_PHYSICAL_EVOLUTION_R33_CLOSURE_20261218.md) · [Receipt](../experiments/r6_t0_r33/receipt.json) · [Ripristino](../experiments/r6_t0_r33/RESTORE.md) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/9fd8e48ab8a54ee63cbaa3c7d5d9b99034c98bd2) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/4a50fd87689fe5a4d4bc9be97b5f73159bfaa6c4)

---

# R32 — Primo avanzamento fisico regionale — 2026-12-18

Per il ritaglio placca 5, vincolare una legge costitutiva di crosta e mantello e i carichi laterali/basali con fonte, intervallo e incertezza. Collegare i campi meccanici a geometria, massa e lavoro, poi congelare il passo a partire dai limiti fisici. Il ramo C028/C029 richiede anche il contatto.

[Chiusura](../docs/arcana/R6_FIRST_WORLD_EVOLUTION_READINESS_R32_CLOSURE_20261218.md) · [Receipt](../experiments/r6_t0_r32/receipt.json) · [Ripristino](../experiments/r6_t0_r32/RESTORE.md) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/5f99c4498704b2fced92b66b22af0a125d236cc4) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/ba8ba8e78d26c684c163bc670d4b46bc2e40dc43)

---

# R31 — Geometria conforme, massa nativa e ammissione climatica geografica — 2026-12-12

Il prossimo discriminatore ASPECT riguarda il lift affine e il residuo. Per MOM6, validare il file parametri prima dello smoke. Per SOURCE, qualificare proprietà costiera e importazione nativa prima delle due diagnostiche. I gate R31 restano sovraordinati.

[Chiusura](../docs/arcana/R6_CONFORMING_GEOMETRY_NATIVE_MASS_GEOGRAPHIC_CLIMATE_R31_CLOSURE_20261212.md) · [Receipt](../experiments/r6_t0_r31/receipt.json) · [Ripristino](../experiments/r6_t0_r31/RESTORE.md) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/220ceb2bdcc94e1312418943944a17ebae34a42c) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/3abdf98e5b8b0c5ef5ea444b4f70c7f2f7fea1eb)

---

# R30 — Clima temporale, geometria adattiva e consumer fisici — 2026-12-12

Per l’AMR, dimostrare un mapping curvo comune sulle sottofacce prima di un nuovo caso seriale. Per il clima geografico, vincolare spettro, fase e profilo verticale. Per MOM6, qualificare geometria chiusa e applicazione dei due flussi. Per la conservazione fisica, servono gli endpoint indipendenti e le tendenze applicate mancanti.

[Chiusura](../docs/arcana/R6_TEMPORAL_CLIMATE_ADAPTIVE_PHYSICAL_READINESS_R30_CLOSURE_20261212.md) · [Receipt](../experiments/r6_t0_r30/receipt.json) · [Ripristino](../experiments/r6_t0_r30/RESTORE.md) [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/edb69c100a8b1556832b264c037f78b350b6edd0) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/e00568e94581f2c13caa19df58d611c3b9e1c35a)

---

# R29 — Meccanica adattiva, parità di restart e consumer fisici — 2026-12-12

Per l’AMR, occorre spiegare il difetto del modo di pressione e la trazione debole sulle sottofacce prima della matrice MPI. Per ExoPlaSim restano i gate annuali e di massa/energia. Per MOM6 occorre vincolare sorgenti native indipendenti e supporto chiuso. Per T0 serve l’autorità sulle forzanti datate e sulle proprietà mancanti.

[Chiusura](../docs/arcana/R6_ADAPTIVE_MECHANICS_RESTART_PHYSICAL_READINESS_R29_CLOSURE_20261212.md) · [Receipt](../experiments/r6_t0_r29/receipt.json) · [Ripristino](../experiments/r6_t0_r29/RESTORE.md) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/101b07f02a75e8a3e56d9c0dc7a456ae3a3ba791) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/0798fd977acf27085cb56ce8a72eef52b20191d1)

---

# R28 — Scalabilità provider e ammissione fisica — 2026-12-11

Per il prossimo AMR raccogliere vincoli completi di pressione, stati prima e dopo il trasferimento, e trazioni alle sottofacce prima della matrice MPI AMR. Sottoporre a review un contratto circoscritto per l’overwrite di drhs su restart. Per Contract B e P3 servono stati e flussi di massa indipendenti e bilanci fisici simmetrici. Per T0 serve la diagnosi geografica fredda vincolata a SOURCE e la chiusura dei termini energetici mancanti.

[Chiusura](../docs/arcana/R6_SCALABLE_PROVIDER_PHYSICAL_ADMISSION_R28_CLOSURE_20261211.md) · [Receipt](../experiments/r6_t0_r28/receipt.json) · [Ripristino](../experiments/r6_t0_r28/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/3f87a799f3390e36e0378b100ba6ebdc2a510367)

---

# R27 — Correzione provider, conservazione nativa ed energia T0 — 2026-12-11

Sottoporre a ratifica i contratti ASPECT per raffinamento uniforme, AMR e MPI 1/2/4/8. Per ExoPlaSim isolare ingressi e tendenze diabatiche su fasi abbinate. Per NEMO Contract B e P3 vincolare bilanci fisici indipendenti. Completare il supporto criosferico e il bilancio di energia totale prima della selezione T0. Per Deep mancano i join di fase e calorici indicati nella chiusura.

[Chiusura](../docs/arcana/R6_PROVIDER_CORRECTION_T0_R27_CLOSURE_20261211.md) · [Receipt](../experiments/r6_t0_r27/receipt.json) · [Ripristino](../experiments/r6_t0_r27/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/3a0b8bc79579c26d72d8f56d039cdc6ea1834674)

---

# R26 — Discriminatori nativi e termodinamica T0 — 2026-12-11

Sottoporre a review il discriminatore ASPECT Gauss-5/Gauss-7 prima di AMR/MPI. Per ExoPlaSim, definire un eventuale contratto distinto che valuti la sostituzione di spm nel lifecycle di inizializzazione, senza riparare il restart storico. Per T0, il prossimo gate richiede autorità sul riferimento energetico di fase, il supporto freddo e il carico criosferico. Tenere separati i futuri contratti NEMO per volume/tracciante e masse di componenti.

[Chiusura](../docs/arcana/R6_NATIVE_DISCRIMINATORS_T0_R26_CLOSURE_20261211.md) · [Receipt](../experiments/r6_t0_r26/receipt.json) · [Ripristino](../experiments/r6_t0_r26/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/e8fe7dfd8ea2ec8a9710d2ae88c761868218f6bd)

---

# R25 — Fattibilità T0 e qualificazione provider — 2026-12-11

Vincolare le due ratifiche native ai rispettivi casi. Per ASPECT, verificare runtime e parametri e misurare il campo finale del solo manufactured uniforme con datum no al gate 1e-6. Per ExoPlaSim, verificare prima l’equivalenza con i due controlli a fasi abbinate. Per T0, preservare A v1 caldo e B v2 freddo come diagnosi e chiudere autorità termoenergetica e criosferica prima della selezione. NEMO resta in preflight finché esiste una strada per stock fisici indipendenti.

[Chiusura](../docs/arcana/R6_PROVIDER_T0_R25_CLOSURE_20261211.md) · [Receipt](../experiments/r6_t0_r25/receipt.json) · [Ripristino](../experiments/r6_t0_r25/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/dff6f07bb7894fa1e01737131c587d3b50b3ab12)

---

# R24 — Qualificazione discreta e review T0 — 2026-12-11

Sottoporre a review il datum ASPECT no sul solo caso uniforme e l’eventuale preflight. Per ExoPlaSim richiedere autorità distinta per le tracce native a fasi abbinate. Per T0 sottoporre a ratifica profilo termico, partizione dell’acqua, spettro, CO₂ e supporto criosferico.

[Chiusura](../docs/arcana/R6_DISCRETE_PROVIDER_T0_R24_CLOSURE_20261211.md) · [Receipt](../experiments/r6_t0_r24/receipt.json) · [Ripristino](../experiments/r6_t0_r24/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/c20f0cdcb3a7ee467344920a7b2f332c14380ea8)

---

# R23 — Pubblicazione GitHub verificata — 2026-12-11

Identificare l’azione discreta del modo di pressione con quadratura volume/bordo e proporre un datum compatibile con il gate ASPECT. Confrontare read/init e integrazione ExoPlaSim a clock e lifecycle abbinati. Sottoporre a ratifica le scelte T0. La pubblicazione non autorizza integrazioni o promozioni.

[Chiusura](../docs/arcana/R6_PROVIDER_DIAGNOSTICS_T0_R23_CLOSURE_20261210.md) · [Receipt](../experiments/r6_t0_r23/receipt.json) · [Ripristino](../experiments/r6_t0_r23/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/3725746cec00eb9b98bbb57dd814f21bc2bf54b3)

---

# R23 — Diagnostica provider e review T0 — 2026-12-10

Identificare l’azione discreta del modo di pressione con quadratura volume/bordo e proporre un datum compatibile con il gate ASPECT. Per ExoPlaSim, confrontare le fasi native di read/init e integrazione a clock assoluto e lifecycle abbinati. Sottoporre a ratifica spettro, percorso CO₂ e profili aria/oceano/ghiaccio.

[Chiusura](../docs/arcana/R6_PROVIDER_DIAGNOSTICS_T0_R23_CLOSURE_20261210.md) · [Receipt](../experiments/r6_t0_r23/receipt.json) · [Ripristino](../experiments/r6_t0_r23/RESTORE.md)

---

# Stato corrente — R22 ASPECT e autorità T0 — 2026-12-10

Gli elementi aperti sono il residuo originale ASPECT, l’offset comune nel bilancio SP NEMO e l’inizializzazione della continuazione ExoPlaSim. Le alternative T0 richiedono scelte autoriali e nuovi bilanci. Evitare di ripetere i run già acquisiti in assenza di una nuova misura discriminante.

[Chiusura](../docs/arcana/R6_NATIVE_ASPECT_T0_R22_CLOSURE_20261210.md) · [Receipt](../experiments/r6_t0_r22/receipt.json) · [Ripristino](../experiments/r6_t0_r22/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/229ebe47c2e76ed4c6274bdaa50d7833eb6e838d/MANIFEST_RECEIPT.json)

---

# Stato corrente — Doppia ratifica autoriale dopo R21 — 2026-12-09

L'autore ratifica entrambe le decisioni proposte dopo R20. [Receipt autoriale](../experiments/r6_t0_r21/author_ratifications.json).

- A: R14 diretto è il riferimento isotopico candidato ratificato a T0 (210 Ma); tutti i sei dossier e stock elementali R12 rimangono congelati, senza selezione o ammissione fisica, senza sostituzione PRE automatica. R13/R19 FAIL preservato. Figli iniziali, disequilibrio, trasporto e ritenzione restano UNKNOWN.
- B: autorizzata la qualificazione nativa ASPECT manufactured progressiva sul runtime fissato e con preflight/criteri congelati, secondo la proposta R20. Non autorizzati restart fisici, nuovi restart nativi senza review distinta o simulazioni fisiche ARCANA. G49-E resta limitato agli operatori certificati R16; nessuna promozione scientifica automatica.

R22 deve verificare il binding della doppia ratifica e i digest delle evidenze, quindi procedere con ASPECT manufactured per stadi. Riutilizzare i runtime NEMO/XIOS e ExoPlaSim R21, senza ripetere build o benchmark acquisiti: audit salino discreto con livelli temporali, filtro e precisione I/O; diagnosi del FAIL restart segmentato ExoPlaSim e delle componenti di bilancio mancanti. Mantenere i FAIL R21 e UNBOUNDED finché nuovi controlli non qualificano uno scope distinto. Preparare alternative iniziali T0 radiative, atmosferiche e oceaniche con prior source-bound e review distinta; usare P3 per sottosistemi indipendenti soltanto se fisicamente chiusi e autorizzati. Nessun nuovo fit isotopico senza necessità, nessuna somma automatica a PRE.

CANON_R_G_SCOPE=PASS; T0-R-D=CLOSED_1_OF_8; BIOME4 storico 0/12, produzione chiusa; core efficace inattivo; Deep sotto autorità canonica separata; WORLD_HISTORY invariata. Tutte le ratifiche, soglie e verdict storici preservati.

---

# Stato corrente — R21 continuità climatica e NEMO Ocean — 2026-12-09

Gli elementi aperti sono i termini di tempo/filtro nel bilancio salino NEMO, le componenti energetiche agli estremi e la divergenza segmentata ExoPlaSim, e le condizioni radiative, termiche e idrologiche T0 con autorità autoriale. ASPECT manufactured rimane vincolato a ratifica e preflight distinti. Non ripetere il benchmark PAPA o l’anno climatico acquisito senza un nuovo termine da verificare.

[Chiusura](../docs/arcana/R6_CLIMATE_OCEAN_R21_CLOSURE_20261209.md) · [Receipt](../experiments/r6_t0_r21/receipt.json) · [Ripristino](../experiments/r6_t0_r21/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/6558e8cdf9ee7ef264b720b4d631487fe7ed2956/MANIFEST_RECEIPT.json)

---

# Stato corrente — R20 riconciliazione T0 e clima esterno — 2026-12-09

Gli elementi aperti sono il binding della build XIOS2 e la qualifica degli input PAPA, le condizioni radiative, termiche e idrologiche a T0 e gli inventari ai confini per chiudere i bilanci. La qualifica ASPECT manufactured richiede review separata. Il dossier isotopico diretto richiede un binding autoriale prima di qualunque allocazione o sostituzione PRE.

[Chiusura](../docs/arcana/R6_INITIAL_STATE_CLIMATE_R20_CLOSURE_20261209.md) · [Receipt](../experiments/r6_t0_r20/receipt.json) · [Ripristino](../experiments/r6_t0_r20/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/e9a0a0aad16e84f6f45d84525b53f5735dce7e4d/MANIFEST_RECEIPT.json)

---

# Stato corrente — R19 stato iniziale e provider scientifici — 2026-11-30

Il join tra stock elementale e isotopico richiede un riferimento alla stessa epoca e una nuova evidenza per qualunque modifica degli stock. T0-M può qualificare input 3D con autorità propria nei limiti del supporto. Per il solver rimane il difetto sui coefficienti a 496 celle/1 rank. Per ASPECT servono lʼadapter e una qualifica nativa distinta. Non risultano in FAIR gli array P7S. Gli input termici e idrologici per ExoPlaSim e NEMO restano da governare.

[Chiusura](../docs/arcana/R6_INITIAL_WORLD_R19_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r19/receipt.json) · [Ripristino](../experiments/r6_t0_r19/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/e94e99ff3b05424e0313b5e515b359d1e6395498/MANIFEST_RECEIPT.json)

---

# Stato corrente — R18 G49-E e checkpoint sperimentale — 2026-11-30

Il candidato FGMRES dispone di un postflight su un singolo sistema e non estende lo scope G49-E. Per un raffinamento fisico servono checkpoint, confini e provider compatibili. Il nuovo schema Beyer consente una futura verifica puntuale di cloud e sole dopo il join di coordinate e maschere. Restano scoperte le matrici P7S e i dati Krapp storici nella custodia FAIR. Per lʼoceano servono geometria, inizializzazione T/S e forcing termico NEMO governati. Song e Chen restano UNBOUNDED sulle proprietà non coperte.

[Chiusura](../docs/arcana/R6_G49_E_CHECKPOINT_R18_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r18/receipt.json) · [Ripristino](../experiments/r6_t0_r18/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/65974e098ad72787f3da9cc0a44998d1dfc990c1/MANIFEST_RECEIPT.json)

---

# Stato corrente — Ratifica G49-E dopo R17 — 2026-11-30

L'autore ratifica esplicitamente G49-E per l'equivalenza numerica del solver associato, esclusivamente nello scope manufactured certificato R16: mesh 62/496, rank 1/2/4/8, quadrature 16/20/24 e soglie congelate R14. Decisione attiva a livello di autorità autoriale; il binding eseguibile deve verificare proposta, certificato, manifest e scope prima dell'ammissione. Il verdetto archiviato R16 PASS_EVIDENCE_ONLY e l'inattività storica R17 sono preservati. S5 conserva FAIL storico e soglia 1e-10. Nessuna estensione automatica a nuove mesh, operatori o stati fisici.

[Receipt della ratifica](../experiments/r6_t0_r17/g49_e_author_ratification.json).

Per R18: verificare il binding della ratifica; qualificare BoomerAMG mediante garanzia SPD dell'azione completa oppure valutare un contratto Krylov separato per backend non SPD; non avviare MINRES senza preflight. Riutilizzare strumenti esistenti, evitare ripetizioni. Recuperare autorità climatiche/pedologiche e checkpoint, risolvere input oceanici e comparatori termodinamici soltanto con evidenze compatibili. G49-E non qualifica scalabilità, ASPECT nativo, restart o ammissione fisica. CANON_R_G_SCOPE PASS, T0-R-D chiuso a 1/8, BIOME4 produzione chiusa e WORLD_HISTORY invariata a T0. Tutte le ratifiche e i verdict storici restano validi.

---

# Stato corrente — R17 integrazione multidominio dei provider — 2026-11-30

Il backend BoomerAMG necessita di una giustificazione dellʼazione SPD per MINRES. La produzione BIOME4 richiede reidratazione dei cache climatologici, binding delle variabili e join di elevazione, maschere e suolo. La chiusura oceanica richiede profilo termico e confini governati. Song richiede carica, redox e osservazioni per run. Per il raffinamento manca il checkpoint con autorità e dipendenze verificabili. Deep mantiene autorità separata.

[Chiusura](../docs/arcana/R6_MULTIDOMAIN_PROVIDER_INTEGRATION_R17_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r17/receipt.json) · [Ripristino](../experiments/r6_t0_r17/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/3c4d74743cedb9762b5dac3b4d001b83e5407553/MANIFEST_RECEIPT.json)

---

# Stato corrente — R16 integrazione provider e chiusura scientifica — 2026-11-30

Per la review autoriale di G49-E, usare il certificato R16 e mantenere distinta la qualifica di scalabilità. Per il solver, la proiezione energetica identifica le rotazioni come limite del coarse a tre modi. Le prove R16 non hanno qualificato un nuovo precondizionatore. Per il confronto idrato servono carica esatta, redox e calibrazione sullo stesso P–T–X. Lʼoceano fisico richiede profili termici e condizioni al contorno governate. BIOME4 richiede i provider indicati nella matrice e Deep conserva autorità separata.

[Chiusura](../docs/arcana/R6_PROVIDER_INTEGRATION_R16_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r16/receipt.json) · [Ripristino](../experiments/r6_t0_r16/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/d5d274c3a9728f7d7178cf168d705ffa12982756/MANIFEST_RECEIPT.json)

---

# Stato corrente — R15 orchestrator-first — 2026-11-30

La slice può essere riusata dove supporto e lineage sono gli stessi. La portata fisica richiede input climatici, storage, connettività e confini governati. La qualificazione G49-E resta separata dalla review di attivazione. Per la termodinamica restano aperti il Gibbs multicomponente del nucleo e il comparatore di fusione idrata sul bulk ARCANA. ASPECT nativo e restart chiusi.

[Chiusura](../docs/arcana/R6_ORCHESTRATOR_FIRST_R15_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r15/receipt.json) · [Ripristino](../experiments/r6_t0_r15/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/cb9859a01d41766f1dd23a5382115c7c60bbcc3b/MANIFEST_RECEIPT.json)

---

# Stato corrente — Orchestrator-first e proposta R15 — 2026-11-30

L'autore ribadisce che ARCANA è principalmente orchestratore di tool scientifici: riuso di autorità e specialisti validati, adapter e minimo completamento delle lacune, secondo SCIENTIFIC_ENGINE_SUITABILITY_GATE.md già attivo. La risposta affermativa è interpretata come accordo allo sviluppo/qualificazione di G49-E, non alla sua attivazione. S5 FAIL storico, gate alternativo inattivo, ASPECT e restart chiusi.

R15 proposto: riconciliare provider/adapter effettivi, collegare i 13 contratti R14 al core R6, qualificare una slice statica/manufactured end-to-end, valutare solver e provider termodinamici esistenti prima di nuovo codice scientifico, completare replica G49-E e coarse space entro budget. CANON_R_G_SCOPE PASS, T0-R-D 1/8 e preflight chiuso, nessuna nuova ammissione fisica o avanzamento WORLD_HISTORY.

[Decisione e handoff R15](../docs/arcana/R6_ORCHESTRATOR_FIRST_AUTHOR_REAFFIRMATION_R15_HANDOFF_20261130.md)

---

# Stato corrente — chiusura P1-R14, G49-R7, P2-R5 e P3-R4 — 2026-11-30

R14 archiviato. Restano da autorizzare le prove su efficacia del coarse space e dei modi quasi nulli, la replica indipendente completa di quadratura e la chiusura fisica di inventari, fasi, EOS, confini e storage oceanico. I contratti WorldSim richiedono provider fisici e domini governati per qualunque scambio reale.

[Chiusura](../docs/arcana/R6_T0_P1R14_G49R7_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r14/receipt.json) · [Ripristino](../experiments/r6_t0_r14/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/9c2619809da8cf8dd10c2378bde32deeb31ee5a1/MANIFEST_RECEIPT.json)

---

# Stato corrente — chiusura P1-R13, P2, P3 e G49-R6 — 2026-11-30

R13 è archiviato. Restano aperti lo stock congiunto elementale-isotopico a T0, i comparatori multicomponente e di fusione, le condizioni fisiche di superficie e CMB e le leggi di scambio. G49 conserva la soglia S5 e il fallimento GAMG. La proposta alternativa e la matrice WorldSim sono registrate per una futura valutazione autorizzata.

[Chiusura](../docs/arcana/R6_T0_P1R13_G49R6_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r13/receipt.json) · [Ripristino](../experiments/r6_t0_r13/RESTORE.md) · [Matrice WorldSim](../experiments/r6_t0_r13/WORLDSIM_DEPENDENCIES.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/cda326361faab8a5dbb7e6f528ff8bb2ea368958/MANIFEST_RECEIPT.json)

---

# Stato corrente — P1-R12, CANON_R_G_SCOPE, T0-R-D e G49-R5 — 2026-11-29

Per T0-R-D, chiudere lo stato fisico delle riserve, i confini di superficie e CMB, i riferimenti Gibbs comuni, fusione idrata e reologia di assemblaggio. Il contratto ridotto alternativo è una proposta separata per valutazione autoriale. La ratifica originale e CANON_R_G_SCOPE restano acquisiti.

Per G49, isolare la differenza di assembly dominante, mantenendo soglia e oracle originali, e qualificare una strategia distribuita SPD basata sulla traccia naturale già costruita. P3 identifica geometria, radionuclidi e colonne termiche come sottosistemi candidate indipendenti. Deep resta separato.

[Handoff](../docs/arcana/R6_T0_P1R12_G49R5_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r12/receipt.json) · [Certificato](../experiments/r6_t0_r12/certificate_CANON_R_G_SCOPE.json) · [Ripristino](../experiments/r6_t0_r12/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/52eb8503bd98382067eb68f36fbe2fbb807c61bd/MANIFEST_RECEIPT.json)

---

# Stato corrente — Ratifica gravitazionale e inizializzazione Earth-like — 2026-11-29

L'autore seleziona A: riferimento radiale sferico newtoniano R=6371000 m, g=9.82 m/s², massa derivata gR²/G, rotazione separata. CANON_R_G_SCOPE: scelta autoriale acquisita, attestazione scientifica da completare; non dichiarare PASS senza verifica. ARCANA parte da condizioni simili alla Terra (quasi twin planet già differenziato), con geografia originale e storia indipendente generata da WorldSim, non una ricostruzione della storia terrestre. P1-B, P2, P3, A_FULL_MANTLE_ADAPTIVE e ratifica originale T0-R-D invariati. Nessun valore addizionale o stato fisico ammesso.

R12 proposto: ensemble Earth-like correlato con prior scientifici e vincoli geografici R11, qualificazione degli input fisici, attestazione CANON_R_G_SCOPE, confronto ad alta accuratezza S5/G49, solve distribuito end-to-end e precondizionamento. Tutti i verdict storici, maschere, canon, SOURCE, G15-R, runtime storico e D024/D025 preservati. Preflight T0-R-D chiuso, nessuna autorizzazione nuova all'esecuzione per effetto di questa registrazione. WORLD_HISTORY immutata.

[Receipt autoriale e handoff R12](../docs/arcana/R6_T0_NEWTONIAN_EARTH_LIKE_AUTHOR_SELECTION_20261129.md)

---

Chiusura storica R11 (la ratifica pendente riportata sotto è antecedente alla decisione sopra):

# Stato corrente — P1-R11, T0-R-D e G49-R4 — 2026-11-29

Per T0-R-D, vincolare la convenzione gravitazionale e le autorità per livello marino, struttura atmosferica, composizione delle riserve e domini termici. Il prior idrico R8 resta un comparatore. Servono endpoint Fe/Ni e Gibbs solidi e liquidi confrontabili, oltre alla copertura multi-ossido del mantello.

Per G49, isolare a precisione superiore l'origine del divario nei coefficienti contro S5, qualificare massa e traccia sui sistemi grandi e verificare il solve associato end-to-end con il carrier senza bootstrap. La soglia e i gate su ASPECT e restart sono invariati.

[Handoff](../docs/arcana/R6_T0_P1R11_G49R4_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r11/receipt.json) · [Ripristino](../experiments/r6_t0_r11/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/d20640039ef0389467538d608f05f27de254d571/MANIFEST_RECEIPT.json)

---

# Stato corrente — P1-R10, T0-R-D e G49-R3 — 2026-11-29

G49 richiede di isolare la quota di differenza contro S5 ormai indipendente dall'assembly MPI, qualificare lo Schur con massa di pressione e norma della traccia e integrare master/ghost senza bootstrap rank 0.

Per T0-R-D, portare a selezione la sola convenzione gravitazionale. Il dossier conserva la ratifica esistente del gate. Ricalcolare inventari vincolati ai supporti minimi di crosta e superficie senza cancellare UNKNOWN. Servono anche riferimenti Gibbs compatibili, leggi d'interfaccia e termica planetaria ammissibile.

[Handoff](../docs/arcana/R6_T0_P1R10_G49R3_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r10/receipt.json) · [Ripristino](../experiments/r6_t0_r10/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/ea891641ff3b27f41328c23d83c8ee58d7b185e9/MANIFEST_RECEIPT.json)

---

# Stato corrente — P1-R9, T0-R-D e G49-R2 — 2026-11-29

Per G49, verificare un accumulo riproducibile dei contributi off-rank del RHS, collegare ownership e vincoli distribuiti al solver e qualificare Schur e MINRES sul sistema completo. Conservare il confronto originale 10⁻¹⁰ e subordinare ASPECT e restart al suo superamento.

Per T0-R-D, chiudere l’autorità gravitazionale, il ledger elementale e isotopico, i domini Gibbs solidi e liquidi del mantello e del nucleo, pressioni e interfacce fisiche, condizioni termiche planetarie e il join PRE/D12 completo. Il receipt vincola ciascuno degli otto prerequisiti. Per T0-M resta la qualifica nativa. Per T0-C restano le leggi di assemblaggio e il bilancio di scambio sul supporto comune.

[Handoff](../docs/arcana/R6_T0_P1R9_G49R2_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r9/receipt.json) · [Ripristino](../experiments/r6_t0_r9/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/e6445ca9ab1df5d805018b77e2fa976f2c4ec4b5/MANIFEST_RECEIPT.json)

---

# Stato corrente — P1-R8, T0-R-D e G49 — 2026-11-29

1. **T0-R** — completare speciazione e stock ARCANA, copertura fusione profonda, lega calda su riferimento comune e condizioni di interfaccia. Consegnare i certificati alla ratifica T0-R-D già registrata.
2. **T0-M** — isolare e ridurre la differenza nel campo velocità G49 a 496 celle con confronti per modo e ordinamento. Conservare la tolleranza 10⁻¹⁰. Qualificare precondizionatore, metadati distribuiti dall'origine e checkpoint dopo la parità.
3. **T0-C** — ammettere supporto geografico, fase, proprietà termiche e sorgenti reali prima di usare il contratto di scambio del candidato locale.

[Handoff](../docs/arcana/R6_T0_P1R8_RADIAL_G49_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r8/receipt.json) · [Ripristino](../experiments/r6_t0_r8/RESTORE.md)

---

# Stato corrente — ratifica T0-R-D e campagna P1-R7/P2-R2/G49/P3-R2 — 2026-11-29

1. **T0-R** — chiudere inventari con O/H e volatili indipendenti, lega calda su riferimento comune, stabilità delle fasi lungo il profilo, struttura CMB e condizioni termiche di interfaccia. Il runner partirebbe soltanto dopo i certificati di stato verificati.
2. **T0-M** — collegare il kernel G49 a mapping, ownership e vincoli della triangolazione ASPECT privata. Ottenere parità di solve indipendente a un rank, poi qualificare distribuzione e precondizionatore. Vincolare separatamente autorità G43/P2 e restart.
3. **T0-C** — chiudere geometria, inventari e scambi del sottosistema locale e conservarne stati, eventi e proprietà in HistoryStore con semantica della risoluzione verificata.

[Handoff](../docs/arcana/R6_T0_P1R7_P2R2_G49_P3R2_CLOSURE_20261129.md) · [Ratifica](../experiments/r6_t0_r7/author_ratification.json) · [Receipt](../experiments/r6_t0_r7/receipt.json) · [Ripristino](../experiments/r6_t0_r7/RESTORE.md)

---

# Stato corrente — T0 differenziato, P1-R6, P2-R1, G48-S5 e P3-R1 — 2026-11-29

1. **T0-R** — esaminare e approvare separatamente il gate T0-R-D. Qualificare la lega calda e le regioni mantellari con fusione irrisolta, completare gli stock e ammettere le condizioni termiche e le interfacce. Il gate storico R4 conserva il proprio ambito.
2. **T0-M** — raccogliere gli input G43/D12 e la reologia P2, quindi sottoporre ad autorizzazione l’integrazione privata G49 con restart e bilanci nativi.
3. **T0-C** — qualificare supporto comune, sorgenti, scambi e leggi di confine dei primi due volumi silicatici. Usare HistoryStore per checkpoint e causalità con scope esplicito.

[Handoff](../docs/arcana/R6_T0_DIFFERENTIATED_P1R6_P2R1_G48S5_P3R1_CLOSURE_20261129.md) · [Gate proposto](../experiments/r6_t0_r6/t0_r_d_gate.json) · [Receipt](../experiments/r6_t0_r6/receipt.json) · [Ripristino](../experiments/r6_t0_r6/RESTORE.md)

---

# CURRENT — Differentiated T0 initialization and P2/P3 selected — 2026-11-29

Author ratifies initialization B (already differentiated at 210 Ma, source-bound conservative inventories, explicit exchange laws), P2 SOURCE_CALIBRATED_THERMOCHEMICAL and P3 MINIMUM_CLOSED_SUBSYSTEM_CAUSAL_STORE. P1-B and A_FULL_MANTLE_ADAPTIVE unchanged. This is family-level authority only; no values or physical states admitted. Next: propose separate T0-R-D candidate gate for differentiated stocks; R4 radial gate remains in force for its original scope and no new radial runs until separate approval of the new gate. P1-R6 source/phase coverage, P2/P3 implementation contracts and G48-S5 distributed assembly proposed for separately authorized bounded campaign. G48-S4 finite AMR/MPI CSR PASS preserved; native ASPECT and distributed FE assembly not yet qualified. T0-R/M/C not admitted; all canonical/physical/history execution and promotion gates remain closed. Canon v0.3.73, SOURCE, G15-R, D024/D025 unchanged. No execution implied by this record.

[Author receipt and next campaign handoff](../docs/arcana/R6_T0_DIFFERENTIATED_P2_P3_AUTHOR_SELECTION_AND_HANDOFF_20261129.md)

---

Historical closure below describes the previous campaign; its null selections are not the current authorial state.

# Stato corrente — P1-R5, G48-S4 e prodotti T0 — 2026-11-29

P1-R5 preserva il fallimento Dorogokupets a 328,9 GPa e lo riproduce con un controllo indipendente in volume. Komabayashi–Fei fornisce proprietà P–V–T ad alta pressione, ma il Gibbs hcp resta bloccato sul ramo di riferimento a 1 bar oltre 2631,7 K. Li–Scandolo, Wu e PALEOS v1.2.1 mantengono qualificazioni separate. I 28 solve SLB2011 solidi al bordo convergono. Il confronto col solidus secco segnala quattro punti in possibile fusione. Lega, partizionamento e gate radiale restano aperti.

G48-S4 supera quadratura, conservazione, gauge e convergenza sulla famiglia AMR di 62/496 celle, con residuo DG in diminuzione. Il precedente verdetto negativo S3 è preservato. MPI sintetico reale a 1/2/4/8 rank supera residui e parità seriale. L'assembly MPI nativo per celle/facce e ASPECT restano da qualificare.

T0-R, T0-M e T0-C sono prodotti progettuali separati. P2 raccoglie termochimica, termica e reologia. P3 raccoglie accoppiamento e archivio causale. Entrambi restano in attesa di ratifica. SOURCE, G15-R, P1-B, canon v0.3.73, A_FULL_MANTLE_ADAPTIVE e D024/D025 sono preservati. Zero radiali, M01, spin-up, solve globali, ASPECT, nuove traiettorie regionali o avanzamento WORLD_HISTORY.

Per T0-R, chiudere il percorso Gibbs hcp caldo e i riferimenti Fe–Ni, gli scambi Ni/O, la fusione del mantello e le autorità termiche di interfaccia. Per T0-M, ammettere input meccanici e materiali 3D, G43/D12, reologia P2 e assembly distribuito con qualifica nativa. Per T0-C, qualificare l'interfaccia conservativa e scegliere il contratto P3. La partenza da inventari differenziati resta una proposta autoriale e non modifica il gate R4.

[Handoff](../docs/arcana/R6_T0_P1R5_G48S4_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r5/receipt.json) · [Ripristino](../experiments/r6_t0_r5/RESTORE.md)

---

# Stato corrente — P1-R4, G48-S3 e raccordo termico T0 — 2026-11-29

P1-R4 ha eseguito 192 stati condizionali. SLB2011 risolve punti e transizioni campionate lungo due profili e tre composizioni. Tre risposte reattive Cp/alpha/KT passano con dimezzamento e identità termodinamiche. SLB2024 resta distinto e si arresta sulla radice di volume ad alta pressione. Il ferro puro riproduce il minimo comune hcp/liquido a 125 GPa, 4032,653 K. A 328,9 GPa il Gibbs fcc nella ricostruzione è inferiore di 7,053 kJ/mol all'incrocio hcp/liquido. Riferimenti Fe–Ni, partizionamento e radiale restano aperti.

G48-S3 supera i controlli conservativi in nove operatori sparse. Sulla famiglia isotropa, fino a 384 celle, i tassi finali L2 sono 3,05 per velocità, 2,19 per pressione e 2,21 per reazione non nulla. Nelle prove AMR locali peggiorano pressione e reazione nonostante il calo del residuo DG. Gate MPI chiuso. HistoryStore ripristina esattamente le evidenze via lineage senza tempo canonico. Criteri e fixture per P2/P3 e raccordo G43 disponibili, con selezioni aperte.

Canon v0.3.73, P1-B, A_FULL_MANTLE_ADAPTIVE, SOURCE, G15-R e D024/D025 preservati. T0 completo non ammesso. Zero chiusure radiali, ASPECT, MPI, M01, solve fisici globali, spin-up, avanzamenti WORLD_HISTORY e nuove traiettorie regionali. Nessuna campagna attiva.

Chiarire l'ordinamento hcp/fcc al limite caldo con riferimenti numerici comuni e validare Ni e O nei due serbatoi. Ampliare la copertura dell'equilibrio del mantello con transizioni, fusione e risposte unilaterali. La famiglia G48 AMR successiva deve ridurre la scala tangenziale nelle facce grossolane e verificare la reazione prima del gate MPI. Risolvere autorità di interfaccia e coordinate G43 prima di selezionare P2/P3.

[Handoff](../docs/arcana/R6_T0_P1R4_G48S3_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r4/receipt.json) · [Ripristino](../experiments/r6_t0_r4/RESTORE.md)

---

# Stato corrente — runtime parallelo FAIR, P1, G48, HistoryStore e GPU — 2026-11-29

L'executor locale seriale/multiprocessing qualifica ordine, budget atomico, affinità sui core fisici, backpressure e supervisione. FAIR offre 64 core fisici e quattro NUMA. Sui 64 stati P1 misurati, 21,76× a 64 core con parità. Il batch P–T–X raggiunge 1,87× a otto core. Pseudocomposti e pricing passano in parità con R3. SLB2011 passa quattro punti P/T condizionali aggiuntivi. Una radice coesite SLB2024 è riprodotta diagnosticamente a 150 GPa, con l'albite ancora fuori dal dominio campionato. Gibbs caldo e partizionamento fisico restano aperti.

G48 sparse supera il confronto con l'oracle denso e i controlli conservativi fino a 192 celle. Assembly a 48 celle 11,93× a 32 core. Q1 continua resta candidata, con convergenza di reazione e stabilità uniforme sotto AMR aperte. HistoryStore ripristina i quattro checkpoint da entrambi i codec. SQLite supera scritture concorrenti e interruzione simulata. Le due RTX 5090 passano i prototipi FP64, con vantaggio sui batch EOS isolati rispetto a un core e rallentamento sulla quadratura end-to-end.

P1-B, A_FULL_MANTLE_ADAPTIVE, D024/D025 e canon v0.3.73 attivi. G15-R e SOURCE verificati. P2/P3 e T0 completo aperti. Zero M01, solve fisici globali, spin-up, avanzamenti WORLD_HISTORY, nuove traiettorie regionali ed espansioni native ASPECT. Nessuna campagna attiva.

Per l'interno T0, qualificare la copertura SLB lungo il profilo con transizioni di fase, riferimenti Gibbs comuni e partizionamento di Fe, Ni e ossigeno. Per G48, verificare una famiglia AMR con reazione non banale prima dell'integrazione nativa. L'architettura MPI deve risolvere ownership, ghost e precondizionamento. Per GPU, misurare una pipeline integrata contro CPU FP64 multicore prima di rivalutare la produzione.

[Handoff](../docs/arcana/R6_FAIR_PARALLEL_QUALIFICATION_20261129.md) · [Benchmark](../experiments/r6_parallel/benchmark_summary.csv) · [Receipt](../experiments/r6_parallel/receipt.json) · [Ripristino](../experiments/r6_parallel/RESTORE.md)

---

# Stato corrente — P1-R3, G48-S2, HistoryStore-R2 — 2026-11-29

P1-B confermato. Il metodo LP con pseudocomposti, pricing adattivo e KKT passa tre punti su quattro. SLB2024 a 125 GPa e 2000 K si arresta sulla radice volumetrica. Il nucleo caldo dispone di termini di miscelazione Fe-Ni e benchmark EOS liquidi, con riferimento Gibbs solido–liquido e partizionamento ancora aperti. Zero nuove chiusure radiali. P2/P3 aperti.

G48-S2 conserva L2 e norma duale spettrale. Le tre mesh AMR mostrano ancora caduta della costante. La traccia Q1 continua supera lo screen su un operatore, con residuo 0,01308 nello spazio dei momenti DG precedente. Stabilità uniforme e consistenza della reazione ancora da qualificare.

HistoryStore-R2 ripristina byte per byte i checkpoint G46 da due codec. Un restart ASPECT a un rank nel solo intervallo sintetico G46 riproduce campi e integrali esattamente. Tre checkpoint consecutivi G15-R ripristinati da ciascun codec, con 51 chunk unici su 81 e prova di recupero dopo interruzione. Nessun avanzamento regionale.

Canon v0.3.73 verificato, G15-R sigillato, A_FULL_MANTLE_ADAPTIVE e D024/D025 attivi. T0 completo ancora bloccato. Nessun M01, spin-up, solve fisico globale o avanzamento WORLD_HISTORY. Nessuna campagna attiva.

Qualificare riferimenti Gibbs comuni, stabilità di fase e copertura P/T del mantello e del nucleo. Chiudere bilancio termochimico e termico prima di riesaminare il gate radiale. Per G48, motivare lo spazio continuo e verificare reazione e stabilità su una famiglia AMR prima di proporre ASPECT. Per HistoryStore, estendere i test di interruzione e le verifiche di replay a contesti autorizzati con risoluzione esplicita.

[Handoff](../docs/arcana/R6_P1R3_G48S2_HISTORYSTORE_R2_CLOSURE_20261129.md) · [Receipt e manifest](../experiments/r6_r3/receipt.json) · [Ripristino](../experiments/r6_r3/RESTORE.md)

---

# Stato corrente — P1-R2, G48-S0/S1, HistoryStore — 2026-11-29

P1-B confermato. P1-R2 ha 270/282 tabelle accettate ai punti di prova, 29 controlli differenziali locali e 32 inversioni volumetriche di lega. Equilibrio stabile, copertura delle transizioni e nucleo caldo non qualificati. Zero nuove chiusure radiali. P2/P3 aperti.

G48-S0/S1 PASS su sei operatori seriali, mesh da 6/13/20 celle. Inf-sup decrescente e stabilità uniforme aperta. Zero ASPECT e MPI. HistoryStore PASS sperimentale su sei layout e recupero esatto del checkpoint dell’adapter G15-R. Nessuna qualifica di restart ASPECT o archivio storico produttivo. 27 test verificati anche da nuovo download LFS.

Canon v0.3.73 verificato, G15-R 162 anni regionali sigillato, A_FULL_MANTLE_ADAPTIVE e D024/D025 attivi. Zero M01, spin-up, assegnazioni, solve fisici globali, nuove traiettorie e avanzamenti WORLD_HISTORY.

P1-R2: chiudere il Gibbs comune solido/liquido e i domini X/P/T del nucleo, poi copertura e stabilità chimica del mantello. G48: stabilità uniforme e specifica nativa prima di proporre l’espansione. HistoryStore: qualifica futura di checkpoint nativo e supporti geografici.

[Handoff](../docs/arcana/R6_P1R2_G48_S0S1_HISTORYSTORE_CLOSURE_20261129.md) · [Receipt e manifest](../experiments/p1r2_g48_history_v1/fair_delivery_receipt.json)

---

## Registro storico

<!-- P1B_CURRENT_START -->
# CURRENT — P1-B / G48, 29 novembre 2026

P1-B SOURCE_CALIBRATED_ORIGINAL_ARCANA confermato dall’autore. Prototipo radiale statico implementato; **12 tentativi di chiusura R/g falliti** nelle famiglie ridotte, nessun interno completo ammesso. **18 test PASS**; controlli EOS indipendenti, conservazione e raffinamento nei domini dichiarati. V1 non qualificata per la radice1e-10; variante privata SLB precision v2 PASS nei punti verificati, senza promuovere i profili v1. Budget EOS4024/4096. Tre alternative composizionali e nove inventari elementali chiusi sono prior da valutare, non materiali assegnati.

G48: formulazione concreta con geometria sferica annidata, arricchimento rigido e moltiplicatore normale; confronto Nitsche/near-null e prerequisiti nel progetto. DESIGN_ONLY, zero ASPECT. G15-R162anni/198solve resta PASS e sigillato; parent integralmente riverificati. P2/P3 aperti; A_FULL_MANTLE_ADAPTIVE e D024/D025 invariati. Nessun M01, nuova traiettoria, solve fisico globale, materiale canonico o avanzamento WORLD_HISTORY. Nessun solve in corso; pubblicazione e verifica remota completate; receipt e manifest collegati sotto.

[Handoff completo](../docs/arcana/R6_P1B_RADIAL_REFERENCE_G48_CLOSURE_20261129.md) · [Codice/contratti](../experiments/p1b_radial_reference_v1/README.md) · [G48 formulazione](../experiments/g48_amr_formulation_v1/FORMULATION.md).

1. Completare fonti/domini/licenze per leghe Fe-Ni-leggeri e soluzioni mantellari a sei componenti; chiudere redox/partizionamento. Congelare il prossimo esperimento prima delle prove, ricostruendo tabelle coerenti con precision v2. Non ripetere i vecchi casi ridotti falliti né usare i valori limite come nominali fisici.
2. Portare all’autore alternative composizionali e termiche/rheologiche condizionate, distinguendo prior progettuali e dati calibrati. P2/P3 e valori materiali non selezionati; nessuna promozione fisica.
3. G48: implementazione futura privata e piccoli operatori soltanto sotto nuovo contratto/ambito autorizzato; prima stabilità, geometria/C/lift/kernel/datum e residuo originale. Questa richiesta autorizza progettazione, non nuovi solve nativi.
4. Preservare G15-R e tutti i parent. Proseguire verso il primo sottosistema fisico chiuso (D024), poi Physical T1 e WORLD_HISTORY completo; non usare il prototipo radiale come storia planetaria.

[Ricevuta finale](../experiments/p1b_radial_reference_v1/fair_delivery_receipt.json). Codice e archivio GitLFS pubblicati; nuovo clone/cache vuota e inventari estratti verificati.

<!-- P1B_CURRENT_END -->

## Registro storico — non stato corrente

# CURRENT — 2026-11-29 — P1-B author selection CONFIRMED

Author selects SOURCE_CALIBRATED_ORIGINAL_ARCANA as the interior/EOS/composition/pressure family, using PREM/REM1D only as independent Earth controls. A_FULL_MANTLE_ADAPTIVE remains the computational architecture. P1 family selection is not numerical/material authority. P2/P3 selections and all new physical values remain open. Next: source data/validity and candidate static 1D coupled reference contract, then isolated candidate calculations only under explicit separate authorization. See [author selection and T0 handoff](../docs/arcana/R6_P1B_AUTHOR_SELECTION_AND_T0_REFERENCE_HANDOFF_20261129.md). Independent G48 geometrical/mechanical formulation design; no solve or rank expansion before prerequisites and separate authority. G15-R 162yr remains PASS and sealed. All physical/global/history gates closed; D024/D025 active.

---

Historical entry (before P1-B choice):

# CURRENT — Next scientific step after complete G47/G15-R/T0 delivery,2026-11-29

Delivery complete; no solver or upload remains running. Review the concrete T0 packs and obtain the author's P1interior/EOS/composition/pressure family choice, then conditionalP2 and P3first closed subsystem. Values/materials remain unassigned until separately authorized. In the independent G47 design lane, specify an actual stable native curved/weak-normal or explicit non-null formulation and its small-operator prerequisite contract; no rank expansion or fitted correction before those gates. Corrected G15-R stops at its qualified162yr cap; continuation requires new scope. Preserve all sealed roots, historical runtimes, D024/D025 and A_FULL_MANTLE_ADAPTIVE. No global physical/M01/material/canonical/WORLD_HISTORY authority inferred. See final handoff, receipt and evidence index.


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
