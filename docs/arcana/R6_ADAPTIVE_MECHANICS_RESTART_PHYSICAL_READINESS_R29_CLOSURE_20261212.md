# ARCANA R29 — Meccanica adattiva, parità di restart e ammissione dei consumer

12 dicembre 2026

R29 verifica la baseline scientifica b4364e8a3dcd3c360014ba218ff90401cd8909a3 e l’evidenza R28 3f87a799f3390e36e0378b100ba6ebdc2a510367. La ratifica «Tutte e tre, entro i limiti e i gate R29» vincola le sole attività native WP1–WP3 previste dal contratto. Il [receipt sperimentale](../../experiments/r6_t0_r29/receipt.json) contiene le identità e gli SHA256 completi.

## Provider

- **ASPECT.** Sulla stessa topologia R28, 187 celle attive e 13 genitori raffinati, i 147 vincoli di pressione si ricostruiscono dalle righe native. L’operatore condensato coincide alla scala 5,86×10⁻¹⁶. I residui aggregati Q5 e Q7 sono 3,37816×10⁻⁷ e 3,37864×10⁻⁷ al gate 10⁻⁶. L’azione del modo di pressione costante (2,40×10⁻⁵), la compatibilità del RHS (6,68×10⁻⁶), la forza integrata (3,20×10⁻⁴) e il lavoro integrato (2,20×10⁻³) eccedono i rispettivi gate. Sono conservate le 180 coppie di sottofacce e le tre fasi di trasferimento. La copia del binario del coupon indipendente ha perso il bit di esecuzione. OpenMPI si è fermato prima dell’ingresso e il tentativo singolo è conservato. Il launcher è corretto per eventuali esecuzioni future ratificate. La matrice MPI AMR è bloccata dal FAIL seriale. Il PASS uniforme R28 e il FAIL storico della normalizzazione in superficie restano nel loro ambito.
- **ExoPlaSim.** Nel restart aquaplanet, la traccia equivalente al controllo osserva direttamente nelle 2.048 celle bagnate la transizione di drhs da 1 a 0 nella routine landini. La correzione sperimentale applica il solo aggiornamento di acqua nel suolo alle celle di terra e conserva la correzione spm. Le sei esecuzioni comparabili chiudono la finestra corta a 10⁻¹⁰ con checkpoint esatto. Le quattro esecuzioni addizionali confrontano cold start e endpoint del restart su 1.375 celle bagnate e 673 di terra. La scrittura interna è osservata direttamente nella finestra aquaplanet. Parità annuale e bilanci globali richiedono evidenza distinta.
- **Oceano.** Il preflight MOM6 trova uno schema non Boussinesq con massa di strato e diagnostica indipendente dei flussi. La sorgente salina imposta e osservabile e la geometria chiusa esatta restano da qualificare congiuntamente. Build, smoke e tre benchmark sono rimasti al gate. R27 NEMO Contract A e il ledger manufactured di R28 mantengono le rispettive qualificazioni.

## T0 e consumer

R29 aggiunge un diagnostico di energia residua secca a profilo fisso e un intervallo newtoniano per la componente gravitazionale della calotta atmosferica. Restano aperti energia interna della calotta, residuo umido accoppiato, condensato, ghiaccio e flussi di bordo. Il contratto geografico SOURCE è pronto per review. Mancano autorità stellare e supporto verticale datato, quindi aree e spessori del ghiaccio sono indeterminati. In Deep, il punto hcp Fe₀.₈Ni₀.₁Si₀.₁ a 300 K e 150 GPa fornisce una densità interpolata di 11.284 kg/m³ e una sensibilità marginale di 11.134–11.443 kg/m³. Il fit XRD caldo e i dati cold-EOS hanno autorità separate. Rimangono aperte le proprietà caloriche e di coesistenza calde, il match dry mantle e il join idrato KLB-1.

Gli otto requisiti R12 restano a **1 PASS, 5 PARTIAL e 2 BLOCKED**. Il test indipendente R22 riproduce sei rifiuti. La [matrice dei consumer](../../experiments/r6_t0_r29/consumer_readiness.json) conserva otto storie dei domini, comprese risorse e popolazioni umane come consumer indipendenti. Gli archivi verificano 17 rami ereditati e nove sperimentali nuovi per identità, lineage e risoluzione. P3 fisico, T0 canonico e core effettivo restano bloccati. Gli anchor storici ammessi, M01 e gli avanzamenti di WORLD_HISTORY sono zero.

## Custodia

L’archivio FAIR è ripristinato con 945 file verificati. L’estratto GitHub revisionato contiene 19 file. Il replay ASPECT dà un report identico e i test di regressione passano 156/156 sia prima sia dopo il ripristino locale. Gli SHA256 completi, lo stato della pubblicazione e le istruzioni sono nel [receipt](../../experiments/r6_t0_r29/receipt.json) e nel [ripristino](../../experiments/r6_t0_r29/RESTORE.md).
