# ARCANA R35 — Inizializzazione fisica originale

Baseline verificata R34: scientifico 2d71de118fd4648feaf8afa5288a6acb42a0cc2a, evidenza c1a0192148298a5ba2bd7ad2cb86a311a8fcd9dd, chiusura 7b581402fcbf85330858295a644a4fa4a5e97303. Inventari R34 272 FAIR e 13 Git LFS verificati. L'autore ha ratificato fino a quattro soluzioni meccaniche diagnostiche e due prove native climatiche manufactured. R35 preserva SOURCE_CALIBRATED_ORIGINAL_ARCANA e P1-B.

## Risultato regionale

Quattro soluzioni meccaniche diagnostiche sono complete. Il padre autentico 4×4 della placca 5 ha 25 nodi e 32 triangoli. La formulazione usa incrementi co-rotanti P1 in piano tangente, con bordo esterno alla velocità Euler SOURCE e gradi interni liberi. Il GPE esterno è l'unico proprietario del termine. Il supporto normale idrostatico è calcolato a −200 km. Il ramo isostatico ricava una quota uniforme 920,024 m e pressione 6,373534285 GPa. I rami FEG, condizionali all'accettazione del significato fisico delle quote, richiedono una reazione normale variabile con escursione 7,353 MPa. La viscosità astenosferica proposta è 10¹⁹ Pa s su 70 km; confronto fra mantello solidale e fermo nel frame SOURCE. [Calibrazione di riferimento](https://doi.org/10.1029/2011GC003698).

| Caso | Tasso equivalente massimo centrale (s⁻¹) | Dissipazione interna (W) |
|---|---:|---:|
| Isostatico solidale | 1,76×10⁻²⁹ | 6,10×10⁻²⁰ |
| Isostatico fermo | 2,41×10⁻¹⁷ | 3,38×10⁵ |
| FEG solidale | 1,04×10⁻¹⁶ | 7,43×10⁶ |
| FEG fermo | 1,19×10⁻¹⁶ | 9,78×10⁶ |

Bilanci algebrici di lavoro entro 10⁻¹⁰, residuo libero massimo 3,81×10⁻¹⁶. Verifica indipendente delle risultanti e dei momenti in piano entro 10⁻¹⁶. I risultati contengono le velocità del ritaglio centrale e le forze nodali al taglio. Il caso solidale recupera il moto rigido entro il rumore numerico. L'approssimazione planare e la legge secante sono esplicite.

## Materiali e decisione

I riferimenti PRE restano 28 km di crosta, 52 km di mantello lit. e densità 2800/3300 kg/m³. La crosta è trattata condizionalmente come aggregato quarzo-portante umido, il mantello olivina-portante secco. Il contenuto mineralogico, le fasi e l'idratazione reale restano da ammettere. Il modello usa pressione interstiziale idrostatica nella crosta e una proxy di fugacità pari a metà della pressione dei pori, con minimo 1 MPa, un'assunzione da calibrare. La legge di scorrimento è una Coulomb ideale con attrito 0,6 e piani ottimali. Il benchmark olivina è il power law R34. Le viscosità secanti sono regolarizzate fra 10¹⁹ e 10²⁵ Pa s a tasso 10⁻¹⁵ s⁻¹. La diabase secca resta confronto indipendente, con finestra effettiva non qualificata.

La nuova valutazione del quarzo usa i parametri a bassa pressione (n=3,5) e ad alta pressione (n=2,0), con sensibilità delle incertezze marginali. Sul profilo centrale la suddivisione discretizzata è 20,44 km a bassa pressione, 5,04 km nell'intervallo 560–700 MPa e 2,52 km oltre 700 MPa. L'interpolazione logaritmica nella lacuna è un'ipotesi dichiarata, non ha una calibrazione indipendente. L'evidenza naturale a tassi lenti è più forte nel ramo a bassa pressione. [Quarzo umido](https://doi.org/10.1029/2020JB021302). L'esperimento olivina a 1373 K e 1,8–8,8 GPa non interseca il profilo nel punto a 1373 K. [Olivina secca](https://doi.org/10.1029/2018JB015853).

La verifica a posteriori della legge nonlineare trova scarti oltre 5% per tutti e quattro i rami. Nel caso isostatico fermo il rapporto fra stress secante e stress della legge candidata varia da 0,0241 a 0,5943. Non è stato prodotto un fit ammissibile mediante media degli esponenti.

Il pacchetto decisionale propone il ramo isostatico fermo, con stato radiale per otto triangoli, masse di riferimento 3,85616×10¹⁸ e 8,33443×10¹⁸ kg, velocità tangenti, profili, incertezze, condizioni di forza e identità del runtime. È direttamente leggibile dal codec PatchState R33. Il limite geometrico diagnostico è 8,341×10¹⁰ s, con tetto storico 10 anni e scadenza del forcing proposta 1 anno. Il limite fisico costitutivo, il contatto e la convergenza di passo restano aperti, quindi Δt fisico è null. Prima di una prova fisica occorre ratificare il modello verticale e il mantello fermo, calibrare fugacità, fasi e la transizione, e qualificare un operatore nonlineare con leggi indipendenti. Il pacchetto indica tolleranze proposte 5% costituzione, 10⁻⁶ geometria a dimezzamento, 10⁻¹² massa e 10⁻⁸ lavoro/energia. Il T1, il checkpoint fisico e la continuazione fisica restano assenti.

## Provider

- ASPECT: 180 subfacce scomposte dagli output R34. Forza relativa 6,55223×10⁻⁴, lavoro 3,01599×10⁻³, soglia 10⁻⁴ invariata. Il risultante viscoso ha componente z −1,8573 N, la pressione contribuisce circa 10⁻¹² N. Lavoro viscoso 17,1685 W, pressione circa 10⁻¹² W. I test su normali, quadratura e salto di traccia non spiegano il residuo integrato. Il weak residual Q5/Q7 circa 4,89×10⁻⁷ coesiste con salti della tensione discreta. Nessuna correzione equilibrata e nessun nuovo run ASPECT.
- MOM6: tre PASS R34 preservati, zero nuovi run. Il contratto P3 proposto conserva post estensivi separati di solvente e sale con proprietà, clock e resti di remap. La qualifica globale richiede condizioni ulteriori.
- ExoPlaSim: build isolato dal runtime R29 e due invocazioni di 1 e 2 step. Il nuovo hook nel vero surfstep usa stock manufactured indipendenti di acqua ed entalpia per due frazioni 0,25/0,75, limita i post agli stock disponibili e applica le tendenze a dqdt e dtdt atmosferici nativi. Errore massimo relativo di stock 5,56×10⁻¹⁷ e di tendenze 3,16×10⁻¹⁵. Checkpoint nativi conservati. Il test copre i post incrementali su una cella manufactured. La sostituzione completa della maschera binaria e dei serbatoi land/sea del provider, l'integrazione dei processi fisici superficiali e il restart degli stock frazionari rimangono da qualificare prima dell'import geografico.

44 storie ereditate verificate. 156 regressioni PASS. Zero T1, zero M01, zero WORLD_HISTORY. CANON_R_G_SCOPE PASS e T0-R-D CLOSED_1_OF_8. La consegna locale conserva le osservazioni e gli output negativi, senza promozione scientifica o canonica.

## Replay

Con l'ambiente arcana-r6-linux e PYTHONPATH comprendente experiments/r6_t0_r35, r6_t0_r34, r6_t0_r33, r6_t0_r31, r6_thermo_provider_pilot_v1, src e la radice repo, eseguire attribute.py, balance.py, constitutive_check.py, decision.py e climate_candidate.py audit sui rispettivi input locali ripristinati e destinazioni nuove. Il runner initialize.py usa prepare per congelare un contratto e solve per quattro casi distinti, da eseguire nuovamente solo sotto autorità applicabile. Le prove native originarie sono archiviate.
