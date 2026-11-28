# G47 — pacchetti decisionali T0

Provenienza: fonti primarie consultate e fonti ARCANA hash-bound. Nessun valore o materiale assegnato; nessuna esecuzione M01 o spin-up. Raccomandazione proposta all’autore, non scelta canonica.

## Raccomandazione coerente

P1 SOURCE_CALIBRATED_ORIGINAL_ARCANA + conditional P2 SOURCE_CALIBRATED_THERMOCHEMICAL + P3 MINIMUM_CLOSED_SUBSYSTEM_CAUSAL_STORE

Usare i profili sismologici terrestri come controlli indipendenti; costruire il candidato ARCANA con chiusura EOS/composizione/pressione/gravità ed entalpia approvata. Conserva originalità senza mascherare scelte autoriali come osservazioni. Il costo è una calibrazione più esplicita, compensata dalla tracciabilità dei bilanci e delle risorse.

## 1. Interno, composizione, EOS e pressione

| Alternativa | Validità e decisione | Costi e conseguenze |
|---|---|---|
| Profilo terrestre come benchmark separato | modello sismologico terrestre attuale; non determina T,X,H2O o EOS a210Ma ARCANA | basso come controllo; alto costo scientifico se usato come inizializzatore perché occorre giustificare evoluzione e composizione; nessuna abbondanza mineraria o energia Deep dedotta dalle sole velocità sismiche |
| Riferimento ARCANA originale con EOS calibrata da fonti | selezione di EOS/assemblaggi valida nel dominio P,T,X,H2O dichiarato; PREM solo confronto indipendente, non assegnazione | moderato-alto per autorità e validazione, poi migliore tracciabilità per dinamica e risorse; nessun motore eseguito ora; inventari di elementi/volatili e differenziazione richiedono bilanci; Deep richiede legge e sorgente energetica indipendenti |
| Interno autoriale con verifica fisica esplicita | solo dove una legge e EOS compatibili esistono; nessuna materia fittizia trattata automaticamente come terrestre | massima libertà narrativa, massimo costo di calibrazione/identificabilità e sensibilità; nuovi materiali o Deep cambiano leggi/inventari: richiedono distinta autorità, non conversione del lavoro viscoso per default |

PREM descrive proprietà radiali della Terra attuale da inversione sismologica e vincoli integrali; non è una EOS termochimica per ARCANA T0. [Dziewonski–Anderson1981](https://www.sciencedirect.com/science/article/pii/0031920181900467), [EarthScope](https://data.earthscope.org/app/products/portal/emc_model_viewer.html?id=EMC-PREM). REM1D offre un confronto terrestre distinto, da versionare separatamente: [gruppo Princeton](https://globalseismology.princeton.edu/resource-links/reference-earth-model).

Il riferimento termodinamico può collegare fasi/proprietà e P,T,composizione entro i domini e il parameter set scelti; non autorizza M01 o una miscela per default. [Stixrude–Lithgow-Bertelloni2011 e HeFESTo](https://sites.epss.ucla.edu/lithgow-bertelloni/hefesto/). Le librerie DM/CC locali sono endmember di riferimento, non un inventario volumetrico assegnato.

R=6371000m e g=9.82m/s² non fissano CMB o rho(r). Con gravità Newtoniana sferica, gR²/G vincola la massa totale sotto quelle ipotesi, ma non la distribuzione interna. La chiusura proposta integra dm/dr=4pi r²rho, dP/dr=−rho g e g=Gm/r² insieme a EOS, termica e fasi. P/T/X/H2O/redox costituiscono una dipendenza implicita, non un DAG fisico. Gli output con unità sono r[m],rho[kg/m³],P[Pa],T[K],M[kg],g[m/s²],entalpia[J/kg] e frazioni di fase. Tutti restano non assegnati.

## 2. Termica, reologia, sorgenti e inizializzazione

| Alternativa | Scelte condizionali | Costo |
|---|---|---|
| Termica e reologia source-bound condizionate a P1 | T/entalpia e fasi accoppiate alla EOS, dT/dr=-alpha*g*T/cp nelle sole regioni assunte adiabatiche; strati limite e flussi con chiusura esplicita | modello più controllabile ma richiede autorità per sorgenti e un budget di inizializzazione; nessuno spin-up eseguito |
| Scenari termici ARCANA originali verificabili | scenario di entalpia iniziale e flussi compatibile con P1; non inventare anomalie o una storia già memorizzata | maggiore libertà ma minore identificabilità; nessun calore gratuito attribuito a Deep |

Un flusso terrestre superficiale misurato non determina da solo il flusso CMB o il riscaldamento radiogenico. [Davies–Davies2010](https://se.copernicus.org/articles/1/5/2010/). Le leggi sperimentali della reologia superiore richiedono regime acqua/grana/stress e non si estendono automaticamente a tutte le fasi profonde. [Hirth–Kohlstedt2003](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/138GM06). Un campione idrato nella zona di transizione non assegna un contenuto d’acqua globale. [Pearson et al.2014](https://www.nature.com/articles/nature13080).

Temperature o flussi al bordo sono alternative da scegliere con bilancio; i rimanenti vengono diagnosticati. Il raccordo con G43 conserva il supporto condizionale sotto-LAB0–300km e le maschere PRE/D12, senza estrapolare radialmente o sovrascrivere il PRE. Perturbazioni: generazione/seed/spettro/covarianza e bilancio proposti prima dei run, nessuna anomalia inventata. Rilassamento numerico e clock storico sono separati. Acqua, redox e fasi propagano incertezze correlate a EOS, reologia e inventari: nessun singolo dry-olivine default, nessuna energia Deep desunta dalla dissipazione.

## 3. Interfaccia, partizioni e storia interrogabile

Proposti schemi eseguibili di trasferimento e query. Il gauge di common frame dell’accoppiamento è distinto da quello di un guscio libero. Ogni termine di lavoro/calore/stock ha owner e copertura, unità, supporto, frame, riferimento di pressione, legge e parent hash. Colonna OneBar irrisolta e mantello risolto hanno partizioni disgiunte; lavoro di interfaccia a segni opposti e un solo conteggio della dissipazione. Il validatore strutturale non è una qualifica del trasferimento fisico reale.

HistoryStore distingue stored_exact, derived_refinement e missing_resolution. La query non inventa una storia ad alta risoluzione assente: il raffinamento crea un ramo derivato con checkpoint padre, lineage, convergenza/incertezza e vincoli anchor.12anchor[200,125,120,20,15,14,13,12,11,10,5,0]ka,CHA-1 a66Ma,H0sigillato e500000000000byte provvisori preservati. Physical T1 è una tappa verso geologia, risorse marine/acquatiche e Deep, clima/acqua/suoli/biomi, flora/fauna e popolazioni/civiltà.

## Decisioni richieste all’autore dopo la consegna

- **P1**: Preferisci un ARCANA originale con EOS e composizioni calibrate da fonti, usando PREM/REM1D soltanto come controlli, oppure un’analogia terrestre più vincolante o un interno prima autoriale? Quali vincoli interni originali vuoi rendere obbligatori?
- **P2**: Condizionatamente al pacchetto interno scelto, preferisci una termica source-bound o un involucro di scenari termici autoriali? Il budget e la politica di rilassamento saranno presentati prima di qualsiasi run.
- **P3**: Qual è il primo fenomeno/sottosistema fisicamente chiuso da ammettere e quali scambi normali/energetici ha già una fonte approvata?

Le opzioni, i campi necessari, la validità e l’incertezza sono strutturati nel JSON. Non sono state chieste dieci stime numeriche scollegate; le tre scelte di famiglia determinano quali parametri e prove presentare successivamente.

# Dieci decisioni T0: prodotti e condizioni di ammissione

Proposta concreta, non scelta fisica. Le alternative e i costi sono nei tre pacchetti. Questa tabella lega ciascuna decisione a un prodotto rivedibile e a una verifica prima di qualsiasi inizializzazione. Tutte le scelte e i valori restano null.

| Decisione / pacchetto | Prodotto proposto | Unità/campi | Gate |
|---|---|---|---|
| T0-01 / P1 | Root/CMB/interface profile with coordinate convention, interval uncertainty, named core inventory | r_i[m], shell volume[m3], core mass[kg] | positive shell thickness; no unapproved Earth CMB; volume/mass/gravity jointly closed |
| T0-02 / P1 | Versioned EOS/assemblage evaluator contract and radial closure residual report | rho[kg/m3], M[kg], g[m/s2], P[Pa], EOS parameter set and validity envelope | coupled hydrostatic/EOS/enthalpy solve; positive compressibility where law requires; total surface g closure |
| T0-03 / P2 | Full-volume enthalpy/thermal-state family conditional on P1; shallow G43 join plan | T[K], h[J/kg], phase fractions, LAB support and matching conditions | continuous or source-bound discontinuous interfaces; enthalpy/flux closure; no extrapolation of conditional shallow G43 |
| T0-04 / P1 | Element, volatile and redox stock ledger with phase-domain source catalogue | X_i[kg/kg], H2O[kg/kg], redox convention, phase fractions[1] | sum/positivity and core-mantle elemental/volatile balance; source applicability in P,T,X; no global water inferred from one sample |
| T0-05 / P1 | Physical absolute pressure boundary and EOS pressure reference, separate from solver gauge | P_abs[Pa], reference potential/height/frame and boundary authority | hydrostatic/EOS coupling with T,X,rho; a relative traction datum never supplies absolute thermodynamic P |
| T0-06 / P2 | Rheology regime map conditional on admitted composition/phase and stress range | eta[Pa s], strain_rate[1/s], stress[Pa], power[W], grain/water regime | finite positive viscosity and nonnegative dissipation; domain checks; numerical cutoffs declared; no energy source created |
| T0-07 / P2 | Basal/internal/top heat-source ledger and boundary-choice proposal | flux[W/m2], volumetric heating[W/m3], nuclide inventory[kg], enthalpy change[J] | top loss=internal+basal minus enthalpy change in stated sign convention; choose independent thermal BC only; avoid source double count |
| T0-08 / P2 | Initial mechanical/thermal perturbation covariance and numerical relaxation protocol | velocity[m/s], anomaly[K or J/kg], seed, spectrum, numeric relaxation clock | model stationary only if explicitly selected; actual non-null/gauge-space operator checks; no pre-existing history fabricated by spin-up |
| T0-09 / P3 | Real SHELLS-ASPECT support/ownership and interface-work contract | traction[Pa], force[N], torque[N m], work[W], frame, pressure datum | adjoint/force/moment/work tests on real noncoincident meshes; normal physical reaction authority; resolved/OneBar ownership disjoint |
| T0-10 / P3 | Masked/event-aware native-state manifest and region/epoch/process query proposal | support/clock/events, hashes, engine ABI, bytes, uncertainty, convergence, anchor IDs | UNKNOWN never filled; D12 source masks preserved; immutable parent/anchor consistency; missing resolution returned explicitly; storage benchmark before long run |

P1 sceglie la famiglia interna; P2 ne dipende e rimane termochimicamente accoppiato; P3 può progredire come contratto, mentre i trasferimenti fisici restano non qualificati. Nessuna decisione viene risolta da una tolleranza numerica più permissiva.

Consultazione delle fonti: metadati/abstract primari e pagine degli autori, con alcuni endpoint full-text limitati e catalogo EarthScope interattivo. Non sono stati importati profili numerici, database EOS o calibrazioni reologiche profonde; prima di un inizializzatore occorrono versioni, dati, licenze e domini di validità esatti. I riferimenti sostengono le alternative, non una qualifica numerica già eseguita.
