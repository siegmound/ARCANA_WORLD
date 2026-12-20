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

# Stato corrente — R15 orchestrator-first — 2026-11-30

R15 riusa l’adapter geologico SOURCE nella slice passata da scambio R14, ProviderRegistry, DomainStateEnvelope e provenienza a HistoryStore sperimentale. Tre celle interrogabili, una UNKNOWN. GSW 3.6.23 passa la verifica TEOS-10 su coupon statico. Le masse superano il confronto uniforme di 0,89–4,97% a volume fisso.

G49-E completa quadratura indipendente e postflight di 62 e 496 celle a 1/2/4/8 rank. S5 rimane FAIL sulla mesh grande. La variante GAMG a tre modi supera le sonde e fallisce il residuo a 650 iterazioni. Il gate alternativo è inattivo. T0-R-D resta 1/8 con preflight chiuso e CANON_R_G_SCOPE PASS.

La slice può essere riusata dove supporto e lineage sono gli stessi. La portata fisica richiede input climatici, storage, connettività e confini governati. La qualificazione G49-E resta separata dalla review di attivazione. Per la termodinamica restano aperti il Gibbs multicomponente del nucleo e il comparatore di fusione idrata sul bulk ARCANA. ASPECT nativo e restart chiusi.

[Chiusura](../docs/arcana/R6_ORCHESTRATOR_FIRST_R15_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r15/receipt.json) · [Ripristino](../experiments/r6_t0_r15/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/cb9859a01d41766f1dd23a5382115c7c60bbcc3b/MANIFEST_RECEIPT.json)

---

# Stato corrente — chiusura P1-R14, G49-R7, P2-R5 e P3-R4 — 2026-11-30

Le sei suddivisioni elementali-isotopiche dirette a T0 passano come candidati. L'inversione di stock successivi e gli stock dei figli restano aperti. G49 GAMG supera le sonde grazie ai bound per livello, ma MINRES raggiunge il limite di 650 iterazioni con residuo 5,753×10⁻⁶. Il criterio S5 e la proposta inattiva sono conservati. Il modello HWR2 non chiude l'accumulo per strato al nodo 38687. Il nodo 41955 mantiene il bilancio PRE. Tredici contratti WorldSim sono verificati su fixture. CANON_R_G_SCOPE PASS, preflight T0-R-D, ASPECT nativo e restart chiusi. Zero avanzamento fisico.

R14 archiviato. Restano da autorizzare le prove su efficacia del coarse space e dei modi quasi nulli, la replica indipendente completa di quadratura e la chiusura fisica di inventari, fasi, EOS, confini e storage oceanico. I contratti WorldSim richiedono provider fisici e domini governati per qualunque scambio reale.

[Chiusura](../docs/arcana/R6_T0_P1R14_G49R7_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r14/receipt.json) · [Ripristino](../experiments/r6_t0_r14/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/9c2619809da8cf8dd10c2378bde32deeb31ee5a1/MANIFEST_RECEIPT.json)

---

# Stato corrente — chiusura P1-R13, P2, P3 e G49-R6 — 2026-11-30

Ripresa dal WIP `691d8ac6`. I 30 confronti SLB2011 qualificano il congelamento locale sul modello ridotto. Il controllo radiogenico trova incompatibilità fra U/Th a T0 e stock elementali congelati in 6/6 candidati. Le due colonne PRE confermano il profilo statico. Il nodo 41955 chiude il bilancio con storage PRE dichiarato. Il nodo 38687 richiede storage senza tasso PRE qualificato. HistoryStore ripristina 41 chunk e due payload byte per byte.

G49 Exact, Pressure e Rational passano il postflight meccanico e falliscono la soglia storica S5. Il limite spettrale sottostimato dello smoother fine è responsabile dell'azione GAMG negativa. Il contratto numerico alternativo è inattivo. CANON_R_G_SCOPE resta PASS. Preflight, ASPECT nativo e restart chiusi. Zero evoluzione fisica.

R13 è archiviato. Restano aperti lo stock congiunto elementale-isotopico a T0, i comparatori multicomponente e di fusione, le condizioni fisiche di superficie e CMB e le leggi di scambio. G49 conserva la soglia S5 e il fallimento GAMG. La proposta alternativa e la matrice WorldSim sono registrate per una futura valutazione autorizzata.

[Chiusura](../docs/arcana/R6_T0_P1R13_G49R6_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r13/receipt.json) · [Ripristino](../experiments/r6_t0_r13/RESTORE.md) · [Matrice WorldSim](../experiments/r6_t0_r13/WORLDSIM_DEPENDENCIES.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/cda326361faab8a5dbb7e6f528ff8bb2ea368958/MANIFEST_RECEIPT.json)

---

# Stato corrente — P1-R12, CANON_R_G_SCOPE, T0-R-D e G49-R5 — 2026-11-29

CANON_R_G_SCOPE passa con raggio 6371000 m, gravità newtoniana 9,82 m/s², massa totale derivata 5,9720161608×10²⁴ kg e rotazione separata. È l'unico requisito scientifico completamente chiuso.

P1-R12 ottiene sei allocazioni condizionali Earth-like con nucleo 31,72–32,10%, senza usare il limite idrico R8. Carica molare TEOS verificata, stato delle riserve ignoto, ripristino esatto del dossier. SLB2011 ridotto passa i controlli locali. L'EOS comune del nucleo e il raccordo idrato multicomponente restano aperti.

G49 completa gli otto solve root-free. Bilanci meccanici passati. L'alta accuratezza separa l'errore storico S5 di 4,39×10⁻¹² dallo scarto fra operatori di 1,218×10⁻¹⁰. Il precondizionatore di traccia naturale funziona offline e GAMG distribuito resta negativo. Restano chiusi ASPECT, restart e preflight planetario.

Per T0-R-D, chiudere lo stato fisico delle riserve, i confini di superficie e CMB, i riferimenti Gibbs comuni, fusione idrata e reologia di assemblaggio. Il contratto ridotto alternativo è una proposta separata per valutazione autoriale. La ratifica originale e CANON_R_G_SCOPE restano acquisiti.

Per G49, isolare la differenza di assembly dominante, mantenendo soglia e oracle originali, e qualificare una strategia distribuita SPD basata sulla traccia naturale già costruita. P3 identifica geometria, radionuclidi e colonne termiche come sottosistemi candidate indipendenti. Deep resta separato.

[Handoff](../docs/arcana/R6_T0_P1R12_G49R5_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r12/receipt.json) · [Certificato](../experiments/r6_t0_r12/certificate_CANON_R_G_SCOPE.json) · [Ripristino](../experiments/r6_t0_r12/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/52eb8503bd98382067eb68f36fbe2fbb807c61bd/MANIFEST_RECEIPT.json)

---

# Stato corrente — P1-R11, T0-R-D e G49-R4 — 2026-11-29

R11 trova 96/96 witness LP con precoce vincolo geografico, riserve positive e masse crostali oceaniche e continentali separate. A quota zero resta incompatibile il prior idrico R8. Gli otto prerequisiti restano registrati individualmente. La convenzione gravitazionale attende la sola ratifica specifica. Fasi e Gibbs comuni, condizioni planetarie e riserva materiale restano aperti.

G49 riproduce direttamente matrici, RHS e vincoli S5 entro gli scarti di precisione riportati. A 8 rank l'assembly associato dal carrier distribuito coincide bit per bit col riferimento R10 senza bootstrap. Sul sistema grande la soluzione trasformata resta fuori soglia S5. Sul sistema piccolo passano i controlli SPD/MINRES. Nessun restart o solve ASPECT.

ATI fornisce un nuovo dato sorgente liquido Fe–Ni, senza gli endpoint solidi comuni. Il dossier e le maschere PRE/D12 sono ripristinati da HistoryStore. Zero integrazioni planetarie o avanzamenti WORLD_HISTORY.

Per T0-R-D, vincolare la convenzione gravitazionale e le autorità per livello marino, struttura atmosferica, composizione delle riserve e domini termici. Il prior idrico R8 resta un comparatore. Servono endpoint Fe/Ni e Gibbs solidi e liquidi confrontabili, oltre alla copertura multi-ossido del mantello.

Per G49, isolare a precisione superiore l'origine del divario nei coefficienti contro S5, qualificare massa e traccia sui sistemi grandi e verificare il solve associato end-to-end con il carrier senza bootstrap. La soglia e i gate su ASPECT e restart sono invariati.

[Handoff](../docs/arcana/R6_T0_P1R11_G49R4_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r11/receipt.json) · [Ripristino](../experiments/r6_t0_r11/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/d20640039ef0389467538d608f05f27de254d571/MANIFEST_RECEIPT.json)

---

# Stato corrente — P1-R10, T0-R-D e G49-R3 — 2026-11-29

Wei figura 1A misura una differenza fra metodi, S1 contiene un controllo distinto e S2 bcc fallisce il confronto coi marker della figura 2A. Restano aperti Gibbs comune e copertura di nucleo e mantello.

G49-R3 assembla matrice e RHS bit per bit a 1/2/4/8 rank. La metrica originale S5 resta fallita fra 1,18 e 1,23×10⁻¹⁰. La variante a blocchi SPD offline fallisce MINRES sul residuo vero. Restano aperti bootstrap topologico distribuito, precondizionatore completo, restart e ASPECT.

Il dossier statico unifica quattro scenari, chiude il bilancio con Ar riservato, separa figli radiogenici e calore, e ripristina HistoryStore esattamente. Tutti i quattro scenari falliscono i minimi di massa di crosta e oceano. Preflight T0-R-D chiuso. Zero esecuzioni planetarie e avanzamenti WORLD_HISTORY.

G49 richiede di isolare la quota di differenza contro S5 ormai indipendente dall'assembly MPI, qualificare lo Schur con massa di pressione e norma della traccia e integrare master/ghost senza bootstrap rank 0.

Per T0-R-D, portare a selezione la sola convenzione gravitazionale. Il dossier conserva la ratifica esistente del gate. Ricalcolare inventari vincolati ai supporti minimi di crosta e superficie senza cancellare UNKNOWN. Servono anche riferimenti Gibbs compatibili, leggi d'interfaccia e termica planetaria ammissibile.

[Handoff](../docs/arcana/R6_T0_P1R10_G49R3_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r10/receipt.json) · [Ripristino](../experiments/r6_t0_r10/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/ea891641ff3b27f41328c23d83c8ee58d7b185e9/MANIFEST_RECEIPT.json)

---

# Stato corrente — P1-R9, T0-R-D e G49-R2 — 2026-11-29

La diagnosi a 496 celle separa gli effetti del solver da quelli dell’assembly. Sulla stessa matrice e sullo stesso RHS, UMFPACK e MUMPS differiscono di 5,53×10⁻¹² nei coefficienti. La perturbazione del RHS domina la risposta fra assembly seriale e MPI. La soglia storica 10⁻¹⁰ resta fallita a 2/4/8 rank. Cholesky passa per il modello Schur ridotto e le firme dei master distribuiti coincidono a 1/2/4/8 rank nel prototipo. Precondizionatore completo, integrazione ASPECT e restart restano aperti.

Confermati autorità SOURCE/PRE/G43, 16 alternative a speciazione parziale da otto witness R8 e massa di crosta sul solo supporto PRE. Il runner a masse imposte passa tre sfere stratificate comprimibili con contatti termici e interfacce a raggio libero. Il candidato di trasporto di tracce ripristina byte per byte stock, autorità e dossier. Restano due prerequisiti T0-R-D bloccati e sei parziali. Nessuna integrazione radiale planetaria, solve fisico, assegnazione canonica o avanzamento WORLD_HISTORY.

Per G49, verificare un accumulo riproducibile dei contributi off-rank del RHS, collegare ownership e vincoli distribuiti al solver e qualificare Schur e MINRES sul sistema completo. Conservare il confronto originale 10⁻¹⁰ e subordinare ASPECT e restart al suo superamento.

Per T0-R-D, chiudere l’autorità gravitazionale, il ledger elementale e isotopico, i domini Gibbs solidi e liquidi del mantello e del nucleo, pressioni e interfacce fisiche, condizioni termiche planetarie e il join PRE/D12 completo. Il receipt vincola ciascuno degli otto prerequisiti. Per T0-M resta la qualifica nativa. Per T0-C restano le leggi di assemblaggio e il bilancio di scambio sul supporto comune.

[Handoff](../docs/arcana/R6_T0_P1R9_G49R2_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r9/receipt.json) · [Ripristino](../experiments/r6_t0_r9/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/e6445ca9ab1df5d805018b77e2fa976f2c4ec4b5/MANIFEST_RECEIPT.json)

---

# Stato corrente — P1-R8, T0-R-D e G49 — 2026-11-29

P1-R8 costruisce un inventario indipendente da 78 elementi. Otto scenari normalizzati su dieci passano i vincoli lineari su cinque serbatoi, con ossigeno della fonte fisso e chiusura Fe sperimentale. I 54 fallimenti R7 sono preservati. Le lacune P–T–X, la mancata compatibilità termodinamica della lega calda e l'autorità sulle condizioni di interfaccia mantengono chiuso il preflight planetario. Ratifica T0-R-D esistente conservata. Lo shooting passa le sfere analitiche, con controlli EOS e postflight di stock.

G49 ricostruisce topologia deal.II, vincoli, traccia, gauge e sistema a un rank senza leggere la numerazione S5. Passa a 62 e 496 celle. MPI PETSc/MUMPS passa a 62 celle su 2/4/8 rank. I tre casi da 496 celle falliscono la parità di velocità. I bilanci meccanici passano e il tentativo di correzione residua conserva il fallimento. Il solver associato resta esterno ad ASPECT. Bootstrap metadati rank 0, precondizionatore scalabile e restart restano aperti.

P2 verifica oggettività e dissipazione a invarianti tridimensionali. P3 conserva in HistoryStore gli stock e il dossier del candidato locale a geometria prescritta. Nessuna integrazione fisica planetaria, assegnazione canonica, M01, spin-up, solve fisico globale, traiettoria regionale o avanzamento WORLD_HISTORY. Canon, SOURCE, runtime storico, G15-R e D024/D025 preservati.

1. **T0-R** — completare speciazione e stock ARCANA, copertura fusione profonda, lega calda su riferimento comune e condizioni di interfaccia. Consegnare i certificati alla ratifica T0-R-D già registrata.
2. **T0-M** — isolare e ridurre la differenza nel campo velocità G49 a 496 celle con confronti per modo e ordinamento. Conservare la tolleranza 10⁻¹⁰. Qualificare precondizionatore, metadati distribuiti dall'origine e checkpoint dopo la parità.
3. **T0-C** — ammettere supporto geografico, fase, proprietà termiche e sorgenti reali prima di usare il contratto di scambio del candidato locale.

[Handoff](../docs/arcana/R6_T0_P1R8_RADIAL_G49_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r8/receipt.json) · [Ripristino](../experiments/r6_t0_r8/RESTORE.md)

---

# Stato corrente — ratifica T0-R-D e campagna P1-R7/P2-R2/G49/P3-R2 — 2026-11-29

T0-R-D ratificato sui byte della proposta originale, SHA256 `f45f0a86803c9b15cb1ebfd2867af7794979f9add57988c2ffd3cdde42d88657`. Il preflight scientifico resta chiuso. K14 passa i controlli differenziali e fallisce i cinque confronti di forza motrice Fe hcp con Zhai. RTpress passa l'identità locale nei record validi e ha lacune di copertura. I candidati d'inventario conservano gli elementi tracciati e hanno deficit di ossigeno nello schema ferrico provato.

P2-R2 introduce leggi candidate olivina e intervalli radiogenici di confronto. G49 supera i confronti del kernel C++ a un rank su 62/496 celle. Il solve in ASPECT, la topologia nativa e l'eventuale estensione 2/4/8 rank restano aperti. P3-R2 verifica identità, compatibilità e manifest dei certificati e ripristina esattamente il candidato locale di forsterite.

Zero integrazioni radiali, solve ASPECT, stati fisici ammessi, M01, spin-up, assegnazioni canoniche, solve fisici globali, nuove traiettorie regionali e avanzamenti WORLD_HISTORY. Canon v0.3.73, SOURCE, G15-R e D024/D025 preservati.

1. **T0-R** — chiudere inventari con O/H e volatili indipendenti, lega calda su riferimento comune, stabilità delle fasi lungo il profilo, struttura CMB e condizioni termiche di interfaccia. Il runner partirebbe soltanto dopo i certificati di stato verificati.
2. **T0-M** — collegare il kernel G49 a mapping, ownership e vincoli della triangolazione ASPECT privata. Ottenere parità di solve indipendente a un rank, poi qualificare distribuzione e precondizionatore. Vincolare separatamente autorità G43/P2 e restart.
3. **T0-C** — chiudere geometria, inventari e scambi del sottosistema locale e conservarne stati, eventi e proprietà in HistoryStore con semantica della risoluzione verificata.

[Handoff](../docs/arcana/R6_T0_P1R7_P2R2_G49_P3R2_CLOSURE_20261129.md) · [Ratifica](../experiments/r6_t0_r7/author_ratification.json) · [Receipt](../experiments/r6_t0_r7/receipt.json) · [Ripristino](../experiments/r6_t0_r7/RESTORE.md)

---

# Stato corrente — T0 differenziato, P1-R6, P2-R1, G48-S5 e P3-R1 — 2026-11-29

Selezioni autoriali confermate a livello di famiglia: A_FULL_MANTLE_ADAPTIVE, P1-B SOURCE_CALIBRATED_ORIGINAL_ARCANA, inizializzazione B differenziata a 210 Ma, P2 SOURCE_CALIBRATED_THERMOCHEMICAL e P3 MINIMUM_CLOSED_SUBSYSTEM_CAUSAL_STORE. T0-R, T0-M e T0-C restano in attesa delle rispettive autorità.

P1-R6 fornisce inventari candidati conservativi, controlli Fe/Fe–FeO Komabayashi e campioni di fusione pMELTS a bassa pressione. P2-R1 verifica fixture termiche/reologiche e raccordo G43 conservativo. G48-S5 supera assembly e solve MPI indipendenti su 62/496 celle a 1/2/4/8 rank. P3-R1 fornisce gate d’ammissione eseguibili e ripristina sei file di un checkpoint nativo G46, byte per byte.

Canon v0.3.73, SOURCE, G15-R e D024/D025 preservati. Integrazioni radiali, campagne native ASPECT, M01, spin-up, solve fisici globali, nuove traiettorie regionali e avanzamenti WORLD_HISTORY eseguiti: zero.

1. **T0-R** — esaminare e approvare separatamente il gate T0-R-D. Qualificare la lega calda e le regioni mantellari con fusione irrisolta, completare gli stock e ammettere le condizioni termiche e le interfacce. Il gate storico R4 conserva il proprio ambito.
2. **T0-M** — raccogliere gli input G43/D12 e la reologia P2, quindi sottoporre ad autorizzazione l’integrazione privata G49 con restart e bilanci nativi.
3. **T0-C** — qualificare supporto comune, sorgenti, scambi e leggi di confine dei primi due volumi silicatici. Usare HistoryStore per checkpoint e causalità con scope esplicito.

[Handoff](../docs/arcana/R6_T0_DIFFERENTIATED_P1R6_P2R1_G48S5_P3R1_CLOSURE_20261129.md) · [Gate proposto](../experiments/r6_t0_r6/t0_r_d_gate.json) · [Receipt](../experiments/r6_t0_r6/receipt.json) · [Ripristino](../experiments/r6_t0_r6/RESTORE.md)

---

# Stato corrente — P1-R5, G48-S4 e prodotti T0 — 2026-11-29

P1-R5 preserva il fallimento Dorogokupets a 328,9 GPa e lo riproduce con un controllo indipendente in volume. Komabayashi–Fei fornisce proprietà P–V–T ad alta pressione, ma il Gibbs hcp resta bloccato sul ramo di riferimento a 1 bar oltre 2631,7 K. Li–Scandolo, Wu e PALEOS v1.2.1 mantengono qualificazioni separate. I 28 solve SLB2011 solidi al bordo convergono. Il confronto col solidus secco segnala quattro punti in possibile fusione. Lega, partizionamento e gate radiale restano aperti.

G48-S4 supera quadratura, conservazione, gauge e convergenza sulla famiglia AMR di 62/496 celle, con residuo DG in diminuzione. Il precedente verdetto negativo S3 è preservato. MPI sintetico reale a 1/2/4/8 rank supera residui e parità seriale. L'assembly MPI nativo per celle/facce e ASPECT restano da qualificare.

T0-R, T0-M e T0-C sono prodotti progettuali separati. P2 raccoglie termochimica, termica e reologia. P3 raccoglie accoppiamento e archivio causale. Entrambi restano in attesa di ratifica. SOURCE, G15-R, P1-B, canon v0.3.73, A_FULL_MANTLE_ADAPTIVE e D024/D025 sono preservati. Zero radiali, M01, spin-up, solve globali, ASPECT, nuove traiettorie regionali o avanzamento WORLD_HISTORY.

Ripartire dal commit della ricevuta, con parent sigillati e contratti congelati. Il PASS MPI sintetico non ammette un lancio nativo.

[Handoff](../docs/arcana/R6_T0_P1R5_G48S4_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r5/receipt.json) · [Ripristino](../experiments/r6_t0_r5/RESTORE.md)

---

# Stato corrente — P1-R4, G48-S3 e raccordo termico T0 — 2026-11-29

P1-R4 ha eseguito 192 stati condizionali. SLB2011 risolve punti e transizioni campionate lungo due profili e tre composizioni. Tre risposte reattive Cp/alpha/KT passano con dimezzamento e identità termodinamiche. SLB2024 resta distinto e si arresta sulla radice di volume ad alta pressione. Il ferro puro riproduce il minimo comune hcp/liquido a 125 GPa, 4032,653 K. A 328,9 GPa il Gibbs fcc nella ricostruzione è inferiore di 7,053 kJ/mol all'incrocio hcp/liquido. Riferimenti Fe–Ni, partizionamento e radiale restano aperti.

G48-S3 supera i controlli conservativi in nove operatori sparse. Sulla famiglia isotropa, fino a 384 celle, i tassi finali L2 sono 3,05 per velocità, 2,19 per pressione e 2,21 per reazione non nulla. Nelle prove AMR locali peggiorano pressione e reazione nonostante il calo del residuo DG. Gate MPI chiuso. HistoryStore ripristina esattamente le evidenze via lineage senza tempo canonico. Criteri e fixture per P2/P3 e raccordo G43 disponibili, con selezioni aperte.

Canon v0.3.73, P1-B, A_FULL_MANTLE_ADAPTIVE, SOURCE, G15-R e D024/D025 preservati. T0 completo non ammesso. Zero chiusure radiali, ASPECT, MPI, M01, solve fisici globali, spin-up, avanzamenti WORLD_HISTORY e nuove traiettorie regionali. Nessuna campagna attiva.

Ripartire dal commit della ricevuta e verificare i manifest. Conservare l'ordinamento negativo delle fasi e le prove AMR fallite senza promozione.

[Handoff](../docs/arcana/R6_T0_P1R4_G48S3_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r4/receipt.json) · [Ripristino](../experiments/r6_t0_r4/RESTORE.md)

---

# Stato corrente — runtime parallelo FAIR, P1, G48, HistoryStore e GPU — 2026-11-29

L'executor locale seriale/multiprocessing qualifica ordine, budget atomico, affinità sui core fisici, backpressure e supervisione. FAIR offre 64 core fisici e quattro NUMA. Sui 64 stati P1 misurati, 21,76× a 64 core con parità. Il batch P–T–X raggiunge 1,87× a otto core. Pseudocomposti e pricing passano in parità con R3. SLB2011 passa quattro punti P/T condizionali aggiuntivi. Una radice coesite SLB2024 è riprodotta diagnosticamente a 150 GPa, con l'albite ancora fuori dal dominio campionato. Gibbs caldo e partizionamento fisico restano aperti.

G48 sparse supera il confronto con l'oracle denso e i controlli conservativi fino a 192 celle. Assembly a 48 celle 11,93× a 32 core. Q1 continua resta candidata, con convergenza di reazione e stabilità uniforme sotto AMR aperte. HistoryStore ripristina i quattro checkpoint da entrambi i codec. SQLite supera scritture concorrenti e interruzione simulata. Le due RTX 5090 passano i prototipi FP64, con vantaggio sui batch EOS isolati rispetto a un core e rallentamento sulla quadratura end-to-end.

P1-B, A_FULL_MANTLE_ADAPTIVE, D024/D025 e canon v0.3.73 attivi. G15-R e SOURCE verificati. P2/P3 e T0 completo aperti. Zero M01, solve fisici globali, spin-up, avanzamenti WORLD_HISTORY, nuove traiettorie regionali ed espansioni native ASPECT. Nessuna campagna attiva.

Ripartire dal commit della ricevuta con SHA256 verificati. Usare root separati, parent sigillati e finestre CPU concorrenti con affinità disgiunta.

[Handoff](../docs/arcana/R6_FAIR_PARALLEL_QUALIFICATION_20261129.md) · [Benchmark](../experiments/r6_parallel/benchmark_summary.csv) · [Receipt](../experiments/r6_parallel/receipt.json) · [Ripristino](../experiments/r6_parallel/RESTORE.md)

---

# Stato corrente — P1-R3, G48-S2, HistoryStore-R2 — 2026-11-29

P1-B confermato. Il metodo LP con pseudocomposti, pricing adattivo e KKT passa tre punti su quattro. SLB2024 a 125 GPa e 2000 K si arresta sulla radice volumetrica. Il nucleo caldo dispone di termini di miscelazione Fe-Ni e benchmark EOS liquidi, con riferimento Gibbs solido–liquido e partizionamento ancora aperti. Zero nuove chiusure radiali. P2/P3 aperti.

G48-S2 conserva L2 e norma duale spettrale. Le tre mesh AMR mostrano ancora caduta della costante. La traccia Q1 continua supera lo screen su un operatore, con residuo 0,01308 nello spazio dei momenti DG precedente. Stabilità uniforme e consistenza della reazione ancora da qualificare.

HistoryStore-R2 ripristina byte per byte i checkpoint G46 da due codec. Un restart ASPECT a un rank nel solo intervallo sintetico G46 riproduce campi e integrali esattamente. Tre checkpoint consecutivi G15-R ripristinati da ciascun codec, con 51 chunk unici su 81 e prova di recupero dopo interruzione. Nessun avanzamento regionale.

Canon v0.3.73 verificato, G15-R sigillato, A_FULL_MANTLE_ADAPTIVE e D024/D025 attivi. T0 completo ancora bloccato. Nessun M01, spin-up, solve fisico globale o avanzamento WORLD_HISTORY. Nessuna campagna attiva.

Ripartire dal commit della ricevuta dopo aver verificato gli hash. Creare root separati per nuove prove e usare i manifest dei parent sigillati.

[Handoff](../docs/arcana/R6_P1R3_G48S2_HISTORYSTORE_R2_CLOSURE_20261129.md) · [Receipt e manifest](../experiments/r6_r3/receipt.json) · [Ripristino](../experiments/r6_r3/RESTORE.md)

---

# Stato corrente — P1-R2, G48-S0/S1, HistoryStore — 2026-11-29

P1-B confermato. P1-R2 ha 270/282 tabelle accettate ai punti di prova, 29 controlli differenziali locali e 32 inversioni volumetriche di lega. Equilibrio stabile, copertura delle transizioni e nucleo caldo non qualificati. Zero nuove chiusure radiali. P2/P3 aperti.

G48-S0/S1 PASS su sei operatori seriali, mesh da 6/13/20 celle. Inf-sup decrescente e stabilità uniforme aperta. Zero ASPECT e MPI. HistoryStore PASS sperimentale su sei layout e recupero esatto del checkpoint dell’adapter G15-R. Nessuna qualifica di restart ASPECT o archivio storico produttivo. 27 test verificati anche da nuovo download LFS.

Canon v0.3.73 verificato, G15-R 162 anni regionali sigillato, A_FULL_MANTLE_ADAPTIVE e D024/D025 attivi. Zero M01, spin-up, assegnazioni, solve fisici globali, nuove traiettorie e avanzamenti WORLD_HISTORY.

Ripartire dal commit della receipt e dal nuovo handoff. Non rilanciare runner nei root sigillati.

[Handoff](../docs/arcana/R6_P1R2_G48_S0S1_HISTORYSTORE_CLOSURE_20261129.md) · [Receipt e manifest](../experiments/p1r2_g48_history_v1/fair_delivery_receipt.json)

---

## Registro storico

<!-- P1B_CURRENT_START -->
# CURRENT — P1-B / G48, 29 novembre 2026

P1-B SOURCE_CALIBRATED_ORIGINAL_ARCANA confermato dall’autore. Prototipo radiale statico implementato; **12 tentativi di chiusura R/g falliti** nelle famiglie ridotte, nessun interno completo ammesso. **18 test PASS**; controlli EOS indipendenti, conservazione e raffinamento nei domini dichiarati. V1 non qualificata per la radice1e-10; variante privata SLB precision v2 PASS nei punti verificati, senza promuovere i profili v1. Budget EOS4024/4096. Tre alternative composizionali e nove inventari elementali chiusi sono prior da valutare, non materiali assegnati.

G48: formulazione concreta con geometria sferica annidata, arricchimento rigido e moltiplicatore normale; confronto Nitsche/near-null e prerequisiti nel progetto. DESIGN_ONLY, zero ASPECT. G15-R162anni/198solve resta PASS e sigillato; parent integralmente riverificati. P2/P3 aperti; A_FULL_MANTLE_ADAPTIVE e D024/D025 invariati. Nessun M01, nuova traiettoria, solve fisico globale, materiale canonico o avanzamento WORLD_HISTORY. Nessun solve in corso; pubblicazione e verifica remota completate; receipt e manifest collegati sotto.

[Handoff completo](../docs/arcana/R6_P1B_RADIAL_REFERENCE_G48_CLOSURE_20261129.md) · [Codice/contratti](../experiments/p1b_radial_reference_v1/README.md) · [G48 formulazione](../experiments/g48_amr_formulation_v1/FORMULATION.md).

Leggere prima questo CURRENT e i cinque documenti operativi del ledger, poi l’handoff P1-B/G48 e la receipt. Non riavviare vecchi runner: i root sono write-once/sigillati e le tabelle v1 non superano il gate radice1e-10. Verificare branch/HEAD/status, ricevuta e manifest prima di qualsiasi nuova attività. Il corpus autore v0.3.73 è ora presente su FAIR, ZIP58ce3cc…;303documenti numerati verificati. Non inferire autorizzazioni fisiche da una selezione di famiglia o da prove sintetiche.

[Ricevuta finale](../experiments/p1b_radial_reference_v1/fair_delivery_receipt.json). Codice e archivio GitLFS pubblicati; nuovo clone/cache vuota e inventari estratti verificati.

<!-- P1B_CURRENT_END -->

## Registro storico — non stato corrente

# CURRENT — bootstrap after scientific G47/G15-R/T0 closure,2026-11-29

Read README/STATUS/NEXT_ACTION/ROADMAP/PROCEDURE/EVIDENCE_INDEX and D024/D025. Verify actual branch/HEAD/worktree; never reset newer changes. Branch r6/g36r2-fair-repair-20261127, baseline20e8dd90, scientific code12827b21, frozen SOURCE901cbb4a unchanged. All scientific jobs complete; do not relaunch controllers or sealed write-once drivers.

A G47 BLOCKED at geometry/nested-Q1 boundary prerequisite; second curved/weak reaction family design-only, no new native provider. G46 gauge/datum/raw-rank failures and bounded uniform restart scope retained. B corrected G15-R complete162yr/198native calls, no backoff; both same-provider restarts exact, original thresholds unchanged. C three T0 packs, ten choices/values still null; structural schemas only, no M01/material/physical admission.

External sealed roots under BASE/ARCANA_WORLD_EVIDENCE/R6: R6_G47_GEOMETRY_COMPATIBILITY_20261128_NEW01, R6_G15R_CORRECTED_REGIONAL_20261128_NEW01, R6_G47_T0_DECISION_PACKS_20261128_NEW01, R6_G47_THREE_TRACK_DELIVERY_VALIDATION_NEW01. Exact pins in EVIDENCE_INDEX. Full archive BASE/ARCANA_G47_DELIVERY_NEW02/G47_G15R_T0_FULL_EVIDENCE.tar.zst, SHA d91c40a3e982dd643a1dbd14a5d05bdb8ce75f60885db04a26848595e62c3bdb. Full original/local extracted inventories already verified; supplement verifies98endpoints+2T0. Preserve all failures/source snapshots.

Delivery complete: evidence branch evidence/g47-g15r-t0-20261128-new01, commitd87e06f041e47441779678bf668c9a87f82a01cd. Full fresh network clone with empty LFS storage downloaded both objects;18published SHA256and275422extracted inventory entries verified. Final receipt experiments/r6_thermo_provider_pilot_v1/g47_fair_receipt_v1.json and detailed g47_delivery_verification_v1.json bind commits, archive, manifests and reports. No scientific/native/delivery job remains running. Do not rerun sealed drivers. Next scientific action: author T0family choice and a justified small-operator native geometry/formulation contract, not more G15years or global history.

No global physical ARCANA solve, M01, new material, canonical promotion or WORLD_HISTORY advance authorized. A_FULL_MANTLE_ADAPTIVE and D024/D025 remain active. Physical T1 remains a milestone toward the full210Ma→0ka history, resources/Deep/ecology/populations and region/epoch refinement.
