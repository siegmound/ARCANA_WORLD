# R15 — Integrazione orchestrator-first

R15 parte da `eb667c6211ce84ee0f15c0aa86038f459df7e29e` con baseline scientifica R14 `16440f1a`. Il percorso applica il gate di scelta già attivo. La slice riusa SOURCE e l'adapter geologico, G49 usa PETSc e l'atlante congelato, GSW introduce un provider isolato per una proprietà assente negli output statici. Il codice aggiuntivo lega contratti, identità, conversioni e verifiche. [Handoff autoriale](R6_ORCHESTRATOR_FIRST_AUTHOR_REAFFIRMATION_R15_HANDOFF_20261130.md) · [Matrice delle capacità aggiornata](../strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json)

## Slice verticale verificata

L'adapter geologico SOURCE esistente restituisce tre celle a T0, con identità di placca, spessori e densità nominali d'autorità. L'intersezione è il join esatto delle facce G43/R11 allo stesso genitore e proprietario. Su due celle supportate conserva 5,77244×10⁹ m² e 6,42835×10¹⁷ kg di massa crostale **di riferimento candidata**, verificata indipendentemente dallo spessore e dal volume sferico. La terza cella resta UNKNOWN sotto D12. La quota è intensiva, area e massa sono estensive. I volumi e le masse locali reali rimangono ignoti.

Il prodotto topografia è stato associato al ProviderRegistry R6, validato dal Packet R14 per il consumer idrologia, scritto con provenienza e maschere in DomainStateEnvelope e pubblicato atomicamente in un HistoryStore sperimentale. Query per epoca e cella, traversata di provenienza e riapertura danno gli stessi record. La chiave di cache include supporto, dati, adapter e contratto. Quattro controlli negativi rifiutano lookahead, supporto obsoleto, quote in km dove sono attesi m e provider assente. La catena produce un input documentato al consumer, con portata e stato idrologico fisico ignoti.

La matrice riconcilia le famiglie dei provider con i registri storici esistenti e il censimento FAIR. pyGPlates è presente nel runtime R6. Gli adapter Fastscapelib 0.3.0 e gFlex 1.3.0 hanno evidenza sperimentale reale nei rispettivi scope storici. Le librerie non sono state trovate nelle installazioni Python FAIR ispezionate. La geometria statica autorizzata è sufficiente alla slice. Routing, flussi e risposta flessurale richiedono condizioni operative distinte. I replay climatici e idrologici R5 e le fixture bootstrap R6 mantengono il loro ambito storico e di validazione.

## G49-E e solver native-first

| Mesh | Celle e facce per ordine | Scarto massimo 20→24 | Parità A/RHS della serie MPI | Postflight |
| --- | --- | ---: | --- | --- |
| 62 | 62 / 54 | 3,42×10⁻¹⁵ | 1/2/4/8 rank identici per SHA256 | 4/4 passano bilanci e storico |
| 496 | 496 / 216 | 1,26×10⁻¹⁴ | 1/2/4/8 rank identici per SHA256 | 4/4 passano bilanci, 4/4 falliscono lo storico |

La replica integra tutti i volumi e le facce agli ordini 16, 20 e 24, con nodi Gauss e Jacobiano analitico indipendenti e contrazioni BLAS. Usa il medesimo atlante e gli operatori di restrizione governati. Soglia congelata 10⁻¹² per il confronto 20→24. Per tutti gli otto stati MPI archiviati sono ricalcolati residuo, norme di campo, energia, Q2/rotazioni, pressione e reazione di traccia, gauge, forza, momento e lavoro. Il residuo massimo è circa 4,79×10⁻¹⁴. Il delta massimo sui coefficienti contro il riferimento raffinato sullo stesso operatore è circa 8,51×10⁻¹². La serie MPI è stata riletta dagli output sigillati R12. S5 originale e soglia storica 10⁻¹⁰ restano in vigore. La proposta G49-E resta inattiva, con review di attivazione separata.

PETSc GAMG è il backend effettivamente esercitato. La variante a blocchi vettoriali di tre componenti con sei modi nodali ha prodotto una diagonale non positiva intermedia durante la sonda. Con le sole tre traslazioni, Galerkin e trasferimenti verificati e smoother simmetrico a bound di riga, l'azione campionata passa. MINRES termina a 650 iterazioni con residuo 5,905×10⁻⁶. Si arresta la progressione verso pressione approssimata e traccia razionale. PSS aggregata 191018 KiB, setup 0,718 s, sonda più solve 3,032 s. Gli esiti R13 e R14 sono preservati. HYPRE 2.22.1/BoomerAMG, PETSc 3.15.5 con ML/MUMPS e Trilinos 13.2.0 sono presenti nel container. La presenza di un backend non qualifica la sua azione SPD o il suo coarse space sui vincoli G49. Nessun AMG custom.

L'alias del container è `arcana-aspect-v310`. Il binario sigillato `4068070e…` e il relativo CMake dichiarano rispettivamente l'identità storica e un build **3.2.0-pre**, con deal.II 9.6.0. Linkage e header confermano PETSc e Trilinos. L'audit ha letto i sorgenti installati. I plugin disponibili coprono geometria, prescrizione di velocità e trazione, visibilità dello stato e diagnostica. La normalizzazione di pressione e la rimozione di rotazione native sono riusabili come infrastruttura. Le condizioni tangenziali native vincolano la velocità; per un'equivalenza G49 servono il medesimo mapping e atlante, lo spazio arricchito con rotazioni e la reazione come moltiplicatore di traccia debole, gauge congiunti e audit discreti di conservazione. La semplice prescrizione di trazione non fornisce quella reazione. Il gap appartiene all'assemblaggio/adapter e alla verifica delle identità, con il solver associato già disponibile. [Documentazione sulle condizioni al contorno ASPECT](https://aspect-documentation.readthedocs.io/en/stable/user/methods/basic-equations/bc.html) · [Documentazione sulla pressione ASPECT](https://aspect-documentation.readthedocs.io/en/stable/user/methods/pressure-norm.html)

## Termodinamica, superficie e termica

BurnMan 2.1.0 e SLB2011 sono verificati sul sorgente locale. Si riusano i 30 punti ridotti R13 e i sei fit isotopici diretti R14. MAGEMin_C.jl 2.4.5 con MAGEMin_jll 2.1.0+0 e database `ig` è presente con progetto, manifest e libreria. Perple_X 7.3.3 ha eseguibile e dati BL691 `hp62ver.dat` e `solution_model.dat` identificati. I rispettivi risultati terrestri ufficiali provano l'interfaccia del solver in fixture P–T–X delimitate. Soluzioni, base di composizione, acqua/redox, entalpia, transizioni e riferimenti Gibbs non sono equivalenti. Proprietà differenziali e omissione chimica restano non qualificate per il bulk completo ARCANA. I due solver possono supportare confronti idrati mirati con database compatibile. Nessuno dei dataset affronta la lega calda del nucleo con tutte le specie e fasi sul riferimento Gibbs comune. Nessun benchmark riapre il nucleo o attiva M01. [Database MAGEMin](https://computationalthermodynamics.github.io/MAGEMin_C.jl/stable/database)

GSW 3.6.23 è stato acquisito tramite wheel isolata con SHA256 e ha superato i check pubblicati di densità ed entalpia. L'adapter usa salinità di composizione di riferimento in g/kg, temperatura in situ ITS-90 e pressione marina `(P_assoluta − 101325 Pa)/10000` in dbar. Il coupon isotermo manufactured a 280 K sulla geometria e sui sei inventari candidati R11/R13 restituisce masse comprimibili superiori di **0,89–4,97%** al confronto a densità uniforme, a volume e datum fissi. Il massimo nominale di pressione è circa 70,0 MPa. Densità, entalpia, correzione idrostatica e quadratura indipendente 32/64 sono pubblicate. La verifica riusa l'area bagnata e il volume R11, nessuna mappa terrestre di anomalie saline o secondo carico GDH1. Temperatura, salinità, livello del mare e redistribuzione fisici restano da qualificare. [Densità TEOS-10](https://www.teos-10.org/pubs/gsw/html/gsw_rho_t_exact.html) · [Entalpia TEOS-10](https://mail.teos-10.org/pubs/gsw/html/gsw_enthalpy_t_exact.html)

HWR2, già associato a PRE, chiude sul modello omogeneo ma fallisce l'accumulo stratificato al nodo 38687. La piastra omogenea e la curva GDH1 non forniscono l'energia indipendente di ogni strato PRE. Si conserva il verdetto R14 per strato e la qualificazione PRE del nodo 41955. La potenza isotopica resta separata da PRE. Gli stock iniziali dei figli non sono assegnati.

## Prerequisiti e limiti

| Prerequisito T0-R-D | Stato |
| --- | --- |
| CANON_R_G_SCOPE | PASS |
| CONSERVATIVE_COMPLETE_ELEMENT_ISOTOPE_VOLATILE_STOCK | PARTIAL |
| ALL_PATH_MANTLE_LOCAL_PHASE_AND_MELT | BLOCKED |
| ALL_PATH_HOT_CORE_COMPOSITION_EOS | BLOCKED |
| ABSOLUTE_PRESSURE_AND_CMB_GEOMETRY_AUTHORITY | PARTIAL |
| THERMAL_PROFILE_AND_BOUNDARY_SOURCE_AUTHORITY | PARTIAL |
| INTERFACE_LAWS_OR_JUSTIFIED_BOUNDED_CLOSURE | PARTIAL |
| PRE_D12_NO_DOUBLE_COUNT | PARTIAL |

I confini di specie e lineage ARCANA, la separazione Deep e i buchi specifici di acque dolci e marine sono nella matrice. Servono geometria/corpi idrici, connettività e portate per l'acqua dolce e batimetria, stratificazione e forcing vitali per il mare. I modelli terrestri di dispersione, genetica e coorti sono riusabili negli ambiti per cui hanno evidenza, con semantica distinta da abbondanza, occorrenza e autorità delle specie. Nessuna dipendenza runtime da R5.

Conservati A_FULL_MANTLE_ADAPTIVE, P1-B, B già differenziata, P2, P3, convenzione newtoniana, Earth-like Twin Planet, canon v0.3.73, SOURCE, G15-R, D024/D025, runtime e verdetti. Preflight T0-R-D, ASPECT nativo e restart chiusi. Zero M01, spin-up, solve fisici globali, scritture WORLD_HISTORY, assegnazioni canoniche, nuove traiettorie regionali e produzione BIOME4. [Ripristino e scope di replica](../../experiments/r6_t0_r15/RESTORE.md)
