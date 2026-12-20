# PORTABLE_SURVIVAL_SEAL:ADMIN:1 · 2026-12-20 · sospensione amministrativa

<!-- PORTABLE_SURVIVAL_SEAL:ADMIN:1
{"author": "ARCANA author mandate, executed by Codex", "date": "2026-12-20", "decision": "SUSPENDED_BY_AUTHOR_RESOURCE_LIMIT", "delta_s": 0, "id": "PORTABLE_SURVIVAL_SEAL:ADMIN:1", "manifest_sha256": "ab376728ba54790fab70615e1d4facedb1f9e44f44f478938ef203180d8063b5", "parent": "1fdf8b86477d502318972ef73305e6ed611e17fa", "tag": "arcana-portable-seal-r46i-20261220", "type": "administrative suspension", "verified_public_commit": "587632a96fe723cc4bcd3a77c38cc111c48c0f66"}
-->

Mandato dell'autore per la prevista perdita di accesso a FAIR. Parent R46-I `1fdf8b86477d502318972ef73305e6ed611e17fa`. Delta 0 s, R44 a 1047434469304.6006 s. Nessun nuovo solver, nessuna evoluzione o modifica del canone. SUSPENDED_BY_AUTHOR_RESOURCE_LIMIT e PRODUCTION_NOT_AUTHORIZED.

- P0 · [GitHub Actions](https://github.com/siegmound/ARCANA_WORLD/actions/runs/50650000902) ha verificato l'inventario Git R46-I, il catalogo, gli input fissati e la fixture T0. Verificati 53 oggetti LFS. Due bundle e materiali extra nel core privato. P0 esterno incompleto.
- P1 · Input di costruzione parziali, starter locale controllato. Runtime e componenti upstream da riqualificare sulla macchina futura.
- P2 · Cold restore locale del pacchetto opzionale con 319 oggetti e 78 campi sui tre rami. Autonomia di restart sconosciuta.
- P3/P4 · Log causali e Viewer nel core, pivot e archivi originali a rischio alla perdita di accesso. Nessuna cancellazione degli originali. [Dettagli](../LOSS_AND_LIMITATIONS.md).
- [Manifest](../PORTABLE_SEAL_MANIFEST.json) SHA256 `ab376728ba54790fab70615e1d4facedb1f9e44f44f478938ef203180d8063b5`. [Ricevuta](../SEAL_RECEIPT.json). Verificare il tag annotato arcana-portable-seal-r46i-20261220 esternamente. Trasferimento privato in attesa del titolare. [Condizioni di riapertura](../UNSEAL_AND_REBUILD.md).

# R46-I · R46I:PUBLISH:1 · 2026-12-20 · verifica remota

<!-- R46I:PUBLISH:1
{"authority": "D-R46I", "commit": "4bff386e1afb33befd67a86d966125c4d2486a20", "custody": {"campaign": 310164307968, "r46i": 89669632, "stage": "after independent restore and scratch release, before publication receipt", "tree": 569553571840}, "date": "2026-12-20", "export_sha256": "e4ec2bb1069e6d2cc537cc0cac02a45780332d3aa519b18e8538618f009b2cca", "id": "R46I:PUBLISH:1", "parent": "R46I:ADMIN:1", "phase": "R46-I", "physical_advances": 0, "remote": {"counts": {"artifacts": 25, "campaigns": 8, "checkpoints": 149, "cleanup_receipts": 1, "decisions": 3, "documents": 18, "edges": 949, "events": 215, "gates": 15, "holds": 5, "locations": 0, "tests": 14, "tools": 2, "tracked": 51141}, "meta": {"head": "4bff386e1afb33befd67a86d966125c4d2486a20", "inventory": null, "no_fts": false, "schema": 1, "scope": "campaign"}}, "result": "VERIFIED", "tests": 177, "type": "publication"}
-->

Completata la pubblicazione autorizzata D-R46I del commit amministrativo `4bff386e1afb33befd67a86d966125c4d2486a20` su r6/g36r2-fair-repair-20261127. Clone GitHub indipendente senza oggetti condivisi, SHA, collegamenti operativi, viste, indice e 177 test verificati. Export redatto SHA256 `e4ec2bb1069e6d2cc537cc0cac02a45780332d3aa519b18e8538618f009b2cca`. Nessun nuovo payload LFS. Custodia dopo rilascio del clone di prova, campagna 310164307968 B e albero 569553571840 B. Il riferimento Git di questa registrazione si verifica esternamente. Stesso checkpoint di R46I:ADMIN:1, delta 0 s, canone invariato, hold e gate aperti. R47-P e produzione NOT_AUTHORIZED.

# R46-I · R46I:ADMIN:1 · 2026-12-20 · chiusura amministrativa locale

<!-- R46I:ADMIN:1
{"authority": "D-R46I", "checkpoint": "r6checkpoint_ad7337d039d61a10f3bf31901e5e0a091521454648da8a0d9a12d8d76eea80be", "date": "2026-12-20", "delta_s": 0, "id": "R46I:ADMIN:1", "manifest": "31d47bde8091216c83146c3a55bd7fa524b7eae1985edbf643c5994b7858ab32", "parent": "277ea4fc0f919f2313a84ab12a77eb5f29dafe7d", "phase": "R46-I", "type": "admin"}
-->

Mandato D-R46I, parent R46-H. [Rapporto](../docs/arcana/R6_R46I_ORGANIZATION_INDEX_20261220.md) · [Receipt](../experiments/r6_t0_r46i/receipt.json) · [Indice](../experiments/r6_t0_r46i/index_validation.json). Commit di verifica amministrativa `6e6ba278456bc2f53e3068b1779eaa7134e35848`. GitHub in attesa di riscontro al momento di questa transazione.

- Custodia del lotto in B, campagna 310735437824 più 10960896 iniziali di staging → 310157291520 e albero 573278851072 → 569545293824. Ritirati 2 checkout verificati e 15 directory di test. Zero rollback R46-I. R34 mantenuto. 13 checkout residui, 140 radici REVIEW_UNKNOWN al censimento. PARTIAL_SHARED_HOLDS.
- Schema 1, 2321440 percorsi, 51132 file Git alla verifica amministrativa, 25 artefatti, 149 checkpoint, 215 eventi, 949 relazioni validate. Puntatori storici corretti e viste generate da questo registro.
- Test 156 + 3 + 4 + 9 e 5 prove indice PASS. Due Viewer, 18 frame HTTP. Verificati 16 contenitori, ripristino amministrativo privato su radice distinta con 73 file oltre al manifest. SHA256 archivio `4cd606c180fe423b58699f68278947b748200be794e016ed241ac99e78bee14a`, manifest `31d47bde8091216c83146c3a55bd7fa524b7eae1985edbf643c5994b7858ab32`.
- Clock e canone invariati. Zero avanzamenti. Conservati FAIL ASPECT, controller PARTIAL e NO_GAIN. Produzione NOT_AUTHORIZED. [Gate](OPEN_GATES.md) e [proposta successiva](ROADMAP.md) richiedono un mandato separato.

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

R40 obiettivo raggiunto: dieci anni fisici globali, 315576000 s, del modello originale authorial coerente a LAB termica. 13 passi accettati, un rifiuto produttivo preservato, 14 checkpoint a tre rami. Audit indipendente PASS. T0-R-D CLOSED_1_OF_8.

[Chiusura](../docs/arcana/R6_AUTONOMOUS_GLOBAL_PHYSICAL_EVOLUTION_R40_CONTINUATION_20261218.md) · [Receipt](../experiments/r6_t0_r40_continuation/receipt.json) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/6e9e7b013b93cfb360ba3ce0aca029e061b30370) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/95fed5c8e1b213e1d20640e1a01fb5dfc7dbc851)

---

# R40 — Primo anno fisico globale — 2026-12-18

Prima evoluzione fisica globale del modello authorial R40: un anno raggiunto e audit indipendente PASS. Tre passi accettati, un rifiuto preservato. Continuazione automatica verso dieci anni in corso.

[Rapporto in corso](../docs/arcana/R6_AUTONOMOUS_GLOBAL_PHYSICAL_EVOLUTION_R40_CONTINUATION_20261218.md)

---

# R40 — Qualifica fisica globale parziale — 2026-12-18

R40 parziale. Candidato idrostatico sferico globale su 128880 triangoli SOURCE, quattro inventari conservati e pressione normale chiusa. Convergenza numerica secante regolarizzata, gate raw e Coulomb FAIL. Nessun tempo fisico globale ammesso. R39 e T0-R-D CLOSED_1_OF_8 preservati.

Pubblicazione R40 autorizzata e completata. Ripristino Git LFS indipendente dei 14 file esatti, replay bitwise dei sei payload statici e 156 regressioni PASS. [Evidenza GitHub](https://github.com/siegmound/ARCANA_WORLD/tree/f546ad12ead95baa6c890229192627534c7c8237).

[Rapporto](../docs/arcana/R6_AUTONOMOUS_GLOBAL_PHYSICAL_EVOLUTION_R40_20261218.md) · [Receipt](../experiments/r6_t0_r40/receipt.json) · [Replay](../experiments/r6_t0_r40/RESTORE.md)

---

# R39 — Scalabilità spaziale e temporale — 2026-12-18

R39 PASS estensione regionale di 0,0002 s fino a 16,691298790960253 s. Guard GPE del ramo superiore limita il margine residuo a 0,0000607434 s. Nove benchmark spaziali manufactured e tre benchmark globali temporali fino a 3600 s PASS. T0-R-D CLOSED_1_OF_8.

[Chiusura](../docs/arcana/R6_SPATIAL_TEMPORAL_SCALABILITY_R39_20261218.md) · [Receipt](../experiments/r6_t0_r39/receipt.json) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/15f3263b4dcc2ba85c3b34ac632a7115d8e1db03) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/963b36de936da1537685819c2d2feac15b509141)

---

# R38 — Continuazione temporale adattiva — 2026-12-18

R38 estensione regionale qualificata parziale fino a 16,691098790960254 s. Otto passi accettati, 32 rifiutati. Traguardo 60 s incompleto. T0-R-D CLOSED_1_OF_8.

[Chiusura](../docs/arcana/R6_ADAPTIVE_TEMPORAL_CONTINUATION_R38_20261218.md) · [Receipt](../experiments/r6_t0_r38/receipt.json) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/05189abf8029ccf59f0c68d6414f3f40d84a2648) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/1ba66cceb9704e164d8cf3ae0fb77e3295595608)

---

# R37 — Primo T2 regionale — 2026-12-18

R37 PASS primo T0→T1→T2 fisico regionale del modello viscoelastico ratificato. Due passi da 6,66824868967026 s, T2 a 13,33649737934052 s. Riavvio effettivo identico alla continuazione. R36 viscoso FAIL fisico preservato. T0-R-D CLOSED_1_OF_8.

[Chiusura](../docs/arcana/R6_PHYSICAL_REGIME_AND_FIRST_REGIONAL_T2_R37_20261218.md) · [Receipt](../experiments/r6_t0_r37/receipt.json) · [Evidenze Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/147104ff05bb3f948dbec645df085422d38f1a45) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/b2c04e6f0bdb7f7440a784a4f1c738705a644ea2)

---

# R36 — Qualifica costitutiva nonlineare — 2026-12-18

R36 qualifica sei soluzioni nonlineari diagnostiche e i rispettivi replay. Meccanica PASS, limite R35 FAIL costitutivo, raw PASS matematico con dominio fisico FAIL. T0 fisico, Δt, T1/T2 assenti. T0-R-D CLOSED_1_OF_8.

[Chiusura](../docs/arcana/R6_NONLINEAR_CONSTITUTIVE_CLOSURE_R36_20261218.md) · [Receipt](../experiments/r6_t0_r36/receipt.json)

---

# R35 — Inizializzazione fisica originale — 2026-12-18

R35 esegue quattro soluzioni meccaniche condizionali sul padre 4×4 della placca 5. Bilanci PASS, fit costitutivo nonlineare FAIL. ExoPlaSim due prove native manufactured PASS sui post; T1 fisico assente. T0-R-D CLOSED_1_OF_8.

[Chiusura](../docs/arcana/R6_ORIGINAL_PHYSICAL_INITIALIZATION_R35_20261218.md) · [Receipt](../experiments/r6_t0_r35/receipt.json)

---

# R34 — Chiusura fisica accoppiata — 2026-12-18

R34 chiude MOM6 Contract B manufactured in tutte le tre varianti. ASPECT riproduce la traccia Q2 e fallisce forza/lavoro integrati. G2/G3 ancora aperti e T1 fisico assente. T0-R-D CLOSED_1_OF_8.

[Chiusura](../docs/arcana/R6_COUPLED_PHYSICAL_CLOSURE_R34_20261218.md) · [Receipt](../experiments/r6_t0_r34/receipt.json) · [Ripristino](../experiments/r6_t0_r34/RESTORE.md) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/c1a0192148298a5ba2bd7ad2cb86a311a8fcd9dd) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/2d71de118fd4648feaf8afa5288a6acb42a0cc2a)

---

# R33 — Primo avanzamento fisico regionale — 2026-12-18

R33 seleziona il ritaglio interno della placca 5. G4 manufactured e restart passano; i carichi e la reologia G2/G3 tengono il primo T1 fisico al gate. Traccia ASPECT a flusso compatibile, MOM6 nativo a t=0 verificato. T0-R-D CLOSED_1_OF_8.

[Chiusura](../docs/arcana/R6_FIRST_REGIONAL_PHYSICAL_EVOLUTION_R33_CLOSURE_20261218.md) · [Receipt](../experiments/r6_t0_r33/receipt.json) · [Ripristino](../experiments/r6_t0_r33/RESTORE.md) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/9fd8e48ab8a54ee63cbaa3c7d5d9b99034c98bd2) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/4a50fd87689fe5a4d4bc9be97b5f73159bfaa6c4)

---

# R32 — Primo avanzamento fisico regionale — 2026-12-18

G1 passa per il ritaglio autentico della placca 5. Il T1 deformante resta bloccato su G2–G4. ASPECT attribuisce il difetto alla traccia affine; MOM6 osserva la geometria orizzontale chiusa a 5×5 e si ferma su HBBL. T0-R-D CLOSED_1_OF_8.

[Chiusura](../docs/arcana/R6_FIRST_WORLD_EVOLUTION_READINESS_R32_CLOSURE_20261218.md) · [Receipt](../experiments/r6_t0_r32/receipt.json) · [Ripristino](../experiments/r6_t0_r32/RESTORE.md) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/5f99c4498704b2fced92b66b22af0a125d236cc4) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/ba8ba8e78d26c684c163bc670d4b46bc2e40dc43)

---

# R31 — Geometria conforme, massa nativa e ammissione climatica geografica — 2026-12-12

Il coupon Q4 passa sulle 180 sottofacce. ASPECT AMR seriale resta FAIL per il termine noto con lift affine e il residuo. MOM6 e clima geografico restano BLOCKED. T0-R-D CLOSED_1_OF_8.

[Chiusura](../docs/arcana/R6_CONFORMING_GEOMETRY_NATIVE_MASS_GEOGRAPHIC_CLIMATE_R31_CLOSURE_20261212.md) · [Receipt](../experiments/r6_t0_r31/receipt.json) · [Ripristino](../experiments/r6_t0_r31/RESTORE.md) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/220ceb2bdcc94e1312418943944a17ebae34a42c) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/3abdf98e5b8b0c5ef5ea444b4f70c7f2f7fea1eb)

---

# R30 — Clima temporale, geometria adattiva e consumer fisici — 2026-12-12

R30 riproduce il difetto del modo di pressione con la proiezione Q2 delle 180 sottofacce. ExoPlaSim annuale PASS_ANNUAL_TESTED_BOUNDARY, semestrale PASS_SEMIANNUAL_TESTED_BOUNDARIES. Coupon PASS. MOM6 e clima geografico restano ai gate. T0-R-D CLOSED_1_OF_8.

[Chiusura](../docs/arcana/R6_TEMPORAL_CLIMATE_ADAPTIVE_PHYSICAL_READINESS_R30_CLOSURE_20261212.md) · [Receipt](../experiments/r6_t0_r30/receipt.json) · [Ripristino](../experiments/r6_t0_r30/RESTORE.md) [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/edb69c100a8b1556832b264c037f78b350b6edd0) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/e00568e94581f2c13caa19df58d611c3b9e1c35a)

---

# R29 — Meccanica adattiva, parità di restart e consumer fisici — 2026-12-12

ExoPlaSim passa il restart segmentato nella finestra corta esterna dopo la correzione di drhs. ASPECT AMR seriale fallisce sui gate di pressione e interfaccia. MOM6 resta al preflight. T0-R-D registra 1 PASS, 5 PARTIAL e 2 BLOCKED. FAIR verificato nella custodia locale. Estratto GitHub ripristinato da un clone con cache LFS vuota.

[Chiusura](../docs/arcana/R6_ADAPTIVE_MECHANICS_RESTART_PHYSICAL_READINESS_R29_CLOSURE_20261212.md) · [Receipt](../experiments/r6_t0_r29/receipt.json) · [Ripristino](../experiments/r6_t0_r29/RESTORE.md) · [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/101b07f02a75e8a3e56d9c0dc7a456ae3a3ba791) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/0798fd977acf27085cb56ce8a72eef52b20191d1)

---

# R28 — Scalabilità provider e ammissione fisica — 2026-12-11

ASPECT uniforme Gauss‑5/Gauss‑7 PASS a 1/2/4/8 rank su 768 celle. AMR si ferma al gate di evidenza su 187 celle. ExoPlaSim localizza in drhs il primo input divergente e conserva il FAIL segmentato. Il coupon fisico-manufactured di massa passa nel ledger isolato. NEMO Contract B e P3 restano bloccati. Otto requisiti T0-R-D e un PASS.

[Chiusura](../docs/arcana/R6_SCALABLE_PROVIDER_PHYSICAL_ADMISSION_R28_CLOSURE_20261211.md) · [Receipt](../experiments/r6_t0_r28/receipt.json) · [Ripristino](../experiments/r6_t0_r28/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/3f87a799f3390e36e0378b100ba6ebdc2a510367)

---

# R27 — Correzione provider, conservazione nativa ed energia T0 — 2026-12-11

ASPECT Gauss‑5/Gauss‑7 passa nel benchmark manufactured uniforme. ExoPlaSim conserva spm con parità strumentale, mentre il restart segmentato resta FAIL dopo il primo aggiornamento diabatico. NEMO Contract A PASS sui tre casi per volume e tracciante. Il riferimento idrico di fase supporta 18 inventari condizionali. P3, massa fisica, energia totale e selezione T0 restano bloccati. CANON_R_G_SCOPE PASS e T0-R-D CLOSED_1_OF_8.

[Chiusura](../docs/arcana/R6_PROVIDER_CORRECTION_T0_R27_CLOSURE_20261211.md) · [Receipt](../experiments/r6_t0_r27/receipt.json) · [Ripristino](../experiments/r6_t0_r27/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/3a0b8bc79579c26d72d8f56d039cdc6ea1834674)

---

# R26 — Discriminatori nativi e termodinamica T0 — 2026-12-11

ASPECT manufactured uniforme PASS con datum no al gate originale. La parità d’instrumentazione ExoPlaSim passa, con la prima divergenza comparabile in spm dopo surfini. Il FAIL del restart segmentato resta. Il sottointervallo GSW qualificato consente sei chiusure liquide condizionali A fredde. Ghiaccio, energia congiunta e T0 canonico restano aperti. Identità native NEMO/XIOS R21 recuperate. CANON_R_G_SCOPE PASS e T0-R-D CLOSED_1_OF_8.

[Chiusura](../docs/arcana/R6_NATIVE_DISCRIMINATORS_T0_R26_CLOSURE_20261211.md) · [Receipt](../experiments/r6_t0_r26/receipt.json) · [Ripristino](../experiments/r6_t0_r26/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/e8fe7dfd8ea2ec8a9710d2ae88c761868218f6bd)

---

# R25 — Fattibilità T0 e qualificazione provider — 2026-12-11

R25 completa la parte offline. Dodici accoppiamenti condizionali aria/liquido chiudono numericamente nei candidati A v1 caldi e B v2 freddi. Ghiaccio, energia e autorità T0 restano aperti. Run ASPECT ed ExoPlaSim bloccati per ratifica specifica. NEMO verificato al preflight, con massa fisica di acqua e soluti ancora bloccata. CANON_R_G_SCOPE PASS e T0-R-D CLOSED_1_OF_8.

[Chiusura](../docs/arcana/R6_PROVIDER_T0_R25_CLOSURE_20261211.md) · [Receipt](../experiments/r6_t0_r25/receipt.json) · [Ripristino](../experiments/r6_t0_r25/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/dff6f07bb7894fa1e01737131c587d3b50b3ab12)

---

# R24 — Qualificazione discreta e review T0 — 2026-12-11

R24 pubblicato e ripristinato. La quadratura di volume ASPECT Gauss-3 spiega il difetto, con FAIL post-datum preservato. I dodici profili atmosferici falliscono il limite condizionale di vapore, mentre i dodici datum liquidi chiudono i soli stock richiesti. T0-R-D CLOSED_1_OF_8.

[Chiusura](../docs/arcana/R6_DISCRETE_PROVIDER_T0_R24_CLOSURE_20261211.md) · [Receipt](../experiments/r6_t0_r24/receipt.json) · [Ripristino](../experiments/r6_t0_r24/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/c20f0cdcb3a7ee467344920a7b2f332c14380ea8)

---

# R23 — Pubblicazione GitHub verificata — 2026-12-11

R23 è pubblicato su GitHub LFS. Il ripristino indipendente ha verificato 52 file, con 155 test passati. Il gate ASPECT post-datum resta FAIL, il PASS SP resta circoscritto al PAPA ricostruito e T0-R-D è CLOSED_1_OF_8.

[Chiusura](../docs/arcana/R6_PROVIDER_DIAGNOSTICS_T0_R23_CLOSURE_20261210.md) · [Receipt](../experiments/r6_t0_r23/receipt.json) · [Ripristino](../experiments/r6_t0_r23/RESTORE.md) · [GitHub LFS](https://github.com/siegmound/ARCANA_WORLD/tree/3725746cec00eb9b98bbb57dd814f21bc2bf54b3)

---

# R23 — Diagnostica provider e review T0 — 2026-12-10

ASPECT passa il residuo originale prima della normalizzazione di pressione e fallisce dopo il datum di superficie. NEMO chiude SP nel solo audit ricostruito PAPA. ExoPlaSim mantiene FAIL segmentato e UNBOUNDED. T0 conserva dodici testimoni, nessuna selezione.

[Chiusura](../docs/arcana/R6_PROVIDER_DIAGNOSTICS_T0_R23_CLOSURE_20261210.md) · [Receipt](../experiments/r6_t0_r23/receipt.json) · [Ripristino](../experiments/r6_t0_r23/RESTORE.md)

---

# Stato corrente — R22 ASPECT e autorità T0 — 2026-12-10

R14 diretto è il riferimento candidato ratificato. ASPECT nativo registra e verifica assembly/RHS e traccia sul caso uniforme. Il residuo originale fallisce e ferma AMR/MPI. NEMO conserva il FAIL salino anche su due livelli. ExoPlaSim diverge al primo passo post-split. Fixture di scambio chiusa e due scenari T0 pronti per review.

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

XIOS2 e NEMO Ocean 4.2.0 compilano con MPI/NetCDF parallelo verificati. PAPA completa 240 passi, con calore/acqua equivalente PASS nello scope e sale FAIL. ExoPlaSim prosegue dal checkpoint R20 e fallisce la parità segmentata. Bilanci climatici completi UNBOUNDED. Due stati esterni interrogabili in HistoryStore. T0-R-D chiuso, ASPECT ancora senza ratifica nuova, zero avanzamenti fisici.

[Chiusura](../docs/arcana/R6_CLIMATE_OCEAN_R21_CLOSURE_20261209.md) · [Receipt](../experiments/r6_t0_r21/receipt.json) · [Ripristino](../experiments/r6_t0_r21/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/6558e8cdf9ee7ef264b720b4d631487fe7ed2956/MANIFEST_RECEIPT.json)

---

# Stato corrente — R20 riconciliazione T0 e clima esterno — 2026-12-09

I sei fit R14 chiudono il bilancio T0 candidato. R13/R19 conserva FAIL. ExoPlaSim T21 completa il transiente esterno e HistoryStore rende interrogabili dodici mesi. NEMO1D resta in preflight XIOS2. G49 supera il postflight solo per la nuova correzione ibrida 496/1. ASPECT ha un coupon ABI compilato e linkato. T0-R-D è chiuso a 1/8 e BIOME4 storico a 0/12. Zero promozioni o avanzamenti fisici.

[Chiusura](../docs/arcana/R6_INITIAL_STATE_CLIMATE_R20_CLOSURE_20261209.md) · [Receipt](../experiments/r6_t0_r20/receipt.json) · [Ripristino](../experiments/r6_t0_r20/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/e9a0a0aad16e84f6f45d84525b53f5735dce7e4d/MANIFEST_RECEIPT.json)

---

# Stato corrente — R19 stato iniziale e provider scientifici — 2026-11-30

G49-E resta attivo nello scope certificato. Sei nuove configurazioni FGMRES passano e 496 celle/1 rank fallisce due soglie sui coefficienti. Il bilancio T0 dimostra un minimo isotopico superiore alla disponibilità globale di U e Th in tutti i sei dossier congelati. I candidati prioritari sono ExoPlaSim e NEMO Ocean. Beyer v3 passa su 12 mesi in una cella. Fastscapelib verifica un nuovo raffinamento manufactured con UNKNOWN conservato. CANON_R_G_SCOPE PASS, T0-R-D chiuso a 1/8 e WORLD_HISTORY a T0.

[Chiusura](../docs/arcana/R6_INITIAL_WORLD_R19_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r19/receipt.json) · [Ripristino](../experiments/r6_t0_r19/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/e94e99ff3b05424e0313b5e515b359d1e6395498/MANIFEST_RECEIPT.json)

---

# Stato corrente — R18 G49-E e checkpoint sperimentale — 2026-11-30

G49-E è attivo tramite binding eseguibile nello scope R14/R16 ratificato. S5 conserva FAIL a 10⁻¹⁰. FGMRES/BoomerAMG passa sul singolo sistema manufactured a 496 celle e 4 rank. SPD e scalabilità restano non qualificate. Il checkpoint del coupon Fastscapelib è recuperabile e riproducibile, con piano a fattore 2 che produce solo geometria. BIOME4 è ricostruito su FAIR dal sorgente fissato e resta a 0/12. CANON_R_G_SCOPE PASS, T0-R-D chiuso a 1/8 e WORLD_HISTORY a T0.

[Chiusura](../docs/arcana/R6_G49_E_CHECKPOINT_R18_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r18/receipt.json) · [Ripristino](../experiments/r6_t0_r18/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/65974e098ad72787f3da9cc0a44998d1dfc990c1/MANIFEST_RECEIPT.json)

---

# Stato corrente — Ratifica G49-E dopo R17 — 2026-11-30

L'autore ratifica esplicitamente G49-E per l'equivalenza numerica del solver associato, esclusivamente nello scope manufactured certificato R16: mesh 62/496, rank 1/2/4/8, quadrature 16/20/24 e soglie congelate R14. Decisione attiva a livello di autorità autoriale; il binding eseguibile deve verificare proposta, certificato, manifest e scope prima dell'ammissione. Il verdetto archiviato R16 PASS_EVIDENCE_ONLY e l'inattività storica R17 sono preservati. S5 conserva FAIL storico e soglia 1e-10. Nessuna estensione automatica a nuove mesh, operatori o stati fisici.

[Receipt della ratifica](../experiments/r6_t0_r17/g49_e_author_ratification.json).

Per R18: verificare il binding della ratifica; qualificare BoomerAMG mediante garanzia SPD dell'azione completa oppure valutare un contratto Krylov separato per backend non SPD; non avviare MINRES senza preflight. Riutilizzare strumenti esistenti, evitare ripetizioni. Recuperare autorità climatiche/pedologiche e checkpoint, risolvere input oceanici e comparatori termodinamici soltanto con evidenze compatibili. G49-E non qualifica scalabilità, ASPECT nativo, restart o ammissione fisica. CANON_R_G_SCOPE PASS, T0-R-D chiuso a 1/8, BIOME4 produzione chiusa e WORLD_HISTORY invariata a T0. Tutte le ratifiche e i verdict storici restano validi.

---

# Stato corrente — R17 integrazione multidominio dei provider — 2026-11-30

R17 e il ripristino Git LFS sono verificati. BoomerAMG passa la sonda campionaria a sei modi, con qualificazione SPD e solve MINRES ancora aperti. G49-E resta inattivo e S5 conserva FAIL. Il core R6 verifica identità e parent dei provider, esegue P7C a 120 ka e routing D12 Fastscapelib e dimostra query multidominio su archivio sperimentale. Mancano checkpoint per il raffinamento, provider termico oceanico, input BIOME4 e join esatto Song. CANON_R_G_SCOPE PASS, T0-R-D chiuso a 1/8 e WORLD_HISTORY a T0.

[Chiusura](../docs/arcana/R6_MULTIDOMAIN_PROVIDER_INTEGRATION_R17_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r17/receipt.json) · [Ripristino](../experiments/r6_t0_r17/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/3c4d74743cedb9762b5dac3b4d001b83e5407553/MANIFEST_RECEIPT.json)

---

# Stato corrente — R16 integrazione provider e chiusura scientifica — 2026-11-30

R16 e il ripristino Git LFS sono verificati. G49-E passa il certificato numerico su due mesh e otto configurazioni MPI per review autoriale. S5 conserva FAIL a 10⁻¹⁰. Il coarse MUMPS di GAMG conserva FAIL con residuo 5,9331×10⁻⁶ a 650 iterazioni. SOURCE, GSW e gFlex pubblicano evidenza sperimentale interrogabile. Sei dossier oceanici candidati chiudono con inventari congelati e temperatura manufactured. Il comparatore idrato e il Gibbs comune del nucleo restano aperti. CANON_R_G_SCOPE PASS, T0-R-D chiuso a 1/8 e WORLD_HISTORY a T0.

[Chiusura](../docs/arcana/R6_PROVIDER_INTEGRATION_R16_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r16/receipt.json) · [Ripristino](../experiments/r6_t0_r16/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/d5d274c3a9728f7d7178cf168d705ffa12982756/MANIFEST_RECEIPT.json)

---

# Stato corrente — R15 orchestrator-first — 2026-11-30

R15 riusa l’adapter geologico SOURCE nella slice passata da scambio R14, ProviderRegistry, DomainStateEnvelope e provenienza a HistoryStore sperimentale. Tre celle interrogabili, una UNKNOWN. GSW 3.6.23 passa la verifica TEOS-10 su coupon statico. Le masse superano il confronto uniforme di 0,89–4,97% a volume fisso.

G49-E completa quadratura indipendente e postflight di 62 e 496 celle a 1/2/4/8 rank. S5 rimane FAIL sulla mesh grande. La variante GAMG a tre modi supera le sonde e fallisce il residuo a 650 iterazioni. Il gate alternativo è inattivo. T0-R-D resta 1/8 con preflight chiuso e CANON_R_G_SCOPE PASS.

[Chiusura](../docs/arcana/R6_ORCHESTRATOR_FIRST_R15_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r15/receipt.json) · [Ripristino](../experiments/r6_t0_r15/RESTORE.md) · [Matrice](../docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/cb9859a01d41766f1dd23a5382115c7c60bbcc3b/MANIFEST_RECEIPT.json)

---

# Stato corrente — Orchestrator-first e proposta R15 — 2026-11-30

L'autore ribadisce che ARCANA è principalmente orchestratore di tool scientifici: riuso di autorità e specialisti validati, adapter e minimo completamento delle lacune, secondo SCIENTIFIC_ENGINE_SUITABILITY_GATE.md già attivo. La risposta affermativa è interpretata come accordo allo sviluppo/qualificazione di G49-E, non alla sua attivazione. S5 FAIL storico, gate alternativo inattivo, ASPECT e restart chiusi.

R15 proposto: riconciliare provider/adapter effettivi, collegare i 13 contratti R14 al core R6, qualificare una slice statica/manufactured end-to-end, valutare solver e provider termodinamici esistenti prima di nuovo codice scientifico, completare replica G49-E e coarse space entro budget. CANON_R_G_SCOPE PASS, T0-R-D 1/8 e preflight chiuso, nessuna nuova ammissione fisica o avanzamento WORLD_HISTORY.

[Decisione e handoff R15](../docs/arcana/R6_ORCHESTRATOR_FIRST_AUTHOR_REAFFIRMATION_R15_HANDOFF_20261130.md)

---

# Stato corrente — chiusura P1-R14, G49-R7, P2-R5 e P3-R4 — 2026-11-30

Le sei suddivisioni elementali-isotopiche dirette a T0 passano come candidati. L'inversione di stock successivi e gli stock dei figli restano aperti. G49 GAMG supera le sonde grazie ai bound per livello, ma MINRES raggiunge il limite di 650 iterazioni con residuo 5,753×10⁻⁶. Il criterio S5 e la proposta inattiva sono conservati. Il modello HWR2 non chiude l'accumulo per strato al nodo 38687. Il nodo 41955 mantiene il bilancio PRE. Tredici contratti WorldSim sono verificati su fixture. CANON_R_G_SCOPE PASS, preflight T0-R-D, ASPECT nativo e restart chiusi. Zero avanzamento fisico.

[Chiusura](../docs/arcana/R6_T0_P1R14_G49R7_CLOSURE_20261130.md) · [Receipt](../experiments/r6_t0_r14/receipt.json) · [Ripristino](../experiments/r6_t0_r14/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/9c2619809da8cf8dd10c2378bde32deeb31ee5a1/MANIFEST_RECEIPT.json)

---

# Stato corrente — chiusura P1-R13, P2, P3 e G49-R6 — 2026-11-30

Ripresa dal WIP `691d8ac6`. I 30 confronti SLB2011 qualificano il congelamento locale sul modello ridotto. Il controllo radiogenico trova incompatibilità fra U/Th a T0 e stock elementali congelati in 6/6 candidati. Le due colonne PRE confermano il profilo statico. Il nodo 41955 chiude il bilancio con storage PRE dichiarato. Il nodo 38687 richiede storage senza tasso PRE qualificato. HistoryStore ripristina 41 chunk e due payload byte per byte.

G49 Exact, Pressure e Rational passano il postflight meccanico e falliscono la soglia storica S5. Il limite spettrale sottostimato dello smoother fine è responsabile dell'azione GAMG negativa. Il contratto numerico alternativo è inattivo. CANON_R_G_SCOPE resta PASS. Preflight, ASPECT nativo e restart chiusi. Zero evoluzione fisica.

[Chiusura](../docs/arcana/R6_T0_P1R13_G49R6_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r13/receipt.json) · [Ripristino](../experiments/r6_t0_r13/RESTORE.md) · [Matrice WorldSim](../experiments/r6_t0_r13/WORLDSIM_DEPENDENCIES.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/cda326361faab8a5dbb7e6f528ff8bb2ea368958/MANIFEST_RECEIPT.json)

---

# Stato corrente — P1-R12, CANON_R_G_SCOPE, T0-R-D e G49-R5 — 2026-11-29

CANON_R_G_SCOPE passa con raggio 6371000 m, gravità newtoniana 9,82 m/s², massa totale derivata 5,9720161608×10²⁴ kg e rotazione separata. È l'unico requisito scientifico completamente chiuso.

P1-R12 ottiene sei allocazioni condizionali Earth-like con nucleo 31,72–32,10%, senza usare il limite idrico R8. Carica molare TEOS verificata, stato delle riserve ignoto, ripristino esatto del dossier. SLB2011 ridotto passa i controlli locali. L'EOS comune del nucleo e il raccordo idrato multicomponente restano aperti.

G49 completa gli otto solve root-free. Bilanci meccanici passati. L'alta accuratezza separa l'errore storico S5 di 4,39×10⁻¹² dallo scarto fra operatori di 1,218×10⁻¹⁰. Il precondizionatore di traccia naturale funziona offline e GAMG distribuito resta negativo. Restano chiusi ASPECT, restart e preflight planetario.

[Handoff](../docs/arcana/R6_T0_P1R12_G49R5_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r12/receipt.json) · [Certificato](../experiments/r6_t0_r12/certificate_CANON_R_G_SCOPE.json) · [Ripristino](../experiments/r6_t0_r12/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/52eb8503bd98382067eb68f36fbe2fbb807c61bd/MANIFEST_RECEIPT.json)

---

# Stato corrente — Ratifica gravitazionale e inizializzazione Earth-like — 2026-11-29

L'autore seleziona A: riferimento radiale sferico newtoniano R=6371000 m, g=9.82 m/s², massa derivata gR²/G, rotazione separata. CANON_R_G_SCOPE: scelta autoriale acquisita, attestazione scientifica da completare; non dichiarare PASS senza verifica. ARCANA parte da condizioni simili alla Terra (quasi twin planet già differenziato), con geografia originale e storia indipendente generata da WorldSim, non una ricostruzione della storia terrestre. P1-B, P2, P3, A_FULL_MANTLE_ADAPTIVE e ratifica originale T0-R-D invariati. Nessun valore addizionale o stato fisico ammesso.

R12 proposto: ensemble Earth-like correlato con prior scientifici e vincoli geografici R11, qualificazione degli input fisici, attestazione CANON_R_G_SCOPE, confronto ad alta accuratezza S5/G49, solve distribuito end-to-end e precondizionamento. Tutti i verdict storici, maschere, canon, SOURCE, G15-R, runtime storico e D024/D025 preservati. Preflight T0-R-D chiuso, nessuna autorizzazione nuova all'esecuzione per effetto di questa registrazione. WORLD_HISTORY immutata.

[Receipt autoriale e handoff R12](../docs/arcana/R6_T0_NEWTONIAN_EARTH_LIKE_AUTHOR_SELECTION_20261129.md)

---

Chiusura storica R11 (la ratifica pendente riportata sotto è antecedente alla decisione sopra):

# Stato corrente — P1-R11, T0-R-D e G49-R4 — 2026-11-29

R11 trova 96/96 witness LP con precoce vincolo geografico, riserve positive e masse crostali oceaniche e continentali separate. A quota zero resta incompatibile il prior idrico R8. Gli otto prerequisiti restano registrati individualmente. La convenzione gravitazionale attende la sola ratifica specifica. Fasi e Gibbs comuni, condizioni planetarie e riserva materiale restano aperti.

G49 riproduce direttamente matrici, RHS e vincoli S5 entro gli scarti di precisione riportati. A 8 rank l'assembly associato dal carrier distribuito coincide bit per bit col riferimento R10 senza bootstrap. Sul sistema grande la soluzione trasformata resta fuori soglia S5. Sul sistema piccolo passano i controlli SPD/MINRES. Nessun restart o solve ASPECT.

ATI fornisce un nuovo dato sorgente liquido Fe–Ni, senza gli endpoint solidi comuni. Il dossier e le maschere PRE/D12 sono ripristinati da HistoryStore. Zero integrazioni planetarie o avanzamenti WORLD_HISTORY.

[Handoff](../docs/arcana/R6_T0_P1R11_G49R4_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r11/receipt.json) · [Ripristino](../experiments/r6_t0_r11/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/d20640039ef0389467538d608f05f27de254d571/MANIFEST_RECEIPT.json)

---

# Stato corrente — P1-R10, T0-R-D e G49-R3 — 2026-11-29

Wei figura 1A misura una differenza fra metodi, S1 contiene un controllo distinto e S2 bcc fallisce il confronto coi marker della figura 2A. Restano aperti Gibbs comune e copertura di nucleo e mantello.

G49-R3 assembla matrice e RHS bit per bit a 1/2/4/8 rank. La metrica originale S5 resta fallita fra 1,18 e 1,23×10⁻¹⁰. La variante a blocchi SPD offline fallisce MINRES sul residuo vero. Restano aperti bootstrap topologico distribuito, precondizionatore completo, restart e ASPECT.

Il dossier statico unifica quattro scenari, chiude il bilancio con Ar riservato, separa figli radiogenici e calore, e ripristina HistoryStore esattamente. Tutti i quattro scenari falliscono i minimi di massa di crosta e oceano. Preflight T0-R-D chiuso. Zero esecuzioni planetarie e avanzamenti WORLD_HISTORY.

[Handoff](../docs/arcana/R6_T0_P1R10_G49R3_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r10/receipt.json) · [Ripristino](../experiments/r6_t0_r10/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/ea891641ff3b27f41328c23d83c8ee58d7b185e9/MANIFEST_RECEIPT.json)

---

# Stato corrente — P1-R9, T0-R-D e G49-R2 — 2026-11-29

La diagnosi a 496 celle separa gli effetti del solver da quelli dell’assembly. Sulla stessa matrice e sullo stesso RHS, UMFPACK e MUMPS differiscono di 5,53×10⁻¹² nei coefficienti. La perturbazione del RHS domina la risposta fra assembly seriale e MPI. La soglia storica 10⁻¹⁰ resta fallita a 2/4/8 rank. Cholesky passa per il modello Schur ridotto e le firme dei master distribuiti coincidono a 1/2/4/8 rank nel prototipo. Precondizionatore completo, integrazione ASPECT e restart restano aperti.

Confermati autorità SOURCE/PRE/G43, 16 alternative a speciazione parziale da otto witness R8 e massa di crosta sul solo supporto PRE. Il runner a masse imposte passa tre sfere stratificate comprimibili con contatti termici e interfacce a raggio libero. Il candidato di trasporto di tracce ripristina byte per byte stock, autorità e dossier. Restano due prerequisiti T0-R-D bloccati e sei parziali. Nessuna integrazione radiale planetaria, solve fisico, assegnazione canonica o avanzamento WORLD_HISTORY.

[Handoff](../docs/arcana/R6_T0_P1R9_G49R2_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r9/receipt.json) · [Ripristino](../experiments/r6_t0_r9/RESTORE.md) · [Manifest GitHub](https://github.com/siegmound/ARCANA_WORLD/blob/e6445ca9ab1df5d805018b77e2fa976f2c4ec4b5/MANIFEST_RECEIPT.json)

---

# Stato corrente — P1-R8, T0-R-D e G49 — 2026-11-29

P1-R8 costruisce un inventario indipendente da 78 elementi. Otto scenari normalizzati su dieci passano i vincoli lineari su cinque serbatoi, con ossigeno della fonte fisso e chiusura Fe sperimentale. I 54 fallimenti R7 sono preservati. Le lacune P–T–X, la mancata compatibilità termodinamica della lega calda e l'autorità sulle condizioni di interfaccia mantengono chiuso il preflight planetario. Ratifica T0-R-D esistente conservata. Lo shooting passa le sfere analitiche, con controlli EOS e postflight di stock.

G49 ricostruisce topologia deal.II, vincoli, traccia, gauge e sistema a un rank senza leggere la numerazione S5. Passa a 62 e 496 celle. MPI PETSc/MUMPS passa a 62 celle su 2/4/8 rank. I tre casi da 496 celle falliscono la parità di velocità. I bilanci meccanici passano e il tentativo di correzione residua conserva il fallimento. Il solver associato resta esterno ad ASPECT. Bootstrap metadati rank 0, precondizionatore scalabile e restart restano aperti.

P2 verifica oggettività e dissipazione a invarianti tridimensionali. P3 conserva in HistoryStore gli stock e il dossier del candidato locale a geometria prescritta. Nessuna integrazione fisica planetaria, assegnazione canonica, M01, spin-up, solve fisico globale, traiettoria regionale o avanzamento WORLD_HISTORY. Canon, SOURCE, runtime storico, G15-R e D024/D025 preservati.

[Handoff](../docs/arcana/R6_T0_P1R8_RADIAL_G49_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r8/receipt.json) · [Ripristino](../experiments/r6_t0_r8/RESTORE.md)

---

# Stato corrente — ratifica T0-R-D e campagna P1-R7/P2-R2/G49/P3-R2 — 2026-11-29

T0-R-D ratificato sui byte della proposta originale, SHA256 `f45f0a86803c9b15cb1ebfd2867af7794979f9add57988c2ffd3cdde42d88657`. Il preflight scientifico resta chiuso. K14 passa i controlli differenziali e fallisce i cinque confronti di forza motrice Fe hcp con Zhai. RTpress passa l'identità locale nei record validi e ha lacune di copertura. I candidati d'inventario conservano gli elementi tracciati e hanno deficit di ossigeno nello schema ferrico provato.

P2-R2 introduce leggi candidate olivina e intervalli radiogenici di confronto. G49 supera i confronti del kernel C++ a un rank su 62/496 celle. Il solve in ASPECT, la topologia nativa e l'eventuale estensione 2/4/8 rank restano aperti. P3-R2 verifica identità, compatibilità e manifest dei certificati e ripristina esattamente il candidato locale di forsterite.

Zero integrazioni radiali, solve ASPECT, stati fisici ammessi, M01, spin-up, assegnazioni canoniche, solve fisici globali, nuove traiettorie regionali e avanzamenti WORLD_HISTORY. Canon v0.3.73, SOURCE, G15-R e D024/D025 preservati.

[Handoff](../docs/arcana/R6_T0_P1R7_P2R2_G49_P3R2_CLOSURE_20261129.md) · [Ratifica](../experiments/r6_t0_r7/author_ratification.json) · [Receipt](../experiments/r6_t0_r7/receipt.json) · [Ripristino](../experiments/r6_t0_r7/RESTORE.md)

---

# Stato corrente — T0 differenziato, P1-R6, P2-R1, G48-S5 e P3-R1 — 2026-11-29

Selezioni autoriali confermate a livello di famiglia: A_FULL_MANTLE_ADAPTIVE, P1-B SOURCE_CALIBRATED_ORIGINAL_ARCANA, inizializzazione B differenziata a 210 Ma, P2 SOURCE_CALIBRATED_THERMOCHEMICAL e P3 MINIMUM_CLOSED_SUBSYSTEM_CAUSAL_STORE. T0-R, T0-M e T0-C restano in attesa delle rispettive autorità.

P1-R6 fornisce inventari candidati conservativi, controlli Fe/Fe–FeO Komabayashi e campioni di fusione pMELTS a bassa pressione. P2-R1 verifica fixture termiche/reologiche e raccordo G43 conservativo. G48-S5 supera assembly e solve MPI indipendenti su 62/496 celle a 1/2/4/8 rank. P3-R1 fornisce gate d’ammissione eseguibili e ripristina sei file di un checkpoint nativo G46, byte per byte.

Canon v0.3.73, SOURCE, G15-R e D024/D025 preservati. Integrazioni radiali, campagne native ASPECT, M01, spin-up, solve fisici globali, nuove traiettorie regionali e avanzamenti WORLD_HISTORY eseguiti: zero.

[Handoff](../docs/arcana/R6_T0_DIFFERENTIATED_P1R6_P2R1_G48S5_P3R1_CLOSURE_20261129.md) · [Gate proposto](../experiments/r6_t0_r6/t0_r_d_gate.json) · [Receipt](../experiments/r6_t0_r6/receipt.json) · [Ripristino](../experiments/r6_t0_r6/RESTORE.md)

---

# CURRENT — Authorial families confirmed — 2026-11-29

Author ratifies initialization B (already differentiated at 210 Ma, source-bound conservative inventories, explicit exchange laws), P2 SOURCE_CALIBRATED_THERMOCHEMICAL and P3 MINIMUM_CLOSED_SUBSYSTEM_CAUSAL_STORE. P1-B and A_FULL_MANTLE_ADAPTIVE unchanged. This is family-level authority only; no values or physical states admitted. Next: propose separate T0-R-D candidate gate for differentiated stocks; R4 radial gate remains in force for its original scope and no new radial runs until separate approval of the new gate. P1-R6 source/phase coverage, P2/P3 implementation contracts and G48-S5 distributed assembly proposed for separately authorized bounded campaign. G48-S4 finite AMR/MPI CSR PASS preserved; native ASPECT and distributed FE assembly not yet qualified. T0-R/M/C not admitted; all canonical/physical/history execution and promotion gates remain closed. Canon v0.3.73, SOURCE, G15-R, D024/D025 unchanged. No execution implied by this record.

[Author receipt and next campaign handoff](../docs/arcana/R6_T0_DIFFERENTIATED_P2_P3_AUTHOR_SELECTION_AND_HANDOFF_20261129.md)

---

Historical closure below describes the previous campaign; its null selections are not the current authorial state.

# Stato corrente — P1-R5, G48-S4 e prodotti T0 — 2026-11-29

P1-R5 preserva il fallimento Dorogokupets a 328,9 GPa e lo riproduce con un controllo indipendente in volume. Komabayashi–Fei fornisce proprietà P–V–T ad alta pressione, ma il Gibbs hcp resta bloccato sul ramo di riferimento a 1 bar oltre 2631,7 K. Li–Scandolo, Wu e PALEOS v1.2.1 mantengono qualificazioni separate. I 28 solve SLB2011 solidi al bordo convergono. Il confronto col solidus secco segnala quattro punti in possibile fusione. Lega, partizionamento e gate radiale restano aperti.

G48-S4 supera quadratura, conservazione, gauge e convergenza sulla famiglia AMR di 62/496 celle, con residuo DG in diminuzione. Il precedente verdetto negativo S3 è preservato. MPI sintetico reale a 1/2/4/8 rank supera residui e parità seriale. L'assembly MPI nativo per celle/facce e ASPECT restano da qualificare.

T0-R, T0-M e T0-C sono prodotti progettuali separati. P2 raccoglie termochimica, termica e reologia. P3 raccoglie accoppiamento e archivio causale. Entrambi restano in attesa di ratifica. SOURCE, G15-R, P1-B, canon v0.3.73, A_FULL_MANTLE_ADAPTIVE e D024/D025 sono preservati. Zero radiali, M01, spin-up, solve globali, ASPECT, nuove traiettorie regionali o avanzamento WORLD_HISTORY.

[Handoff](../docs/arcana/R6_T0_P1R5_G48S4_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r5/receipt.json) · [Ripristino](../experiments/r6_t0_r5/RESTORE.md)

---

# Stato corrente — P1-R4, G48-S3 e raccordo termico T0 — 2026-11-29

P1-R4 ha eseguito 192 stati condizionali. SLB2011 risolve punti e transizioni campionate lungo due profili e tre composizioni. Tre risposte reattive Cp/alpha/KT passano con dimezzamento e identità termodinamiche. SLB2024 resta distinto e si arresta sulla radice di volume ad alta pressione. Il ferro puro riproduce il minimo comune hcp/liquido a 125 GPa, 4032,653 K. A 328,9 GPa il Gibbs fcc nella ricostruzione è inferiore di 7,053 kJ/mol all'incrocio hcp/liquido. Riferimenti Fe–Ni, partizionamento e radiale restano aperti.

G48-S3 supera i controlli conservativi in nove operatori sparse. Sulla famiglia isotropa, fino a 384 celle, i tassi finali L2 sono 3,05 per velocità, 2,19 per pressione e 2,21 per reazione non nulla. Nelle prove AMR locali peggiorano pressione e reazione nonostante il calo del residuo DG. Gate MPI chiuso. HistoryStore ripristina esattamente le evidenze via lineage senza tempo canonico. Criteri e fixture per P2/P3 e raccordo G43 disponibili, con selezioni aperte.

Canon v0.3.73, P1-B, A_FULL_MANTLE_ADAPTIVE, SOURCE, G15-R e D024/D025 preservati. T0 completo non ammesso. Zero chiusure radiali, ASPECT, MPI, M01, solve fisici globali, spin-up, avanzamenti WORLD_HISTORY e nuove traiettorie regionali. Nessuna campagna attiva.

[Handoff](../docs/arcana/R6_T0_P1R4_G48S3_CLOSURE_20261129.md) · [Receipt](../experiments/r6_t0_r4/receipt.json) · [Ripristino](../experiments/r6_t0_r4/RESTORE.md)

---

# Stato corrente — runtime parallelo FAIR, P1, G48, HistoryStore e GPU — 2026-11-29

L'executor locale seriale/multiprocessing qualifica ordine, budget atomico, affinità sui core fisici, backpressure e supervisione. FAIR offre 64 core fisici e quattro NUMA. Sui 64 stati P1 misurati, 21,76× a 64 core con parità. Il batch P–T–X raggiunge 1,87× a otto core. Pseudocomposti e pricing passano in parità con R3. SLB2011 passa quattro punti P/T condizionali aggiuntivi. Una radice coesite SLB2024 è riprodotta diagnosticamente a 150 GPa, con l'albite ancora fuori dal dominio campionato. Gibbs caldo e partizionamento fisico restano aperti.

G48 sparse supera il confronto con l'oracle denso e i controlli conservativi fino a 192 celle. Assembly a 48 celle 11,93× a 32 core. Q1 continua resta candidata, con convergenza di reazione e stabilità uniforme sotto AMR aperte. HistoryStore ripristina i quattro checkpoint da entrambi i codec. SQLite supera scritture concorrenti e interruzione simulata. Le due RTX 5090 passano i prototipi FP64, con vantaggio sui batch EOS isolati rispetto a un core e rallentamento sulla quadratura end-to-end.

P1-B, A_FULL_MANTLE_ADAPTIVE, D024/D025 e canon v0.3.73 attivi. G15-R e SOURCE verificati. P2/P3 e T0 completo aperti. Zero M01, solve fisici globali, spin-up, avanzamenti WORLD_HISTORY, nuove traiettorie regionali ed espansioni native ASPECT. Nessuna campagna attiva.

[Handoff](../docs/arcana/R6_FAIR_PARALLEL_QUALIFICATION_20261129.md) · [Benchmark](../experiments/r6_parallel/benchmark_summary.csv) · [Receipt](../experiments/r6_parallel/receipt.json) · [Ripristino](../experiments/r6_parallel/RESTORE.md)

---

# Stato corrente — P1-R3, G48-S2, HistoryStore-R2 — 2026-11-29

P1-B confermato. Il metodo LP con pseudocomposti, pricing adattivo e KKT passa tre punti su quattro. SLB2024 a 125 GPa e 2000 K si arresta sulla radice volumetrica. Il nucleo caldo dispone di termini di miscelazione Fe-Ni e benchmark EOS liquidi, con riferimento Gibbs solido–liquido e partizionamento ancora aperti. Zero nuove chiusure radiali. P2/P3 aperti.

G48-S2 conserva L2 e norma duale spettrale. Le tre mesh AMR mostrano ancora caduta della costante. La traccia Q1 continua supera lo screen su un operatore, con residuo 0,01308 nello spazio dei momenti DG precedente. Stabilità uniforme e consistenza della reazione ancora da qualificare.

HistoryStore-R2 ripristina byte per byte i checkpoint G46 da due codec. Un restart ASPECT a un rank nel solo intervallo sintetico G46 riproduce campi e integrali esattamente. Tre checkpoint consecutivi G15-R ripristinati da ciascun codec, con 51 chunk unici su 81 e prova di recupero dopo interruzione. Nessun avanzamento regionale.

Canon v0.3.73 verificato, G15-R sigillato, A_FULL_MANTLE_ADAPTIVE e D024/D025 attivi. T0 completo ancora bloccato. Nessun M01, spin-up, solve fisico globale o avanzamento WORLD_HISTORY. Nessuna campagna attiva.

[Handoff](../docs/arcana/R6_P1R3_G48S2_HISTORYSTORE_R2_CLOSURE_20261129.md) · [Receipt e manifest](../experiments/r6_r3/receipt.json) · [Ripristino](../experiments/r6_r3/RESTORE.md)

---

# Stato corrente — P1-R2, G48-S0/S1, HistoryStore — 2026-11-29

P1-B confermato. P1-R2 ha 270/282 tabelle accettate ai punti di prova, 29 controlli differenziali locali e 32 inversioni volumetriche di lega. Equilibrio stabile, copertura delle transizioni e nucleo caldo non qualificati. Zero nuove chiusure radiali. P2/P3 aperti.

G48-S0/S1 PASS su sei operatori seriali, mesh da 6/13/20 celle. Inf-sup decrescente e stabilità uniforme aperta. Zero ASPECT e MPI. HistoryStore PASS sperimentale su sei layout e recupero esatto del checkpoint dell’adapter G15-R. Nessuna qualifica di restart ASPECT o archivio storico produttivo. 27 test verificati anche da nuovo download LFS.

Canon v0.3.73 verificato, G15-R 162 anni regionali sigillato, A_FULL_MANTLE_ADAPTIVE e D024/D025 attivi. Zero M01, spin-up, assegnazioni, solve fisici globali, nuove traiettorie e avanzamenti WORLD_HISTORY.

Nessuna campagna attiva.

[Handoff](../docs/arcana/R6_P1R2_G48_S0S1_HISTORYSTORE_CLOSURE_20261129.md) · [Receipt e manifest](../experiments/p1r2_g48_history_v1/fair_delivery_receipt.json)

---

## Registro storico

<!-- P1B_CURRENT_START -->
# CURRENT — P1-B / G48, 29 novembre 2026

P1-B SOURCE_CALIBRATED_ORIGINAL_ARCANA confermato dall’autore. Prototipo radiale statico implementato; **12 tentativi di chiusura R/g falliti** nelle famiglie ridotte, nessun interno completo ammesso. **18 test PASS**; controlli EOS indipendenti, conservazione e raffinamento nei domini dichiarati. V1 non qualificata per la radice1e-10; variante privata SLB precision v2 PASS nei punti verificati, senza promuovere i profili v1. Budget EOS4024/4096. Tre alternative composizionali e nove inventari elementali chiusi sono prior da valutare, non materiali assegnati.

G48: formulazione concreta con geometria sferica annidata, arricchimento rigido e moltiplicatore normale; confronto Nitsche/near-null e prerequisiti nel progetto. DESIGN_ONLY, zero ASPECT. G15-R162anni/198solve resta PASS e sigillato; parent integralmente riverificati. P2/P3 aperti; A_FULL_MANTLE_ADAPTIVE e D024/D025 invariati. Nessun M01, nuova traiettoria, solve fisico globale, materiale canonico o avanzamento WORLD_HISTORY. Nessun solve in corso; pubblicazione e verifica remota completate; receipt e manifest collegati sotto.

[Handoff completo](../docs/arcana/R6_P1B_RADIAL_REFERENCE_G48_CLOSURE_20261129.md) · [Codice/contratti](../experiments/p1b_radial_reference_v1/README.md) · [G48 formulazione](../experiments/g48_amr_formulation_v1/FORMULATION.md).

I risultati positivi qualificano solo gli ambiti numerici espliciti. La ricerca locale non dimostra inesistenza/unicità. Dati di lega, soluzione solida completa e copertura/calibrazione dei domini restano blocker del T0.

[Ricevuta finale](../experiments/p1b_radial_reference_v1/fair_delivery_receipt.json). Codice e archivio GitLFS pubblicati; nuovo clone/cache vuota e inventari estratti verificati.

<!-- P1B_CURRENT_END -->

## Registro storico — non stato corrente

# CURRENT ADDENDUM — 2026-11-29

P1 family selection: **SOURCE_CALIBRATED_ORIGINAL_ARCANA — CONFIRMED BY AUTHOR**. Earth benchmarks independent; all numerical parameters and materials remain unassigned. P2/P3 not selected. No new execution or promotion. [Selection and next campaign proposal](../docs/arcana/R6_P1B_AUTHOR_SELECTION_AND_T0_REFERENCE_HANDOFF_20261129.md). Historical closure below remains unchanged; its statement that all choices were null describes the sealed G47 campaign, not this subsequent author decision.

---

# CURRENT — 2026-11-29 — G47 BLOCKED / G15-R162yr PASS / T0 ready

Campagne scientifiche concluse e sigillate, nessun solve in corso. FAIR diretto; baseline20e8dd90, branch r6/g36r2-fair-repair-20261127, codice scientifico12827b21af294a5dd0891a4595da277a6f026a4c. Pubblicazione LFS completa e nuovo download remoto verificati integralmente; ricevuta finale g47_fair_receipt_v1.json.

- A G47: diagnosi nativa conclusa, AMR gap1.126876e-6 e misura orientata1.778628e-5>1e-10; candidato annidatoQ1 tangenza0.6976364 FAIL. Nessuna espansione rank dopo il prerequisito fallito. Seconda famiglia curva formulata soltanto a progetto, provider/stabilità nativi non qualificati. Gauge/datum/parità grezza G46 restano bloccati; restart del candidato non qualificato.
- B G15-R: G15_CORRECTED_REGIONAL_162YR_QUALIFICATION_PASS. T0 corretto nuovo,162anni regionali sperimentali,198solve nativi/288,8macro PASS senza backoff. Halving e risoluzione raddoppiata, band/CSR e conservazioni originali PASS;16confronti same-state riusano CSR con7input identici e confronto completo. Restart same-provider band/CSR: tutti i campi NPZ, diagnostici inclusi, e posizione esattamente coincidenti, soglia1e-12. Nuovo audit contenuti:98endpoint più2T0. Nessun vecchio stato evoluto ammesso.
- C T0:3pacchetti/7alternative,10decisioni con prodotti e gate, tutti i valori e scelte null. Schemi interfaccia/HistoryStore strutturali pronti; trasferimento fisico reale non qualificato. Fonti primarie e limiti espliciti, nessun database EOS/materiale importato.

26test mirati/regressioni PASS;6negativi geometrici,7negativi adapter iniziali più1negativo di contenuto effettivo respinti, scope distinti. Tutti i fallimenti conservati.14parent completi piùC10(121membri),15binding G15,58file protetti,92749metadata storici e8binari G45 invariati;808PID/starttime controllati, nessun osservato vivo residuo. Picco PSS supervisionato1.072363GiB; nessun benchmark G44 ripetuto o software reinstallato.

A_FULL_MANTLE_ADAPTIVE; D024/D025ACTIVE; physical_T1=null; scientific_promotion=physical_acceptance=mantle_initial_state_admitted=mantle_provider_qualified=global_solve_authorized=WORLD_HISTORY_PRODUCTION_AUTHORIZED=false; ARCANA_global_solves=WORLD_HISTORY_advance_years=M01_engine_executions=material_assignments=0.162anni e198solve sono regionali sperimentali, non WORLD_HISTORY.

[Handoff completo](../docs/arcana/R6_G47_GEOMETRY_G15R_T0_CLOSURE_20261128.md). [Pacchetti T0](../docs/arcana/R6_G47_T0_DECISION_PACKS_20261128.md). Manifest e consegna in EVIDENCE_INDEX.

Consegna finale: evidence commit `d87e06f041e47441779678bf668c9a87f82a01cd`, archivio SHA256`d91c40a3e982dd643a1dbd14a5d05bdb8ce75f60885db04a26848595e62c3bdb`,18checksum e275422membri estratti verificati da clone nuova/cache LFS vuota. [Ricevuta](../experiments/r6_thermo_provider_pilot_v1/g47_fair_receipt_v1.json). Nessun solve in corso.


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
