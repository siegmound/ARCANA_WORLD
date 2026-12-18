# ARCANA R37 — Selezione di regime fisico e primo T2 regionale

18 dicembre 2026, Europe/Rome. Baseline R36 locale `36a034dad2738a6f33f6ea7b46c08d40a8d46012`, 23 file FAIR verificati. L'autore ratifica esplicitamente il nuovo modello viscoelastico regionale di breve durata, la grana 0,1–10 mm nella crosta e 1–10 mm nel mantello (nominale 1 mm), i moduli AK135 come analoghi, il prestress iniziale non nullo e l'assenza di film fluidi intergranulari continui. Autorizzata l'esecuzione condizionale fino a T2 e la pubblicazione scientifica. Preservati P1-B, il ramo isostatico R35, il bordo Euler SOURCE, il mantello fermo, il GPE unico e tutti i risultati R36.

**Esito:** `PASS_REGIONAL_AUTHORIAL_MODEL_T2`. Primo T0, T1 e T2 fisici **del modello regionale viscoelastico autorizzato**, con step di 6,66824868967026 s e T2 a 13,33649737934052 s da T0. Modello regionale a breve durata, con geometria ridotta P1 co-rotante ed elasticità plane-stress. Nessuna promozione del modello viscoso R36, dell'intero pianeta o di WORLD_HISTORY. CANON_R_G_SCOPE PASS, T0-R-D CLOSED_1_OF_8, M01 zero.

## Attribuzione dei tassi R36

Il readback indipendente recupera tutti i tensori, P, T, tassi, pressioni interstiziali, proprietà e meccanismi a profondità dei 32 triangoli del padre. Equilibrio raw R36 ricalcolato con residuo 1,27×10⁻¹⁵. L'errore nel sottrarre la velocità Euler alla velocità totale è circa 8,51×10⁻⁸ relativo al piccolo incremento. Il tasso massimo si riduce da 2,41×10⁻¹⁷ a 1,59×10⁻²³ s⁻¹ con la rimozione del clipping e il fit nonlineare. Non è cancellazione numerica dominante.

È stata identificata una differenza di convenzione: la legge dichiarata in R36 usa il prefattore ASPECT direttamente nello stress differenziale e tasso equivalente. L'adapter ASPECT utilizza i secondi invarianti, con τII=σeq/√3 e ε̇II=√3/2 ε̇eq. La conversione comporta un fattore 1,66231 sulla tensione inversa dry-olivine e un fattore 0,168852 sul tasso a stress fissato. Le soluzioni R36 rimangono valide per la legge internamente dichiarata e conservano i loro esiti. Il composito R37 usa la conversione corretta e include creep diffusivo. [Convenzioni ASPECT](https://aspect-documentation.readthedocs.io/en/v3.1.0/parameters/Material_20model.html).

A stress R36 il composito olivina con grana 1 mm prevede diffusione fino a 7,91×10⁻¹⁶ s⁻¹, mentre il ramo di dislocazione corretto arriva a 2,68×10⁻²⁴ s⁻¹. La grana 0,1–10 mm cambia il confronto di molti ordini di grandezza. Su quarzo a grana 1 mm, la mappa R36 classifica 6.501 campioni positivi dominati da dislocazione e 2.499 da diffusione di volume. La GBS è valutata come meccanismo competitore (influenza della pressione non calibrata nel lavoro citato), inclusa nel limite superiore ma non sommata al dislocation creep del ramo nominale. La dissoluzione-precipitazione richiederebbe film fluidi e cinetica della soluzione; l'autorità R37 seleziona pori isolati e assenza di film continui. [Olivina GBS](https://doi.org/10.1029/2011JB008220) · [Quarzo diffusione](https://research.manchester.ac.uk/en/publications/experimental-grain-size-sensitive-flow-of-hot-pressed-brazilian-q/) · [Dissoluzione del quarzo](https://doi.org/10.1029/2008jb005652).

## Prestress, scelta del regime e timestep

AK135 fornisce Vp/Vs analoghi e la PRE fornisce densità. Moduli risultanti G=33,52–41,50 GPa e K=49,50–62,96 GPa nella crosta, G=66,23–66,53 GPa e K=124,88–125,01 GPa nel mantello. [Modello AK135](https://rses.anu.edu.au/seismology/ak135/ak135t.html). La soluzione elastica sul padre dà prestress equivalente fino a 1,129 MPa, massimo 0,103676 della resistenza Coulomb R35. Residuo di equilibrio iniziale 5,43×10⁻¹⁶. Il prestress è memorizzato in T0 sul modello isostatico e non viene posto a zero.

Nel ramo raw R36 il tempo di rilassamento nominale η/G è molto lungo; i meccanismi alternativi modificano drasticamente la valutazione. Con grana mantle 0,1 mm il limite tangente diagnostico può scendere a 25,29 s, inferiore ai 181,65 s di attraversamento elastico. Questo ramo non è ammesso. Sul dominio ratificato, il limite effettivo inferiore del composito (estremi marginali A, Q, V, n, grana, fugacità e GBS) è 10.669,20 s, limite tangente conservativo 2.667,30 s. Rapporto quadratico crossing/relaxation 0,004638, inferiore al gate di errore quasi-statico 0,01. I limiti dei parametri sono un inviluppo modellistico, non un intervallo statistico con covarianze note.

Durata totale selezionata = 0,005 del tempo tangente minimo, riserva rispetto alla variazione dei coefficienti, divisa in due passi. Il sistema inizia in equilibrio, il forcing non subisce impulsi all'avvio; le variazioni di stress avvengono sul tempo di rilassamento, più lungo del tempo di attraversamento. Il limite breve è più restrittivo della scadenza forcing di un anno, del limite geometrico e del tetto storico. T0 usa la massa isostatica PRE come autorità modellistica; la differenza di massa colonnare rispetto alla FEG numerica di R36 (8,368×10⁻⁶ relativa) resta registrata. Non è stata selezionata come stato fisico preesistente una colonna FEG diversa.

## Evoluzione fisica regionale

Il nuovo operatore usa equilibrio quasi-statico e memoria elasticità plane-stress, deformazione inelastica deviatorica da diffusione/dislocazione a stress comune. Le tensioni, la deformazione di creep e l'energia elastica evolvono con midpoint implicito. Il test indipendente Maxwell lineare a esponenziale di matrice ha errore 1,76×10⁻⁸ e rapporto di dimezzamento 0,249997, con residuo energetico 1,04×10⁻¹⁴. La quantificazione della risposta fisica sulla durata breve confronta esplicitamente il nominale con l'inviluppo superiore. Nessun fit forza un tasso maggiore.

| Misura indipendente | T1 | T2 |
|---|---:|---:|
| Clock (s) | 6,66825 | 13,33650 |
| Errore locale creep | 6,46×10⁻¹¹ | 6,46×10⁻¹¹ |
| Errore incremento stress | 6,69×10⁻¹¹ | 6,70×10⁻¹¹ |
| Residuo meccanico | 3,96×10⁻¹⁵ | 1,50×10⁻¹⁵ |
| Residuo energia parent (relativo) | 0 | 0 |
| Dissipazione interna parent (J) | 7,95252×10⁹ | 7,95245×10⁹ |
| Variazione energia elastica parent (J) | −7,95252×10⁹ | −7,95245×10⁹ |
| Scarto stress nominale/inviluppo | 0,0005234 | 0,0010460 |

Il lavoro meccanico netto nel parent durante i due passi è 157,996 e 473,987 J: l'energia dissipata viene principalmente dal prestress. I bilanci del ritaglio centrale comprendono reazioni, GPE e drag, con errore relativo entro 1,1×10⁻¹⁶. Il drag esterno dissipa circa 2,785×10⁹ J per passo, registrato separatamente dal calore interno. La proiezione planare della velocità rigida genera una differenza di potenza di 2,7341×10⁻⁴ rispetto alla dissipazione basale; conservata come errore di rappresentazione del frame, distinto dal bilancio energetico co-rotante. Nessuna qualifica di bilanci globali 3D.

Massa esatta per proprietario tramite R33. Calore di creep e profilo PRE (conduzione e generazione radiogenica) nel registro estensivo associato a ciascuno strato. La temperatura fisica è rappresentata da baseline più anomalia, ΔT massimo 1,679×10⁻¹² K a T2. Pressione e temperatura cambiano troppo poco per superare la tolleranza precongelata sui coefficienti. Il massimo spostamento co-rotante parent è circa 1,25×10⁻¹⁴ m; la variazione relativa di area del patch arriva a 6,29×10⁻²⁰. La variazione di spessore massima è circa 1,44×10⁻⁸ m, per variazioni elastiche di volume e termiche. Conservati posizione co-rotante, rotazione Euler distinta, densità, temperatura, volume e spessore in formato decimale a 55 cifre, con geometria R33 binaria verificata rispetto alla rappresentazione ad alta precisione.

T1 verificato con due mezzi passi, T2 con quattro mezzi passi. Massimo errore di dimezzamento per gli spostamenti di T1 circa 7,90×10⁻⁷; per l'incremento stress T2 8,48×10⁻¹¹. La continuazione effettiva da T1, riaperto da HistoryStore, coincide esattamente con due passi continui. L'audit indipendente rilegge i tre checkpoint, ricostruisce creep, stress incrementale, bilanci, energia termica e geometria precisa. L'unico avvio fallito prima della creazione T0 è un errore Decimal 0**0, conservato con codice/log; corretta la valutazione del coseno a zero prima del lancio effettivo.

### Checkpoint

- T0 `r6checkpoint_12d0f58af54b6151f287a5d65bc0d59b71741df0196411d5874d304138406b90`
- T1 `r6checkpoint_16d766c470e2fbfe34abac4cdd783fbc286438a8242fa4427359a9096c5c6839`
- T2 `r6checkpoint_99d530077bb531e5c92e8988bd4e044d339dccbb9603ffd3356e422b102b468c`

44 storie ereditate preservate e nuova storia regionale isolata con tre checkpoint e query/lineage verificati. MOM6 R34 Contract B, ExoPlaSim R35 manufactured 2/2 e ASPECT FAIL R35/R36 preservati, zero nuovi run nativi. Nessuna ammissione canonica. Il dominio ammesso è il brevissimo intervallo dichiarato, con il modello efficace ratificato e l'incertezza del creep controllata. Nessuna validità estrapolata oltre T2.

## Riproducibilità

Il FAIR locale conserva modello, codice, contratti congelati, campi di meccanismo, prestress, osservazioni, checkpoint binari/logici e record termici. L'estratto pubblico contiene rapporti derivati e identità. Il verificatore indipendente `verify_physical.py <root-FAIR-R37> <output>`, con ambiente arcana-r6-linux e PYTHONPATH delle campagne R37–R33, R31, r6_thermo_provider_pilot_v1, src e repository, legge esclusivamente i checkpoint effettivi e riproduce i bilanci. Il runner fisico è stato eseguito sotto autorità esplicita, mantenendo i gate e il contratto congelato.
