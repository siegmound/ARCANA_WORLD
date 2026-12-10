# ARCANA WorldSim R22 — ASPECT nativo e autorità iniziali

10 dicembre 2026, Europe/Rome. Baseline scientifica `597325cf63f9795e698766b1c3ec63b6872e541a`. Ratifiche legate al commit `47cf7d95e3b16c7c5ff497e2c6958a1720f85558`. R22 pubblica un'esecuzione ASPECT manufactured uniforme con diagnosi del gate fallito, una ricostruzione salina NEMO, la prima divergenza post-restart ExoPlaSim, due alternative T0 e un checkpoint di scambio manufactured.

## Autorità R14 e ASPECT

`bind.py` confronta il receipt con il blob del commit autoriale, verifica blob dei contratti e digests dei payload. Lega R14 diretto a `aadf3bb797d4ef9af72685f0bbbdcffd8fada4e737e6c68db11362c36bd3b8a8` e `isotope.json` a `5b5d3ad5b8c4d65debbcfde6eed2b0b68da6b4b86ad28d278e6273c3c3e02dd0`. La riconciliazione R20 ha SHA256 `e20fef0d1a1e3106492c6fc6465fbd4cdf0e26a8d0383e9bf863aef09a556cf8`. Sono vincolati anche il binario coupon ABI R20, il manifest e l'archivio R21.

R14 è ora il **riferimento candidato ratificato**. I sei dossier restano congelati e senza selezione. R13/R19 conserva il FAIL (+3,446102586% U, +1,045144649% Th). Le frazioni CIAAW sono prior Earth-like alla stessa epoca del candidato. Figli iniziali, disequilibrio, trasporto, ritenzione e speciazione restano UNKNOWN. Il ledger registra potenze per proprietario, circa 20,75 TW in totale, e una possibile sostituzione PRE da sottoporre a review. Le conversioni a produzione W/m³, flusso W/m² o accumulo J richiedono supporto, confini e bilancio indipendente. Il calore efficace U238 include già gli intermedi. Zero allocazioni o nuovi fit.

## Primo caso ASPECT nativo

Riusati ASPECT 3.2.0-pre `30eb77ee5da186137d436dbad35c6cb3cab64b69`, deal.II 9.6.0 e toolchain privata. Il sistema effettivo è Trilinos 13.2, block AMG e 32 bit per gli indici. Il coupon PETSc R20 vale per la sua ABI separata. Il nuovo plugin riceve `set_assemblers`, osserva l'ultimo contributo di volume e lascia intatto il sistema. Le facce mapped, i vincoli topologici H, la lift affine, le reazioni e l'aggiunto della traccia vengono dagli strumenti G45/G46 già qualificati per quel controllo.

Caso HollowSphere analitico prescritto, 96 celle uniformi, un rank, 89 DOF Stokes locali (81 Q2 + 8 Q1), due assemble/solve interni, tempo simulato zero. Gli shard nativi contengono CellId, indici locali e globali, matrici non condensate e RHS. I confronti usano gli strumenti G45/G46 e la ricostruzione indipendente SciPy; la convergenza di ordine rispetto a mesh più fini resta aperta.

| Controllo uniforme | Misura | Esito |
|---|---:|---|
| Parità operatori e RHS | 2,55×10⁻¹⁶ e 7,97×10⁻¹⁷ | PASS |
| Vincolo dopo lift affine | 0 | PASS |
| Aggiunto del lavoro virtuale | 1,60×10⁻¹⁷ | PASS |
| Bilancio forza e momento | 3,87×10⁻¹⁰ e 8,91×10⁻⁸ | PASS |
| Norma del flusso interno uniforme, Gauss7 | 3,11×10⁻¹⁵ | PASS nello scope |
| Residuo nativo nonlineare | 9,60×10⁻⁷ | PASS a 10⁻⁶ |
| Residuo originale ricostruito su stato archiviato, normalizzato al RHS volumetrico | 3,18×10⁻⁶ | FAIL |

Lo stop impedisce AMR, estensione MPI, ammissione di un nuovo gauge e nuova qualifica restart. Le rotazioni rigide sono incompatibili con i bordi omogenei della variante a velocità prescritta. Il FAIL G46, S5, il FAIL seriale R19 e i risultati G49 restano distinti. Restano conservati il primo avvio interrotto per ambiente loader e il secondo per la collocazione del parametro Stokes. La build dell'observer è riuscita una volta.

## NEMO e ExoPlaSim

NEMO conserva la fisica PAPA R21 e il suo FAIL di 1,428073×10⁻⁴ SP·m. La ricostruzione R22 usa flusso virtuale nativo, primo passo Euler, due livelli leapfrog e coefficiente Asselin 0,1. I residui sono **1,61869534×10⁻⁴ SP·m** sul livello precedente e **1,61869522×10⁻⁴ SP·m** sul livello corrente, oltre il limite 10⁻⁴. La differenza fra i due residui è circa 1,15×10⁻¹¹ SP·m. L'offset comune resta aperto. Nessun termine è stato stimato a partire dal residuo. Il risultato riguarda l'integrale del tracciante SP, con massa fisica di sale ancora da qualificare.

L'unico replay diagnostico aggiunge trend nativi globali. Il binario si interrompe con SIGSEGV nella catena `tra_atf_qco → stp_mlf → nemo_gcm`. Il launcher di quel tentativo aveva anche copiato il restart R21 con il glob degli input. L'uguaglianza del file nel tentativo fallito non prova identità di un restart generato. Lo script archiviato conserva il tentativo e il launcher corrente usa i quattro input nominati. Il budget di un replay resta consumato. I risultati GSW R21 e le precedenti conversioni sono riusati per riferimento. Nessuna rebuild, nessun GOTM o oceano fisico.

ExoPlaSim localizza la divergenza al **passo 23201**, il primo dopo il confine 23200 della segmentazione R21. Il seed coincide, mentre `sp` differisce di 1,734×10⁻², `sq` di 2,111×10⁻² e la temperatura dello slab di 2,351×10⁻⁶ in norma relativa. Il confronto isola 161 passi dal parent contro un solo passo dal checkpoint di split. L'anno R20 resta archiviato. Il wrapper supporta operativamente il file annuale, con clock assoluto e una reinizializzazione nativa che comprende contatori locali e routine di radiazione/flusso. Il probe non identifica la singola causa della differenza. Per l'orchestratore la parità arbitraria resta fallita a 10⁻¹⁰ e la piena parità annuale resta aperta. Inventario liquido oceanico globale e bilancio energetico atmosferico completo agli estremi restano UNBOUNDED. [API ExoPlaSim](https://exoplasim.readthedocs.io/en/latest/source/exoplasim.html)

## Dossier T0, scambio e P3

Due alternative correlate, senza selezione. Il caso solare analogo usa 1.336,44 W/m² a 1 AU con il rapporto di luminosità Gough. La sensibilità più calda usa 1.354,20 W/m² come scenario autoriale da verificare. CO₂ 280 e 1120 ppm sono valori proposta. Il dossier esplicita gli effetti fisici attesi, la necessità di scegliere lo spettro e la mappa dei gas, e propone il debito di carbonio del mantello in ciascuno dei sei dossier, con ossigeno sottratto a O₂. L'assegnazione operativa richiede ratifica dei trasferimenti. La partizione liquido/vapore/ghiaccio conserva acqua e soluti. Profili oceanici, q/RH atmosferica, albedo e ghiaccio hanno specifiche da sottoporre a verifiche di saturazione, TEOS-10 e conservazione energetica. I riferimenti di R, g, M, orbita e rotazione restano quelli R20. Gli errori costieri R21 sono riusati. [Feulner, 2012](https://doi.org/10.1029/2011RG000375) · [Manuale TEOS-10](https://www.teos-10.org/pubs/old_TEOS-10_manuals/TEOS-10_Manual_10th_May_2013.pdf)

La fixture di scambio usa una faccia bagnata di 25 m² per 60 s. Atmosfera e oceano registrano una sola volta, con segni opposti, 45.000 J, 0,3 kg d'acqua, 60 N·s di impulso est e −30 N·s di impulso nord lato oceano. Due stati hanno identità sperimentale, con checkpoint ed evento di invalidazione recuperati dal core R6. La fixture conserva sale UNKNOWN e i prodotti esterni reali nei loro supporti originali. Nessuna cadenza produttiva.

P3 distingue supporti con autorità propria per geometria, gravità esterna, proprietà termiche locali e scambio circoscritto. Densità, gravità interna, pressione assoluta, transizioni di fase, partizione, trasporto e reologia richiedono evidenza nei consumer che li usano. Il nucleo efficace resta inattivo. Nessuna nuova ricerca Song/Chen/Wei/K14-Zhai. Deep conserva autorità distinta. CANON_R_G_SCOPE PASS, T0-R-D chiuso a 1/8 e BIOME4 storico 0/12. Zero M01, integrazioni radiali, spin-up fisico, solve fisici globali, restart fisici, allocazioni, traiettorie regionali o avanzamenti WORLD_HISTORY.

[Receipt](../../experiments/r6_t0_r22/receipt.json) · [Ripristino](../../experiments/r6_t0_r22/RESTORE.md)
