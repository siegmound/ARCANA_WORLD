# ARCANA R33 — Primo avanzamento fisico regionale

18 dicembre 2026, Europe/Rome

**Primo T1 regionale al gate fisico G2–G3.** Il ritaglio interno alla placca 5 è il candidato con il percorso più corto. Il bordo C028/C029, sulle placche 11 e 5, aggiunge una legge di contatto, proprietà dei due lati e una condizione di trasferimento della trazione. Il moto Euler rigido della placca 5 ha strain simmetrico nullo. L'apertura cinematica istantanea di 0,11467 m/anno a C028/C029 non determina la larghezza di deformazione o la trazione.

## Quantità misurate e decisione fisica

Sui triangoli SOURCE e sulle colonne PRE effettive, il ritaglio della placca 5 ha quote numeriche da 853,22 a 967,62 m. La prova idrostatica con gravità R6 di 9,82 m/s² restituisce una variazione del carico normale di circa 3,707 MPa. Il momento di pressione varia di 7,291×10¹¹ J/m² con riferimento a −200 km. A −150 km la variazione scende a 5,437×10¹¹ J/m². Il confronto C028/C029 dà rispettivamente una variazione del carico di 3,223 MPa e un momento di 6,335×10¹¹ o 4,723×10¹¹ J/m². Sono quantità condizionali alla topografia numerica FEG e al riferimento di compensazione. Le trazioni laterali e la risposta della base non si ricavano dai loro soli gradienti. Il termine esterno non può essere sommato a un contributo equivalente di Fixed/Squeez.

Il PRE del ritaglio vincola crosta e mantello alle rispettive temperature e densità di riferimento, con pressioni litostatiche condizionali fino a 0,770 GPa al Moho e 2,455 GPa al LAB. La temperatura crostale massima, 1.051,56 K, è di circa 121,59 K inferiore al limite basso della calibrazione nominale della quarzite. L'olivina anidra è un comparatore, con pressione, intervallo termico, acqua e meccanismi da associare ai materiali del ritaglio. Il limite minimax di una legge con esponente comune cresce con la finestra di strain rate. Anche con intercette calibrate per strato, i due esponenti nominali danno fattori di errore minimo in sforzo pari a 1,042, 1,086 e 1,179 per finestre illustrative di due, quattro e otto decadi. Questi limiti considerano soltanto la pendenza della legge di creep. Pressione efficace, ramo fragile, resistenza massima, regime di acqua e incertezza restano da vincolare. [Quarzite](https://doi.org/10.1029/2018JB016226) · [Olivina](https://doi.org/10.1029/2018JB015853) · [Formulazione thin-shell](https://doi.org/10.1029/2007JB005460)

Il pacchetto minimo da approvare per il ritaglio della placca 5 è un unico modello accoppiato con i seguenti input.

1. Un inviluppo di resistenza locale crosta/mantello con identità dei materiali, intervalli P–T–sforzo–strain rate, parametri creep, acqua o condizioni secche, pressione efficace/Biot ove applicabile, limite fragile e incertezza. Il percorso ShellSet richiede un errore ammesso del fit a esponente comune misurato sull'intervallo effettivo. L'alternativa richiede un operatore a due leggi già qualificato sullo stesso problema.
2. Una forzante esterna con supporto, frame e scadenza, rappresentata da trazioni firmate sugli archi del circuito oppure da componenti di velocità differenziale lasciando gradi di libertà meccanici. La base richiede supporto normale e una legge tangenziale con stato di riferimento del mantello. Servono un solo proprietario GPE e bilanci indipendenti di forza, momento e lavoro.
3. Per la coppia 5:11 si aggiungono geometria di contatto, lati materiali, legge di accomodamento e pressione normale efficace. Il modello a guscio sottile e quello di contatto tra volumi solidi sono alternative con precondizioni diverse.

L'autorità su tali dati precede la ratifica di un contratto di lancio popolato. Nessuna delle alternative acquisisce validità fisica dal solo PASS di un test numerico.

## Aggiornamento conservativo e continuazione

G4 è implementato per un **ritaglio materiale mobile chiuso**. L'operatore avanza i nodi lungo la sfera di riferimento, mantiene orientazione e appartenenza degli elementi e ricostruisce le aree sferiche e i volumi esatti di due strati radiali. La massa per proprietario rimane costante. Densità e temperatura provengono da osservazioni o da un modello costitutivo ammesso. La variazione di spessore deriva da volume, densità e geometria, senza trasferire materia tra celle. Il bilancio verifica lavoro al bordo e di corpo, energia meccanica accumulata, dissipazione, calore e conversioni. Il parametro di passo è il minimo dei limiti applicabili di forzante, legge costitutiva, orientazione, stabilità, evento o contatto, convergenza al dimezzamento e autorizzazione. La finestra storica di dieci anni resta un tetto sperimentale.

I test manufactured verificano il bilancio termico, il rigetto di lavoro incompatibile e di un limite temporale mancante, e il replay da un checkpoint distinto dallo snapshot. L'errore di integrazione è verificato contro una traiettoria sferica analitica e si dimezza approssimativamente al dimezzamento del passo. Una seconda fixture usa i nove nodi e gli otto triangoli del ritaglio effettivo con velocità e variazione di densità dichiaratamente manufactured. Nessuna fixture alimenta WORLD_HISTORY.

G2/G3 non forniscono oggi velocità o inviluppi di validità fisica. Il passo regionale, il checkpoint T1 e l'esecuzione di continuazione fisica sono quindi ancora aperti. Il confronto restart equivalente è stato eseguito sul solo store FIXTURE_ONLY. Rimangono CANON_R_G_SCOPE=PASS, T0-R-D=CLOSED_1_OF_8 e zero avanzamenti WORLD_HISTORY o M01.

## Recupero dei provider

**ASPECT.** Sulla geometria Q4 R31, la traccia Q2 ai minimi quadrati di superficie soddisfa i vincoli hanging e il flusso normale nullo separatamente sulle due sfere. Il flusso netto indipendente Q5 è circa −9,9×10⁻¹⁵ m³/s. Lo scarto quadratico di superficie rispetto alla traccia analitica scende da 0,02196 a 0,01829 m/s. La verifica del solve nativo e l’eventuale MPI seguono il gate seriale originale.

**MOM6.** Il binario diagnostico riusa gli oggetti scientifici identici e si arresta dopo il writer nativo delle condizioni iniziali, prima del primo passo. Sono verificati HBBL, la modalità ALE non Boussinesq, il supporto 5×5 chiuso e i tre strati di 5,000110, 5,000000 e 4,999890 m. La massa iniziale di 385.071,995 kg e il sale di riferimento coincidono con il riepilogo nativo. Il primo tentativo R33 ha esposto l'attivazione predefinita del ramo bulk mixed layer. Il secondo esplicita ALE e disattiva il ramo bulk incompatibile con questa fixture. La sola osservazione a tempo zero non dimostra l'applicazione di apporti di massa positivi.

**Costa.** Il coupon conserva separatamente le aree land/ocean e i post di acqua e calore sulla griglia SOURCE 64×128. Respinge un flusso ignoto su supporto posseduto. La conversione binaria riassegna almeno l’1,09% della superficie planetaria. La risoluzione e la chiusura del coupon non qualificano l'importazione geografica nativa. Servono due stati di superficie, tendenze applicate e inventari confrontabili a supporto frazionario.

[Verifica e ripristino](../../experiments/r6_t0_r33/RESTORE.md)
