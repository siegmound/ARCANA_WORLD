# ARCANA R36 — Qualifica costitutiva nonlineare regionale

Baseline R35 locale `27c8727fe1b8c0018f376cd24778c79323c59a24`, 207 file FAIR verificati con manifest, archivio e rapporti individuali. L'autore ratifica padre 4×4 della placca 5, patch materiale centrale, ramo isostatico con mantello fermo nel frame SOURCE, cinematica Euler al bordo, GPE unico e costruzione fisica condizionata alla compatibilità materiale. Nessuna nuova indagine geometrica globale o replica dei provider indipendenti.

**Esito:** `BLOCKED_PHYSICAL_SOURCE_DOMAIN_AFTER_NONLINEAR_QUALIFICATION`. Sei soluzioni nonlineari diagnostiche convergenti, gate meccanico e bilanci indipendenti PASS. R35 limitata: gate costitutivo FAIL. Legge alternativa senza clipping superiore: gate matematico del 5% PASS sulle tensioni effettive, ammissione materiale fisica FAIL. Nessun T0 fisico materializzato, Δt fisico null, T1 e T2 assenti.

## Attribuzione R35

Ricostruzione esatta del sistema lineare R35 al forcing congelato, errore relativo di velocità inferiore a 10⁻¹². Il tensore incomprimibile planare ha Ezz=−(Exx+Eyy), shear ingegneristica γ=2Exy. Tasso equivalente `sqrt(2 E:E/3)` e tensione equivalente `sqrt(3 s:s/2)` danno σ=3ηε̇. La conversione è verificata con ricostruzione tensoriale indipendente. Il modello membrana non impone un esponente comune SHELLS, usa rami quarzo a n=3,5/2 e olivina n=3,5.

Nel patch centrale R35 4.800 campioni tenso-viscosi a tasso positivo superano tutti il 5% di errore. La tensione da secante a 10⁻¹⁵ s⁻¹ divisa per la tensione nonlineare al tasso locale vale 0,01309–0,59433, mentre senza clipping della secante di riferimento vale 0,01309–0,15516. I 309 campioni nel ramo fragile e 312 campioni regolarizzati sono conservati. Dunque la causa è la secante fissata lontano dal tasso effettivo, insieme al clipping. Pressione e temperatura determinano i parametri locali. Il sistema R35 era lineare e già convergente; nessuna iterazione nonlineare era stata eseguita.

## Operatore e campagne

Riutilizzate geometria P1, massa per nodo, colonne PRE, GPE e drag R35. A campione di profondità l'inversa della legge creep restituisce σ(`rate,P,T`), limitata dalla resistenza Coulomb già dichiarata. Integrazione della tensione risultante con pesi di profondità e media sui tre nodi. Newton con tangente consistente e line search sul residuo. Un controllo scalare monotono, uno manufactured nodale con soluzione nota e un confronto indipendente della tangente a differenza finita sono tutti PASS. Contratto congelato prima dei run, massimo 120 iterazioni per caso, 6 casi reali diagnostici, 600 s totali e 16 GiB memoria virtuale per processo, CPU 24. Non misurato un picco PSS.

| Legge | Inizio | Iterazioni Newton | Residuo meccanico finale |
|---|---|---:|---:|
| R35 con limiti 10¹⁹–10²⁵ Pa s | debole | 23 | 2,90×10⁻¹⁶ |
| R35 con limiti | secante R35 | 14 | 4,38×10⁻¹³ |
| R35 con limiti | forte | 4 | 1,05×10⁻¹² |
| Creep senza clipping superiore | debole | 25 | 1,12×10⁻¹¹ |
| Creep senza clipping superiore | secante R35 | 20 | 1,16×10⁻¹⁵ |
| Creep senza clipping superiore | forte | 12 | 5,01×10⁻¹⁴ |

Massimo scarto relativo fra stime iniziali 1,50×10⁻¹². Errore tangente manufactured 9,47×10⁻¹⁰ e soluzione nodale 5,86×10⁻¹⁶. I report contengono l'intera storia iterativa, residuali, passi accettati, tassi, viscosità e tensioni per triangolo e profondità. La stima debole/forte usa i limiti R35 come inizializzazione anche nel ramo alternativo.

Un replay numerico indipendente, con un budget congelato distinto di sei casi e un manufactured, ha riprodotto esattamente tutti i risultati e le storie di convergenza. L'osservatore tensoriale registra per ogni iterazione il residuo meccanico, il numero di campioni a tasso positivo o nullo e l'errore raw sui campioni positivi in iteration_independent.json. Le esecuzioni complessive sono sei soluzioni di qualifica e sei di replay, ciascun gruppo con un manufactured.

La verifica per passo originale includeva il valore raw valutato alla soglia numerica di tasso 10⁻³⁰ s⁻¹ anche per tasso esattamente nullo. Questa metrica, conservata, dava 100% in entrambe le rappresentazioni. L'adjudication indipendente finale confronta la legge continua al tasso effettivo: a tasso nullo tensione esattamente nulla (1.200 campioni); a tasso positivo formula indipendente e confronto tensoriale. Nessun caso positivo è sotto la soglia numerica.

| Misura finale (avvio secante R35) | Limiti R35 | Legge raw |
|---|---:|---:|
| Campioni positivi | 18.000 | 18.000 |
| Campioni oltre 5% | 3.288 | 0 |
| Errore costitutivo massimo positivo | 0,9918183 | 3,72×10⁻¹⁵ |
| Tasso positivo (s⁻¹) | 2,15×10⁻²⁰ – 1,43×10⁻¹⁹ | 3,97×10⁻²⁵ – 1,59×10⁻²³ |
| Tensione equivalente (Pa) | 36,3 – 4,30×10⁶ | 0,156 – 3,67×10⁷ |
| Viscosità efficace (Pa s), incluso pavimento numerico a zero | 2,18×10²⁰ – 10²⁵ | 2,07×10²² – 6,21×10³⁵ |
| Dissipazione interna (W) | 709,23 | 0,07290 |

Il ramo raw è una rappresentazione alternativa esplicita, senza incremento artificiale della forza, senza limiti di viscosità R35 alle velocità positive, con pavimento dichiarato solo per la valutazione a tasso quasi nullo. Esso soddisfa il gate matematico invariato ma non il dominio fisico. Risultanti, momenti, lavoro e dissipazione ricostruiti indipendentemente da tensori 3D e output di soluzione: tutti i sei casi entro 10⁻¹⁰, dissipazione positiva.

## Ammissione materiale

Le nuove condizioni meccaniche sono proprio la ragione per cui non si può usare come autorità fisica un unico power law. Il ramo raw raggiunge tassi di 8–10 ordini inferiori al limite inferiore 10⁻¹⁵ s⁻¹ dell'esempio geologico discusso per quarzo ad alta pressione. Lo stesso studio rileva già errori fino a tre ordini sui tassi previsti a 10⁻¹⁵–10⁻¹¹ s⁻¹. La campionatura PRE presenta 5,04 km nel vuoto di calibrazione fra 560 e 700 MPa, 2,52 km nel gruppo di alta pressione e 20,44 km nel gruppo di bassa pressione, che comprende anche crosta più fredda delle osservazioni naturali. L'interpolazione logaritmica R35 nel vuoto è riprodotta solo a scopo diagnostico. La fugacità proxy e la composizione quarzo-portante richiedono un dominio termochimico verificato. [Calibrazione quarzo umido](https://doi.org/10.1029/2020JB021302).

Mantello PRE 0,778–2,447 GPa e 1055,71–1669,72 K. Il test indipendente del volume di attivazione dell'olivina è a 1373 K e circa 1,8–8,8 GPa, tasso 10⁻⁵ s⁻¹; la colonna è a circa 1,502 GPa quando T=1373 K. La viscosità raw estrema rende rilevante un meccanismo a basso stress, ad esempio creep diffusivo, che richiede granulometria e microstruttura. La sensibilità sperimentale circa d⁻³ implica un fattore 1000 per una decade di granulometria a stato e stress fissati. La PRE non determina tale parametro. Il C06 ha zero assegnazioni fisiche e M04 è una libreria di stati esatti senza interpolazione autorizzata. [Olivina secca](https://doi.org/10.1029/2018JB015853) · [Creep diffusivo olivina](https://doi.org/10.1029/2006JB004586) · [Sensibilità alla granulometria](https://doi.org/10.1029/2017JB014847).

La più piccola risoluzione necessaria è un inviluppo efficace freddo e di transizione con P–T–stress–tasso e fugacità/attività acqua coerenti, più un meccanismo di aggregato olivina-portante calibrato nel regime a basso tasso, con fasi, granulometria e incertezze. La ratifica fisica del modello meccanico è acquisita. Un nuovo fit non può imporre la deformazione R35 né scegliere una granulometria allo scopo di ottenere T1.

## Trasferimento e tempo

Trasferimento centrale di entrambe le soluzioni convergenti verificato, con reazioni e incrementi tangenti ai nove nodi. Il massimo incremento co-rotante vale 1,532×10⁻¹⁴ m/s (limitata) e 1,398×10⁻¹⁸ m/s (raw). Il vettore materiale include il moto rigido Euler senza identificarlo come deformazione. L'operatore R33 legge lo stato numerico R35 immutato. La geometria isostatica dà pressione comune di compensazione, mentre la FEG numerica ha escursione 7,353 MPa. Sulle aree sferiche la massa colonnare di riferimento a −200 km differisce di 8,368×10⁻⁶ fra le geometrie; occorre dichiarare il riferimento di massa fisico dell'inizializzazione. FEG non era uno stato fisico preesistente dal quale rimappare massa.

Il limite geometrico diagnostico è circa 8,328×10¹⁰ s, con scadenza forcing proposta un anno e tetto storico dieci anni. Nessun valore Δt fisico è selezionato perché il gate materiale è FAIL. Il contratto dinamico non può congelare ancora condizioni costitutive, termiche, di contatto e troncamento applicabili. Zero invocazioni materiali T0→T1 e T1→T2.

## Custodia e riproducibilità

MOM6 Contract B PASS R34 3/3, ExoPlaSim manufactured R35 2/2 e attribuzione ASPECT FAIL R35 preservati, zero nuove invocazioni native di questi provider. 44 storie ereditate, CANON_R_G_SCOPE PASS, T0-R-D CLOSED_1_OF_8, WORLD_HISTORY e M01 zero.

Replay offline con l'ambiente arcana-r6-linux e PYTHONPATH delle campagne R36, R35, R34, R33, R31, r6_thermo_provider_pilot_v1, src e repository. `adjudicate.py <root-FAIR-R36> <nuovo-report>` e `transfer.py <root-FAIR-R36> <nuovo-report>` ricostruiscono le verifiche dalle osservazioni conservate e usano il parent R35 sigillato. Le 6 soluzioni numeriche sono state salvate e il codice eseguito è incluso nel bundle. `nonlinear.py freeze` e `nonlinear.py run` sono il percorso di un'eventuale nuova campagna autorizzata, con identità e budget da congelare. Il receipt contiene le verifiche dell'archivio e le regressioni.
