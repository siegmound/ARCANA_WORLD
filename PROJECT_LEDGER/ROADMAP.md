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

# R40 — Dieci anni fisici globali — 2026-12-18

Prima evoluzione fisica globale sperimentale di dieci anni su SOURCE e operatore Maxwell-plastico a LAB termica. Proiezioni computazionali condizionali 100/1000/10000 anni e architettura a payload verificati. Modello globale canonico ancora aperto.

[Chiusura](../docs/arcana/R6_AUTONOMOUS_GLOBAL_PHYSICAL_EVOLUTION_R40_CONTINUATION_20261218.md) · [Receipt](../experiments/r6_t0_r40_continuation/receipt.json) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/6e9e7b013b93cfb360ba3ce0aca029e061b30370) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/95fed5c8e1b213e1d20640e1a01fb5dfc7dbc851)

---

# R40 — Primo anno fisico globale — 2026-12-18

Modello globale di membrana Maxwell-plastica con LAB termica, GPE conservativa e supporto basale diffuso. Evoluzione fisica sperimentale di un anno verificata, obiettivo dieci anni in corso.

[Rapporto in corso](../docs/arcana/R6_AUTONOMOUS_GLOBAL_PHYSICAL_EVOLUTION_R40_CONTINUATION_20261218.md)

---

# R40 — Qualifica fisica globale parziale — 2026-12-18

R40 inizializzazione sferica condizionale e geometria diffusa di contatto verificate. I gate della reologia globale, contatto fisico, energia e integrazione temporale restano aperti. Il requisito di 1 e 10 anni di evoluzione globale rimane incompleto.

[Rapporto](../docs/arcana/R6_AUTONOMOUS_GLOBAL_PHYSICAL_EVOLUTION_R40_20261218.md) · [Receipt](../experiments/r6_t0_r40/receipt.json) · [Replay](../experiments/r6_t0_r40/RESTORE.md)

---

# R39 — Scalabilità spaziale e temporale — 2026-12-18

P1 sparso manufactured su SOURCE completo, 128880 triangoli e 128884 DOF. Integratore adattivo regionale separato, assembly parallelo misurato e chunk durabili indicizzati. Proiezioni computazionali condizionali a 1/10/100 anni.

[Chiusura](../docs/arcana/R6_SPATIAL_TEMPORAL_SCALABILITY_R39_20261218.md) · [Receipt](../experiments/r6_t0_r39/receipt.json) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/15f3263b4dcc2ba85c3b34ac632a7115d8e1db03) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/963b36de936da1537685819c2d2feac15b509141)

---

# R38 — Continuazione temporale adattiva — 2026-12-18

Continuazione adattiva regionale oltre T2, proprietà parent aggiornate, gate geometrici separati e limiti temporali fisici. Nessuna promozione WORLD_HISTORY o M01.

[Chiusura](../docs/arcana/R6_ADAPTIVE_TEMPORAL_CONTINUATION_R38_20261218.md) · [Receipt](../experiments/r6_t0_r38/receipt.json) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/05189abf8029ccf59f0c68d6414f3f40d84a2648) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/1ba66cceb9704e164d8cf3ae0fb77e3295595608)

---

# R37 — Primo T2 regionale — 2026-12-18

Primo cammino regionale P1-B fisico di breve durata nella costruzione SOURCE_CALIBRATED_ORIGINAL_ARCANA. Elasticità analoga, creep composito, memoria di stress e coordinate co-moventi. D-024 resta attivo, gate globali indipendenti.

[Chiusura](../docs/arcana/R6_PHYSICAL_REGIME_AND_FIRST_REGIONAL_T2_R37_20261218.md) · [Receipt](../experiments/r6_t0_r37/receipt.json) · [Evidenze Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/147104ff05bb3f948dbec645df085422d38f1a45) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/b2c04e6f0bdb7f7440a784a4f1c738705a644ea2)

---

# R36 — Qualifica costitutiva nonlineare — 2026-12-18

Il padre R35 fornisce condizioni meccaniche nonlineari condizionali al patch centrale. L'ammissione fisica richiede validità P–T–stress–tasso. D-024 e P1-B attivi. MOM6 Contract B e clima manufactured PASS preservati, ASPECT FAIL preservato.

[Chiusura](../docs/arcana/R6_NONLINEAR_CONSTITUTIVE_CLOSURE_R36_20261218.md) · [Receipt](../experiments/r6_t0_r36/receipt.json)

---

# R35 — Inizializzazione fisica originale — 2026-12-18

Il padre ridotto fornisce condizioni meccaniche condizionali al ritaglio centrale. D-024 e P1-B restano in vigore. ASPECT FAIL attribuito al contributo viscoso, MOM6 Contract B R34 PASS preservato.

[Chiusura](../docs/arcana/R6_ORIGINAL_PHYSICAL_INITIALIZATION_R35_20261218.md) · [Receipt](../experiments/r6_t0_r35/receipt.json)

---

# R34 — Chiusura fisica accoppiata — 2026-12-18

Preservare P1-B e SOURCE_CALIBRATED_ORIGINAL_ARCANA. G4 manufactured e restart ripetuti. Il PASS MOM6 è locale alla colonna di Contract B. Il clima geografico e l'evoluzione regionale hanno gate propri.

[Chiusura](../docs/arcana/R6_COUPLED_PHYSICAL_CLOSURE_R34_20261218.md) · [Receipt](../experiments/r6_t0_r34/receipt.json) · [Ripristino](../experiments/r6_t0_r34/RESTORE.md) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/c1a0192148298a5ba2bd7ad2cb86a311a8fcd9dd) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/2d71de118fd4648feaf8afa5288a6acb42a0cc2a)

---

# R33 — Primo avanzamento fisico regionale — 2026-12-18

D-024 e P3 mantengono il cammino regionale indipendente. Il nuovo G4 è qualificato in scope FIXTURE_ONLY con geometria, volumi, stock, lavoro e continuation. Inizializzazione globale B e A_FULL_MANTLE_ADAPTIVE seguono i propri gate.

[Chiusura](../docs/arcana/R6_FIRST_REGIONAL_PHYSICAL_EVOLUTION_R33_CLOSURE_20261218.md) · [Receipt](../experiments/r6_t0_r33/receipt.json) · [Ripristino](../experiments/r6_t0_r33/RESTORE.md) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/9fd8e48ab8a54ee63cbaa3c7d5d9b99034c98bd2) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/4a50fd87689fe5a4d4bc9be97b5f73159bfaa6c4)

---

# R32 — Primo avanzamento fisico regionale — 2026-12-18

D-024 e P3 mantengono il cammino regionale ShellSet indipendente dai provider estranei ai suoi input. T0 globale B e A_FULL_MANTLE_ADAPTIVE seguono i propri gate. Snapshot e checkpoint regionali dipendono da un T1 accettato.

[Chiusura](../docs/arcana/R6_FIRST_WORLD_EVOLUTION_READINESS_R32_CLOSURE_20261218.md) · [Receipt](../experiments/r6_t0_r32/receipt.json) · [Ripristino](../experiments/r6_t0_r32/RESTORE.md) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/5f99c4498704b2fced92b66b22af0a125d236cc4) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/ba8ba8e78d26c684c163bc670d4b46bc2e40dc43)

---

# R31 — Geometria conforme, massa nativa e ammissione climatica geografica — 2026-12-12

R31 aggiorna i consumer senza avanzare il WORLD_HISTORY. Le storie delle risorse restano prime classi. Mesh, checkpoint e coupon hanno autorità distinte dalla raffinazione storica.

[Chiusura](../docs/arcana/R6_CONFORMING_GEOMETRY_NATIVE_MASS_GEOGRAPHIC_CLIMATE_R31_CLOSURE_20261212.md) · [Receipt](../experiments/r6_t0_r31/receipt.json) · [Ripristino](../experiments/r6_t0_r31/RESTORE.md) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/220ceb2bdcc94e1312418943944a17ebae34a42c) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/3abdf98e5b8b0c5ef5ea444b4f70c7f2f7fea1eb)

---

# R30 — Clima temporale, geometria adattiva e consumer fisici — 2026-12-12

R30 aggiorna la matrice degli otto domini, con storie naturali e RESOURCE_HISTORY autonome. Parità temporale, bilanci fisici e idoneità alla raffinazione storica sono gate indipendenti.

[Chiusura](../docs/arcana/R6_TEMPORAL_CLIMATE_ADAPTIVE_PHYSICAL_READINESS_R30_CLOSURE_20261212.md) · [Receipt](../experiments/r6_t0_r30/receipt.json) · [Ripristino](../experiments/r6_t0_r30/RESTORE.md) [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/edb69c100a8b1556832b264c037f78b350b6edd0) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/e00568e94581f2c13caa19df58d611c3b9e1c35a)

---

# R29 — Meccanica adattiva, parità di restart e consumer fisici — 2026-12-12

R29 vincola le qualificazioni a consumer espliciti del programma a 210 Ma. Il confronto AMR resta sperimentale, il restart ExoPlaSim è qualificato nella finestra corta e il preflight oceanico è parziale. Le dipendenze aperte sono conservate per gli otto domini, con zero anchor e zero avanzamenti storici.

[Chiusura](../docs/arcana/R6_ADAPTIVE_MECHANICS_RESTART_PHYSICAL_READINESS_R29_CLOSURE_20261212.md) · [Receipt](../experiments/r6_t0_r29/receipt.json) · [Ripristino](../experiments/r6_t0_r29/RESTORE.md) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/101b07f02a75e8a3e56d9c0dc7a456ae3a3ba791) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/0798fd977acf27085cb56ce8a72eef52b20191d1)

---

# R28 — Scalabilità provider e ammissione fisica — 2026-12-11

La matrice uniforme qualifica scalabilità sul dominio manufactured. La cattura AMR completa e l’ammissione fisica restano gate distinti. La chiusura T0 richiede cap, criosfera, termini di miscela e scambi fisici. Deep mantiene autorità separata. Il prodotto resta WORLD_HISTORY causale, interrogabile e selettivamente raffinabile.

[Chiusura](../docs/arcana/R6_SCALABLE_PROVIDER_PHYSICAL_ADMISSION_R28_CLOSURE_20261211.md) · [Receipt](../experiments/r6_t0_r28/receipt.json) · [Ripristino](../experiments/r6_t0_r28/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/3f87a799f3390e36e0378b100ba6ebdc2a510367)

---

# R27 — Correzione provider, conservazione nativa ed energia T0 — 2026-12-11

Il coupon ASPECT Gauss‑5/Gauss‑7 precede il confronto di risoluzione e di decomposizione. Il PASS NEMO Contract A qualifica volume e tracciante su una colonna chiusa. Il riferimento idrico comune prepara i gate di energia totale e criosfera. Gli endpoint fisici P3 e l’autorità Deep restano separati. WORLD_HISTORY resta alla stessa epoca.

[Chiusura](../docs/arcana/R6_PROVIDER_CORRECTION_T0_R27_CLOSURE_20261211.md) · [Receipt](../experiments/r6_t0_r27/receipt.json) · [Ripristino](../experiments/r6_t0_r27/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/3a0b8bc79579c26d72d8f56d039cdc6ea1834674)

---

# R26 — Discriminatori nativi e termodinamica T0 — 2026-12-11

Il coupon ASPECT uniforme con datum no fornisce un certificato manufactured. ExoPlaSim ora dispone di un discriminatore d’inizializzazione su supporto T21/L10 esterno. La chiusura T0 richiede energia e criosfera oltre ai 18 bilanci numerici aria–liquido. P3 attende due endpoint fisici indipendenti e Deep mantiene autorità separata.

[Chiusura](../docs/arcana/R6_NATIVE_DISCRIMINATORS_T0_R26_CLOSURE_20261211.md) · [Receipt](../experiments/r6_t0_r26/receipt.json) · [Ripristino](../experiments/r6_t0_r26/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/e8fe7dfd8ea2ec8a9710d2ae88c761868218f6bd)

---

# R25 — Fattibilità T0 e qualificazione provider — 2026-12-11

La chiusura aria–liquido condizionale precede i gate congiunti di ghiaccio, energia e autorità T0. P3 avanza mediante certificati distinti per gli endpoint sulla faccia condivisa. Deep mantiene autorità separata e tre gap sperimentali distinti. Nessun avanzamento WORLD_HISTORY.

[Chiusura](../docs/arcana/R6_PROVIDER_T0_R25_CLOSURE_20261211.md) · [Receipt](../experiments/r6_t0_r25/receipt.json) · [Ripristino](../experiments/r6_t0_r25/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/dff6f07bb7894fa1e01737131c587d3b50b3ab12)

---

# R24 — Qualificazione discreta e review T0 — 2026-12-11

Mantiene il predecessore ASPECT postflight, dipendenze fisiche P3 e autorità Deep. La chiusura del datum liquido è condizionale e non qualifica lo stato accoppiato. WORLD_HISTORY invariata.

[Chiusura](../docs/arcana/R6_DISCRETE_PROVIDER_T0_R24_CLOSURE_20261211.md) · [Receipt](../experiments/r6_t0_r24/receipt.json) · [Ripristino](../experiments/r6_t0_r24/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/c20f0cdcb3a7ee467344920a7b2f332c14380ea8)

---

# R23 — Diagnostica provider e review T0 — 2026-12-10

Il gate uniforme postflight ASPECT resta bloccante. Diagnostica P3 per consumer con autorità e conservazione proprie. La qualifica NEMO SP non ammette l’oceano fisico. Il prossimo benchmark esterno deve condividere supporto, clock e ledger indipendenti.

[Chiusura](../docs/arcana/R6_PROVIDER_DIAGNOSTICS_T0_R23_CLOSURE_20261210.md) · [Receipt](../experiments/r6_t0_r23/receipt.json) · [Ripristino](../experiments/r6_t0_r23/RESTORE.md)

---

# Stato corrente — R22 ASPECT e autorità T0 — 2026-12-10

Procedere per sottosistemi P3 con autorità propria e budget chiuso. La fixture di scambio governa identità e segni, mentre l’ammissione fisica richiede endpoint e forcing governati. T0-R-D chiuso a 1/8; zero avanzamenti WORLD_HISTORY.

[Chiusura](../docs/arcana/R6_NATIVE_ASPECT_T0_R22_CLOSURE_20261210.md) · [Receipt](../experiments/r6_t0_r22/receipt.json) · [Ripristino](../experiments/r6_t0_r22/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/229ebe47c2e76ed4c6274bdaa50d7833eb6e838d/MANIFEST_RECEIPT.json)

---

# Stato corrente — R21 continuità climatica e NEMO Ocean — 2026-12-09

R21 dimostra disponibilità del runtime oceanico e continuazione climatica esterna. Il ramo verso WORLD_HISTORY resta guidato da ancoraggi adattivi, contratti di scambio chiusi e autorità degli endpoint. R14, ASPECT, Deep e BIOME4 conservano gli esiti e i vincoli storici.

[Chiusura](../docs/arcana/R6_CLIMATE_OCEAN_R21_CLOSURE_20261209.md) · [Receipt](../experiments/r6_t0_r21/receipt.json) · [Ripristino](../experiments/r6_t0_r21/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/6558e8cdf9ee7ef264b720b4d631487fe7ed2956/MANIFEST_RECEIPT.json)

---

# Stato corrente — R20 riconciliazione T0 e clima esterno — 2026-12-09

R20 lega il percorso diretto R14 e qualifica campi climatici esterni. Per il percorso causale verso WORLD_HISTORY, restano da qualificare gli endpoint fisici di atmosfera, acqua e mantello, e le leggi conservative T0-C. I gate su nucleo caldo, ASPECT nativo e BIOME4 produzione restano chiusi.

[Chiusura](../docs/arcana/R6_INITIAL_STATE_CLIMATE_R20_CLOSURE_20261209.md) · [Receipt](../experiments/r6_t0_r20/receipt.json) · [Ripristino](../experiments/r6_t0_r20/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/e9a0a0aad16e84f6f45d84525b53f5735dce7e4d/MANIFEST_RECEIPT.json)

---

# Stato corrente — R19 stato iniziale e provider scientifici — 2026-11-30

R19 circoscrive il difetto degli inventari U/Th, mappa il percorso fisico indipendente e chiude le prove dei provider negli scope numerici descritti. Restano aperti qualifica nativa e scalabile, ammissione T0, clima fisico, produzione BIOME4 e avanzamento WorldHistory. Deep conserva la sua autorità.

[Chiusura](../docs/arcana/R6_INITIAL_WORLD_R19_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r19/receipt.json) · [Ripristino](../experiments/r6_t0_r19/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/e94e99ff3b05424e0313b5e515b359d1e6395498/MANIFEST_RECEIPT.json)

---

# Stato corrente — R18 G49-E e checkpoint sperimentale — 2026-11-30

Chiusura R18 per G49-E nello scope ratificato, FGMRES sul sistema manufactured e recupero sperimentale a fattore 2. Restano aperti qualifica scalabile, ammissione fisica, checkpoint fisico, produzione BIOME4, termica oceanica e comparatori di fusione. Il nucleo efficace resta inattivo.

[Chiusura](../docs/arcana/R6_G49_E_CHECKPOINT_R18_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r18/receipt.json) · [Ripristino](../experiments/r6_t0_r18/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/65974e098ad72787f3da9cc0a44998d1dfc990c1/MANIFEST_RECEIPT.json)

---

# Stato corrente — R17 integrazione multidominio dei provider — 2026-11-30

R17 integra i provider esistenti per CO₂ storica esterna e drenaggio topologico e usa le query reali del core R6 senza generare nuova storia. La qualifica del solver, il checkpoint per il raffinamento, il clima e suolo fisici, la chiusura termica oceanica e i comparatori di fusione restano aperti.

[Chiusura](../docs/arcana/R6_MULTIDOMAIN_PROVIDER_INTEGRATION_R17_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r17/receipt.json) · [Ripristino](../experiments/r6_t0_r17/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/3c4d74743cedb9762b5dac3b4d001b83e5407553/MANIFEST_RECEIPT.json)

---

# Stato corrente — R16 integrazione provider e chiusura scientifica — 2026-11-30

R16 chiude la produzione di evidenze candidate per G49-E, lʼinverso oceanico a temperatura manufactured e il riuso dei provider in HistoryStore sperimentale. Lʼattivazione G49-E resta in review autoriale. La scalabilità del solver, lʼammissione fisica oceanica, la fusione idrata e la termodinamica multicomponente del nucleo restano aperte.

[Chiusura](../docs/arcana/R6_PROVIDER_INTEGRATION_R16_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r16/receipt.json) · [Ripristino](../experiments/r6_t0_r16/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/d5d274c3a9728f7d7178cf168d705ffa12982756/MANIFEST_RECEIPT.json)

---

# Stato corrente — R15 orchestrator-first — 2026-11-30

La slice può essere riusata dove supporto e lineage sono gli stessi. La portata fisica richiede input climatici, storage, connettività e confini governati. La qualificazione G49-E resta separata dalla review di attivazione. Per la termodinamica restano aperti il Gibbs multicomponente del nucleo e il comparatore di fusione idrata sul bulk ARCANA. ASPECT nativo e restart chiusi.

[Chiusura](../docs/arcana/R6_ORCHESTRATOR_FIRST_R15_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r15/receipt.json) · [Ripristino](../experiments/r6_t0_r15/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/cb9859a01d41766f1dd23a5382115c7c60bbcc3b/MANIFEST_RECEIPT.json)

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

Il piano conserva la storia interrogabile da 210 Ma al presente, risorse, Deep, clima, suoli, idrologia, flora, fauna, popolazioni e civiltà.

[Handoff](../docs/arcana/R6_T0_P1R8_RADIAL_G49_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r8/receipt.json) · [Ripristino](../experiments/r6_t0_r8/RESTORE.md)

---

# Stato corrente — ratifica T0-R-D e campagna P1-R7/P2-R2/G49/P3-R2 — 2026-11-29

1. **T0-R** — chiudere inventari con O/H e volatili indipendenti, lega calda su riferimento comune, stabilità delle fasi lungo il profilo, struttura CMB e condizioni termiche di interfaccia. Il runner partirebbe soltanto dopo i certificati di stato verificati.
2. **T0-M** — collegare il kernel G49 a mapping, ownership e vincoli della triangolazione ASPECT privata. Ottenere parità di solve indipendente a un rank, poi qualificare distribuzione e precondizionatore. Vincolare separatamente autorità G43/P2 e restart.
3. **T0-C** — chiudere geometria, inventari e scambi del sottosistema locale e conservarne stati, eventi e proprietà in HistoryStore con semantica della risoluzione verificata.

Il percorso verso una storia interrogabile da 210 Ma al presente mantiene risorse naturali, Deep, clima, idrologia, flora, fauna, popolazioni e civiltà, con H0, CHA-1 e 12 anchor.

[Handoff](../docs/arcana/R6_T0_P1R7_P2R2_G49_P3R2_CLOSURE_20261129.md) · [Ratifica](../experiments/r6_t0_r7/author_ratification.json) · [Receipt](../experiments/r6_t0_r7/receipt.json) · [Ripristino](../experiments/r6_t0_r7/RESTORE.md)

---

# Stato corrente — T0 differenziato, P1-R6, P2-R1, G48-S5 e P3-R1 — 2026-11-29

Selezioni autoriali confermate a livello di famiglia: A_FULL_MANTLE_ADAPTIVE, P1-B SOURCE_CALIBRATED_ORIGINAL_ARCANA, inizializzazione B differenziata a 210 Ma, P2 SOURCE_CALIBRATED_THERMOCHEMICAL e P3 MINIMUM_CLOSED_SUBSYSTEM_CAUSAL_STORE. T0-R, T0-M e T0-C restano in attesa delle rispettive autorità.

1. **T0-R** — esaminare e approvare separatamente il gate T0-R-D. Qualificare la lega calda e le regioni mantellari con fusione irrisolta, completare gli stock e ammettere le condizioni termiche e le interfacce. Il gate storico R4 conserva il proprio ambito.
2. **T0-M** — raccogliere gli input G43/D12 e la reologia P2, quindi sottoporre ad autorizzazione l’integrazione privata G49 con restart e bilanci nativi.
3. **T0-C** — qualificare supporto comune, sorgenti, scambi e leggi di confine dei primi due volumi silicatici. Usare HistoryStore per checkpoint e causalità con scope esplicito.

Preservare H0, CHA-1 e 12 anchor. Il percorso causale da 210 Ma al presente comprende geologia, risorse naturali, Deep, clima, idrologia, flora, fauna, popolazioni e civiltà con interrogazione e raffinamento regionale.

[Handoff](../docs/arcana/R6_T0_DIFFERENTIATED_P1R6_P2R1_G48S5_P3R1_CLOSURE_20261129.md) · [Gate proposto](../experiments/r6_t0_r6/t0_r_d_gate.json) · [Receipt](../experiments/r6_t0_r6/receipt.json) · [Ripristino](../experiments/r6_t0_r6/RESTORE.md)

---

# Stato corrente — P1-R5, G48-S4 e prodotti T0 — 2026-11-29

P1-R5 preserva il fallimento Dorogokupets a 328,9 GPa e lo riproduce con un controllo indipendente in volume. Komabayashi–Fei fornisce proprietà P–V–T ad alta pressione, ma il Gibbs hcp resta bloccato sul ramo di riferimento a 1 bar oltre 2631,7 K. Li–Scandolo, Wu e PALEOS v1.2.1 mantengono qualificazioni separate. I 28 solve SLB2011 solidi al bordo convergono. Il confronto col solidus secco segnala quattro punti in possibile fusione. Lega, partizionamento e gate radiale restano aperti.

G48-S4 supera quadratura, conservazione, gauge e convergenza sulla famiglia AMR di 62/496 celle, con residuo DG in diminuzione. Il precedente verdetto negativo S3 è preservato. MPI sintetico reale a 1/2/4/8 rank supera residui e parità seriale. L'assembly MPI nativo per celle/facce e ASPECT restano da qualificare.

T0-R, T0-M e T0-C sono prodotti progettuali separati. P2 raccoglie termochimica, termica e reologia. P3 raccoglie accoppiamento e archivio causale. Entrambi restano in attesa di ratifica. SOURCE, G15-R, P1-B, canon v0.3.73, A_FULL_MANTLE_ADAPTIVE e D024/D025 sono preservati. Zero radiali, M01, spin-up, solve globali, ASPECT, nuove traiettorie regionali o avanzamento WORLD_HISTORY.

T0-R, T0-M e T0-C hanno dipendenze esplicite. Preservare H0, CHA-1 e 12 anchor nel percorso da 210 Ma a 0 ka per risorse naturali, Deep, flora, fauna, popolazioni e interrogazione regionale e temporale.

[Handoff](../docs/arcana/R6_T0_P1R5_G48S4_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r5/receipt.json) · [Ripristino](../experiments/r6_t0_r5/RESTORE.md)

---

# Stato corrente — P1-R4, G48-S3 e raccordo termico T0 — 2026-11-29

P1-R4 ha eseguito 192 stati condizionali. SLB2011 risolve punti e transizioni campionate lungo due profili e tre composizioni. Tre risposte reattive Cp/alpha/KT passano con dimezzamento e identità termodinamiche. SLB2024 resta distinto e si arresta sulla radice di volume ad alta pressione. Il ferro puro riproduce il minimo comune hcp/liquido a 125 GPa, 4032,653 K. A 328,9 GPa il Gibbs fcc nella ricostruzione è inferiore di 7,053 kJ/mol all'incrocio hcp/liquido. Riferimenti Fe–Ni, partizionamento e radiale restano aperti.

G48-S3 supera i controlli conservativi in nove operatori sparse. Sulla famiglia isotropa, fino a 384 celle, i tassi finali L2 sono 3,05 per velocità, 2,19 per pressione e 2,21 per reazione non nulla. Nelle prove AMR locali peggiorano pressione e reazione nonostante il calo del residuo DG. Gate MPI chiuso. HistoryStore ripristina esattamente le evidenze via lineage senza tempo canonico. Criteri e fixture per P2/P3 e raccordo G43 disponibili, con selezioni aperte.

Canon v0.3.73, P1-B, A_FULL_MANTLE_ADAPTIVE, SOURCE, G15-R e D024/D025 preservati. T0 completo non ammesso. Zero chiusure radiali, ASPECT, MPI, M01, solve fisici globali, spin-up, avanzamenti WORLD_HISTORY e nuove traiettorie regionali. Nessuna campagna attiva.

Prima di T0 completo occorrono una chiusura termo-chimica del nucleo e del mantello, raccordo G43 e reazioni AMR consistenti. Il percorso resta 210 Ma→0 ka con H0, CHA-1 e 12 anchor, includendo risorse naturali, Deep, flora, fauna, popolazioni, civiltà e interrogazione regionale e temporale.

[Handoff](../docs/arcana/R6_T0_P1R4_G48S3_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r4/receipt.json) · [Ripristino](../experiments/r6_t0_r4/RESTORE.md)

---

# Stato corrente — runtime parallelo FAIR, P1, G48, HistoryStore e GPU — 2026-11-29

L'executor locale seriale/multiprocessing qualifica ordine, budget atomico, affinità sui core fisici, backpressure e supervisione. FAIR offre 64 core fisici e quattro NUMA. Sui 64 stati P1 misurati, 21,76× a 64 core con parità. Il batch P–T–X raggiunge 1,87× a otto core. Pseudocomposti e pricing passano in parità con R3. SLB2011 passa quattro punti P/T condizionali aggiuntivi. Una radice coesite SLB2024 è riprodotta diagnosticamente a 150 GPa, con l'albite ancora fuori dal dominio campionato. Gibbs caldo e partizionamento fisico restano aperti.

G48 sparse supera il confronto con l'oracle denso e i controlli conservativi fino a 192 celle. Assembly a 48 celle 11,93× a 32 core. Q1 continua resta candidata, con convergenza di reazione e stabilità uniforme sotto AMR aperte. HistoryStore ripristina i quattro checkpoint da entrambi i codec. SQLite supera scritture concorrenti e interruzione simulata. Le due RTX 5090 passano i prototipi FP64, con vantaggio sui batch EOS isolati rispetto a un core e rallentamento sulla quadratura end-to-end.

P1-B, A_FULL_MANTLE_ADAPTIVE, D024/D025 e canon v0.3.73 attivi. G15-R e SOURCE verificati. P2/P3 e T0 completo aperti. Zero M01, solve fisici globali, spin-up, avanzamenti WORLD_HISTORY, nuove traiettorie regionali ed espansioni native ASPECT. Nessuna campagna attiva.

Usare la modalità di parallelismo adatta alla granularità. Il primo T0 completo richiede EOS, bilanci, condizioni termiche e operatore meccanico AMR qualificati. Preservare H0, CHA-1 a 66 Ma e i 12 anchor. La storia causale da 210 Ma a 0 ka include risorse, Deep, flora, fauna, popolazioni, civiltà e interrogazione con raffinamento per regione ed epoca.

[Handoff](../docs/arcana/R6_FAIR_PARALLEL_QUALIFICATION_20261129.md) · [Benchmark](../experiments/r6_parallel/benchmark_summary.csv) · [Receipt](../experiments/r6_parallel/receipt.json) · [Ripristino](../experiments/r6_parallel/RESTORE.md)

---

# Stato corrente — P1-R3, G48-S2, HistoryStore-R2 — 2026-11-29

P1-B confermato. Il metodo LP con pseudocomposti, pricing adattivo e KKT passa tre punti su quattro. SLB2024 a 125 GPa e 2000 K si arresta sulla radice volumetrica. Il nucleo caldo dispone di termini di miscelazione Fe-Ni e benchmark EOS liquidi, con riferimento Gibbs solido–liquido e partizionamento ancora aperti. Zero nuove chiusure radiali. P2/P3 aperti.

G48-S2 conserva L2 e norma duale spettrale. Le tre mesh AMR mostrano ancora caduta della costante. La traccia Q1 continua supera lo screen su un operatore, con residuo 0,01308 nello spazio dei momenti DG precedente. Stabilità uniforme e consistenza della reazione ancora da qualificare.

HistoryStore-R2 ripristina byte per byte i checkpoint G46 da due codec. Un restart ASPECT a un rank nel solo intervallo sintetico G46 riproduce campi e integrali esattamente. Tre checkpoint consecutivi G15-R ripristinati da ciascun codec, con 51 chunk unici su 81 e prova di recupero dopo interruzione. Nessun avanzamento regionale.

Canon v0.3.73 verificato, G15-R sigillato, A_FULL_MANTLE_ADAPTIVE e D024/D025 attivi. T0 completo ancora bloccato. Nessun M01, spin-up, solve fisico globale o avanzamento WORLD_HISTORY. Nessuna campagna attiva.

Il primo T0 completo richiede copertura EOS e fasi, partizionamento conservativo, chiusura termica e un operatore AMR qualificato. Preservare H0, CHA-1 a 66 Ma e i 12 anchor. La storia causale da 210 Ma a 0 ka comprende risorse, Deep, flora, fauna, popolazioni, civiltà e interrogazione con raffinamento per regione ed epoca.

[Handoff](../docs/arcana/R6_P1R3_G48S2_HISTORYSTORE_R2_CLOSURE_20261129.md) · [Receipt e manifest](../experiments/r6_r3/receipt.json) · [Ripristino](../experiments/r6_r3/RESTORE.md)

---

# Stato corrente — P1-R2, G48-S0/S1, HistoryStore — 2026-11-29

P1-B confermato. P1-R2 ha 270/282 tabelle accettate ai punti di prova, 29 controlli differenziali locali e 32 inversioni volumetriche di lega. Equilibrio stabile, copertura delle transizioni e nucleo caldo non qualificati. Zero nuove chiusure radiali. P2/P3 aperti.

G48-S0/S1 PASS su sei operatori seriali, mesh da 6/13/20 celle. Inf-sup decrescente e stabilità uniforme aperta. Zero ASPECT e MPI. HistoryStore PASS sperimentale su sei layout e recupero esatto del checkpoint dell’adapter G15-R. Nessuna qualifica di restart ASPECT o archivio storico produttivo. 27 test verificati anche da nuovo download LFS.

Canon v0.3.73 verificato, G15-R 162 anni regionali sigillato, A_FULL_MANTLE_ADAPTIVE e D024/D025 attivi. Zero M01, spin-up, assegnazioni, solve fisici globali, nuove traiettorie e avanzamenti WORLD_HISTORY.

Preservare H0, CHA-1 a 66 Ma e i 12 anchor. Il percorso causale resta 210 Ma→0 ka, includendo risorse marine e terrestri, Deep, clima, idrologia, suoli, flora, fauna, popolazioni, civiltà e interrogazione con raffinamento regionale.

[Handoff](../docs/arcana/R6_P1R2_G48_S0S1_HISTORYSTORE_CLOSURE_20261129.md) · [Receipt e manifest](../experiments/p1r2_g48_history_v1/fair_delivery_receipt.json)

---

## Registro storico

<!-- P1B_CURRENT_START -->
# CURRENT — P1-B / G48, 29 novembre 2026

P1-B SOURCE_CALIBRATED_ORIGINAL_ARCANA confermato dall’autore. Prototipo radiale statico implementato; **12 tentativi di chiusura R/g falliti** nelle famiglie ridotte, nessun interno completo ammesso. **18 test PASS**; controlli EOS indipendenti, conservazione e raffinamento nei domini dichiarati. V1 non qualificata per la radice1e-10; variante privata SLB precision v2 PASS nei punti verificati, senza promuovere i profili v1. Budget EOS4024/4096. Tre alternative composizionali e nove inventari elementali chiusi sono prior da valutare, non materiali assegnati.

G48: formulazione concreta con geometria sferica annidata, arricchimento rigido e moltiplicatore normale; confronto Nitsche/near-null e prerequisiti nel progetto. DESIGN_ONLY, zero ASPECT. G15-R162anni/198solve resta PASS e sigillato; parent integralmente riverificati. P2/P3 aperti; A_FULL_MANTLE_ADAPTIVE e D024/D025 invariati. Nessun M01, nuova traiettoria, solve fisico globale, materiale canonico o avanzamento WORLD_HISTORY. Nessun solve in corso; pubblicazione e verifica remota completate; receipt e manifest collegati sotto.

[Handoff completo](../docs/arcana/R6_P1B_RADIAL_REFERENCE_G48_CLOSURE_20261129.md) · [Codice/contratti](../experiments/p1b_radial_reference_v1/README.md) · [G48 formulazione](../experiments/g48_amr_formulation_v1/FORMULATION.md).

P1-B: passare dal dimostratore ridotto respinto a un provider composizionale/termodinamico completo e verificato, senza copiare PREM/REM1D. P2 termica e P3 reologia restano alternative condizionate. G48 indipendente: formulazione ora concreta, implementazione/stabilità/MPI ancora da qualificare. Physical T1 richiede un fenomeno chiuso con autorità T0 e interfacce/reazioni reali.

Obiettivo ultimo WORLD_HISTORY210Ma→0ka: geologia/topografia/batimetria, risorse anche marine/acquatiche, Deep con leggi/budget propri, clima/acqua/suoli, flora/fauna, popolazioni e civiltà; query regione/epoca/processo e raffinamento derivato con lineage/incertezza/anchor consistency. Conservare12anchor[200,125,120,20,15,14,13,12,11,10,5,0]ka,CHA-1a66Ma,H0sigillato e500000000000byte provvisori; stored_exact/derived_refinement/missing_resolution espliciti. Nessun avanzamento autorizzato.

[Ricevuta finale](../experiments/p1b_radial_reference_v1/fair_delivery_receipt.json). Codice e archivio GitLFS pubblicati; nuovo clone/cache vuota e inventari estratti verificati.

<!-- P1B_CURRENT_END -->

## Registro storico — non stato corrente

# CURRENT — Roadmap after G47/G15-R/T0,2026-11-29

1. Transport closed: full GitHub LFS payload, fresh remote download,18file checksums and275422extracted inventory members verified; final receipt published with evidence commitd87e06f041e47441779678bf668c9a87f82a01cd. Scientific verdicts remain independent; delivery is not physical promotion.
2. G47: geometry incompatibility established and nested-Q1 prerequisite rejected. Conditional curved-space/weak-normal-reaction design and pinned API audit available. Need an actual justified stable native provider, H/C/lift/ghost and full small operator checks before rank/datum expansion; no arbitrary load or velocity correction. G46 historic near-null/datum/raw-rank blockers unchanged.
3. Corrected G15-R regional qualification complete at162yr with198native calls and exact same-provider restart. Preserve original tolerances and all failed attempts; stop at authorization cap. This is not global T0 or a world-history window.
4. T0 author pathway: P1original source-calibrated interior/EOS/composition/pressure, conditionalP2thermal/rheological/source/initialization family, P3interface and first closed subsystem/retention. All10choices and values remain null; no material or M01. Real noncoincident SHELLS-ASPECT transfer must qualify adjoint/force/moment/work, physical normal reaction and OneBar ownership.
5. D024: minimum physically closed subsystem→Physical T1→WORLD_HISTORY210Ma→0ka including final200ka. Geological evolution/resources marine-aquatic, Deep with independent approved laws/energy, climate/water/erosion/soil/biomes, flora/fauna and populations/settlements/civilizations. Native HistoryStore/query by epoch-region-process, derived refinement with parent/anchor consistency, convergence and uncertainty; missing resolution explicit.12anchors,CHA-1,H0 and500000000000byte provisional budget preserved. No all-engine readiness gate.

A_FULL_MANTLE_ADAPTIVE; D024/D025ACTIVE; physical_T1=null; all physical/canonical/production flags false; WORLD_HISTORY advance0. See final handoff and receipts; no new native authority inferred.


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
