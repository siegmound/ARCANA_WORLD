# ARCANA R30 — Clima temporale, geometria adattiva e consumer fisici

12 dicembre 2026

R30 riproduce il difetto del modo di pressione con la proiezione Q2 delle 180 sottofacce. ExoPlaSim annuale PASS_ANNUAL_TESTED_BOUNDARY, semestrale PASS_SEMIANNUAL_TESTED_BOUNDARIES. Coupon PASS. MOM6 e clima geografico restano ai gate.

- **Meccanica adattiva.** Il modo Q1 costante conserva partizione dell’unità e vincoli. L’azione destra e sinistra vale circa 2,40×10⁻⁵. L’incompatibilità del RHS compare con il lift di bordo, mentre l’assemblaggio di volume e il termine di sottofaccia concordano a circa 2×10⁻¹³ in norma assoluta. I normali e i punti quadratura fisici delle due mappe non coincidono. La trazione e il lavoro storici restano FAIL. L’intervento resta al gate perché manca un candidato di mapping curvo conforme sul target originario.
- **Trasferimento.** Il coupon separato passa a 10⁻¹² con errori nodali e difetto di gauge nulli. Il lancio fallito di R29 è conservato. Il coupon misura due polinomi sul cubo unitario.
- **Clima esterno.** Il controllo annuale e il confronto con quattro segmenti di 5.760 passi sono verificati sullo stesso parent. Il bilancio di cinque giorni osserva le fasi native con un controllo equivalente e mostra la lacuna della massa liquida nel modello slab. I bilanci fisici globali di massa ed energia restano aperti.
- **MOM6.** Il preflight vincola i segni opposti dell’ingresso di sale FMS e NUOPC, la contabilizzazione non Boussinesq e la legge delle facce chiuse. La geometria minima e il canale applicato simultaneamente sui due componenti restano da qualificare insieme.
- **SOURCE e T0.** 128880 triangoli e 2048 celle Gaussiane sono mappati con errore relativo massimo sull’area 3.44e-07. Entrambe le famiglie climatiche e tutte le riserve restano rappresentate. Mancano forzanti radiative datate, supporto verticale iniziale e persistenza criosferica.
- **Proprietà.** Il limite del carico della calotta atmosferica si applica al supporto idrostatico condizionale. Il modello hcp della lega corrispondente a 60 GPa e 1.500 K fornisce un confronto locale. Il join di coesistenza caldo a 150 GPa e i join di mantello restano incompleti.

T0-R-D registra 1 PASS, 5 PARTIAL e 2 BLOCKED negli otto requisiti originali. CANON_R_G_SCOPE PASS. Zero T0 canonico, M01, ammissioni fisiche P3, anchor storici o avanzamenti di WORLD_HISTORY.

Custodia FAIR con 797 file e archivio GitHub con 20 file revisionati. Le query coprono 26 rami ereditati e 12 nuovi rami. I 156 test passano prima e dopo il ripristino FAIR. [Receipt](../../experiments/r6_t0_r30/receipt.json) · [Ripristino](../../experiments/r6_t0_r30/RESTORE.md) [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/edb69c100a8b1556832b264c037f78b350b6edd0) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/e00568e94581f2c13caa19df58d611c3b9e1c35a)
