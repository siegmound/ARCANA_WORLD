# ARCANA WorldSim — chiusura G47, G15-R e percorso decisionale T0

Campagna avviata il28novembre2026; consegna il29novembre2026, Europe/Rome. **FAIR_WORKTREE / FAIR_EXTERNAL_EVIDENCE**: letture, build e prove eseguiti direttamente su FAIR. Handoff originale letto integralmente e conservato nelle tre root. Baseline `20e8dd90af187c98847179274877f4a5902334e1`, branch `r6/g36r2-fair-repair-20261127`. Codice scientifico di chiusura `12827b21af294a5dd0891a4595da277a6f026a4c`; il commit finale della consegna si ricava dalla storia Git e dalla ricevuta pubblicata.

## Tre esiti indipendenti

| Percorso | Esito |
|---|---|
| A — G47 | `G47_GEOMETRY_DIAGNOSED_NESTED_CANDIDATE_BOUNDARY_BLOCKED`; diagnosi conclusa, nessun candidato ammesso |
| B — G15-R | `G15_CORRECTED_REGIONAL_162YR_QUALIFICATION_PASS`; 162.0 anni regionali sperimentali accettati, 198 solve nativi effettivi/riservati nel ledger, cap288 |
| C — T0 | `DECISION_PACKS_AND_SCHEMAS_READY_AUTHOR_SELECTION_OPEN`;3pacchetti,7alternative,10decisioni con prodotti/gate, tutte le scelte e i valori null |

Le tre campagne sono concluse secondo i rispettivi gate, anche quando il risultato scientifico è BLOCKED. Nessuna promozione fisica o canonica implicita. I precedenti G45/G46 mantengono i loro verdetti.

## A — incompatibilità geometrica verificata

Una compilazione isolata del plugin e un solo caso statico nativo L1+AMR1 a1rank, nessun tempo positivo e nessuna modifica alle equazioni. Si riusa il deployment G45 qualificato G44: ASPECT3.2.0-pre30eb77ee5da186137d436dbad35c6cb3cab64b69, deal.II9.6, Trilinos13.2, p4est2.2, GCC11.4, OpenMPI4.1.2; ob1,self,vader con single_copy_mechanism=none. Nessuna reinstallazione, rebuild SIMD/GPU o ripetizione dei benchmark G44.

Esportati CellId/facce/subfacce, incidenza e permutazioni tramite ID topologici,125punti del mapping Q4 per cella, quadrature accoppiate, x, normali/JxW e valori del campo nativo. Il primo checker ha applicato due volte una trasformazione di riferimento: i vertici usano ordinamento locale della cella, FEFaceValues la quadratura globale di faccia. Fallimento conservato. La rettifica usa soltanto l’unica uguaglianza UV nel pair topologico, mai distanze fisiche, forze o velocità per scegliere l’abbinamento. Le facce conformi sono il controllo positivo indipendente.

| Ordine diagnostico | Gap conforme max | Gap AMR max | Difetto relativo misura orientata AMR |
|---:|---:|---:|---:|
| 3 | 4.58597372e-16 | 7.85859072e-07 | 8.74738965e-06 |
| 5 | 6.82696892e-16 | 9.89972758e-07 | 1.37969233e-05 |
| 7 | 5.7219585e-16 | 1.12687607e-06 | 1.77862789e-05 |

La [seconda famiglia progettuale](https://github.com/siegmound/ARCANA_WORLD/blob/12827b21af294a5dd0891a4595da277a6f026a4c/experiments/r6_thermo_provider_pilot_v1/g47_geometry_g15r_t0_v1/CURVED_SPACE_DESIGN.md) specifica geometria razionale annidata, riproduzione delle coordinate e un possibile problema misto con reazione normale debole; il gauge della pressione sarebbe congiunto a quello della reazione. È condizionale: mappa concreta, coppia FE stabile, H/C/ghost e provider nativo non implementati né qualificati. Audit API30eb77ee conservato: interfaccia Mapping generica, factory curvo QCache4 e default FE_Q; il segnale FE da solo non implementa il metodo.

Scala geometrica del guscio sintetico normalizzato; soglie originali1e-10. Il salto del campo nativo in coordinate di riferimento resta al roundoff, ma su facce fisicamente disgiunte questo non prova la conformità dello spazio di traccia fisico. La sola quadratura non risolve il difetto. Ricostruzione indipendente dei292mapping Q4 dagli effettivi supporti nativi: determinante positivo ai punti volumetrici Gauss3/5/7, minimo0.001579989308. È un controllo campionato, non una certificazione intervallare su ogni punto della cella.

Candidato annidato: mappe figlie come restrizioni esatte del polinomio root Q1, coordinate e rotazioni in Q1⊂Q2. La deformazione rigida è riproducibile, ma le tre condizioni no-normal richiedono x×n=0. Sul bordo effettivo il massimo normalizzato è0.6976364168; errore di forma rispetto alle due sfere0.2381983189. Prerequisito meccanico FAIL: nessun solve del candidato e nessuna espansione rank. La famiglia con spazio curvo compatibile/bordo variazionale resta DESIGN_BLOCKED, perché manca una formulazione nativa completa e giustificata, non si può attribuire quella capacità al vecchio Q2. Questo controesempio non è un teorema contro ogni formulazione possibile.

Sei nuovi negativi su artefatti reali: permutazione errata, normale invertita, faccia mancante, faccia duplicata, geometria conforme modificata e mapping riflesso a determinante negativo. Respinti dai valutatori di produzione;5nel gate facce e1nel gate Jacobiano. I negativi G46 H/C/MPI sono conservati e riusati solo nel proprio scope, non come nuova qualifica delle ghost distribuite.

| Gate restante | Stato |
|---|---|
| Conformità geometria nativa AMR | FAIL rispetto1e-10 |
| Kernel rigido/gauge | BLOCKED; modi G46 positivi non riclassificati nulli |
| Datum della pressione | G46 FAIL0.0062731828>0.005 conservato; nessun nuovo datum ammesso |
| Parità grezza rank1/2/4/8 | Non recuperata; nessuna matrice estesa dopo il prerequisito fallito |
| Restart | G46 uniforme L2 bounded same/rank-change resta qualificato nel proprio scope; restart del nuovo candidato UNQUALIFIED |

## B — adapter e traiettoria regionale corretti

Seed: G4 INITIAL_CHECKPOINT a tempo0, soli array iniziali G5 colonne64 shape384×2×64. Nuova meccanica T0 completa band e CSR; velocità/divergenza legacy iniziali sostituite dai risultati corretti prima di qualsiasi incremento. Nessuno stato evoluto112/162anni riusato. FB2 slopey/sinA verificato nei sorgenti e binari G30/G31 copiati privatamente; sorgenti e ABI conservati. Band significa assembly a storage band seguito dal worker sparse SciPy già qualificato; CSR è assembly diretto CSR con lo stesso backend. Non si dichiara il vecchio LAPACK dgbsv.

T0: due nuovi solve nonlineari265iterazioni ciascuno e parità A,b<=1e-12/campi<=1e-10 PASS;7negativi di ammissione respinti prima di avanzare (seed contaminato, metrica errata, mismatch band/CSR, predictor conteggiato, mask persa, checkpoint incompleto, clock incoerente). Un ulteriore negativo sul contenuto reale ha un manifest G11 valido e dichiara T0 corretto, ma porta initial.json legacy: il gate di produzione lo respinge. Ogni ripresa lega initial, source, mask e controlli agli effettivi file T0 corretti; l’audit finale verifica anche gli stati già prodotti. Questo controllo aggiuntivo non viene retrodatato come parte dei7negativi iniziali. I primi fallimenti software restano: lettura errata dello schema manifest C10 (nessuna reale deriva dei byte), omissione checkpoint_fields nella costruzione del seed, regional.in mancante nei deck intermedi. Recuperate le due meccaniche T0 valide senza rifarle.

Metodo originale: midpoint predictor/corrector, full8CN contro due half4CN, poi ricalcolo indipendente full16 contro half8; macrointervalli1,1,10,25,25,25,25,50anni, un solo backoff comune per macro, budget288solve e limite162anni. Tolleranze originali: cella1e-5K, energia budget1e-11, incremento relativo0.01, geometria1e-4, incremento meccanico0.1, posizione1e-5m, spessore1e-10; soglie termiche e restart originali conservate. Nessun predictor entra nel ledger accettato.

Rettifica del checker checkpoint: la prima implementazione normalizzava con un floor unitario anche piccoli campi; corretta in vere norme relative. Inoltre il confronto indipendente band/CSR non deve imporre una percentuale relativa al residuo numerico quasi nullo: quel residuo resta conservato, con i suoi test originali di backward-error normalizzato alle forze; i campi fisici e le matrici restano soggetti alle loro soglie. Il restart dello stesso provider conserva il controllo1e-12 su tutti i campi numerici NPZ, incluso quel diagnostico. Il rigetto originario e la rettifica su dati effettivi sono separati. Il coordinatore NEW02 è stato fermato con pidfd prima di acceptance; i trial già avviati hanno terminato invariati. NEW03 riusa soltanto quei trial PASS con gli stessi pin. Il primo wrapper di ripresa Conda senza pidfd è conservato; recupero con controllo processi Python di sistema e calcolo Conda.

Efficienza: contratti supplementari congelati prima del nuovo scheduling. Rami coarse e catena sequenziale half su core52/53 band e54/55 CSR, coordinatori60/61, offline62; massimo4job nativi simultanei,8GiB/job e32GiB riservati aggregati. Stesso metodo, input e soglie. Confronti sullo stesso stato:16, di cui16riusano il CSR indipendente già eseguito con tutti7input identici per SHA e byte; confronto completo di tutte le iterazioni/finali e dei campi comunque eseguito. Per gli altri si esegue un nuovo CSR cold-start sul deck band. Nessun forcing, pressione o stato obsoleto riusato.

Risultato reale: **G15_CORRECTED_REGIONAL_162YR_QUALIFICATION_PASS**, anni accettati162.0, solve nativi198/288. Checkpoint regionali completi verificati:84. Stato completo nativo/termico, metadati source/ABI, mask/frame/pressione relativa, lineage e clock legati da manifest e companion hash. I file A,b e residui sono diagnostici conservati, non nuovi materiali. La pressione è la trazione normale integrata relativa del provider originale, non una EOS assoluta. Il lavoro di stress relativo è misurato ma non aggiunto gratuitamente alla sorgente termica.

I report conservano preflight CN, massa per layer, trasferimenti termici, chiusura energetica, profili e densità proiettati, variazione della velocità al midpoint, stress/potenza, bilanci deboli di forza/torque/lavoro, conservazione delle mask D12 e degli orizzonti evento. La conservazione del calore è quella dell’operatore originale ammesso, non una dichiarazione di chiusura termodinamica globale.

Restart regionale reale: PASS; nuovi processi ripartono dal checkpoint regionale evoluto e ricalcolano midpoint e meccanica, confronto completo <=1e-12, rami diagnostici fuori dal ledger accettato.

## C — decisioni T0 pronte alla scelta autoriale

[Pacchetti e tabella delle dieci decisioni](R6_G47_T0_DECISION_PACKS_20261128.md): P1interno/EOS/composizione/pressione; P2termica/reologia/sorgenti/perturbazioni condizionato aP1; P3interfaccia/partizione/HistoryStore. Tre famiglie interne, due termiche e due di perimetro/archivio; validità, incertezze, prodotti con unità, dipendenze e costi scientifici. Tutte10scelte e i valori assegnati restano null; M01 non eseguito.

Raccomandazione proposta: ARCANA originale con EOS e composizioni calibrate da fonti, PREM/REM1D come controlli terrestri indipendenti; termica/entalpia source-bound condizionata aP1; primo sottosistema fisicamente chiuso e archivio causale secondoD024. R e g superficiali non determinano CMB o profilo interno. P,T,X,fasi,rho e gravità richiedono chiusura implicita accoppiata, non una finta DAG. Nessun dry-olivine universale, acqua globale da singolo campione, calore Deep da dissipazione o flusso CMB dedotto dal solo flusso superficiale. Fonti primarie e limiti sono linkati nel documento e nel catalogo; library DM/CC ARCANA hash-bound.

Schemi eseguibili proposti: trasferimento con owner/copertura, supporto/frame/datum/legge/hash, partizione risolto/OneBar e lavoro di interfaccia senza doppio conteggio; query stored_exact/derived_refinement/missing_resolution, parent/convergenza/incertezza e anchor. Sono controlli strutturali, non qualifica di scambi fisici su mesh reali o di un HistoryStore produttivo.

## Integrità, contratti e consegna

Contratti principali congelati prima delle esecuzioni:
- `program_contract.json`: `2cafffa6b66a7f4228ea8cf69ed49c3d0fd97e8e621555124676f6513da86fb0`.
- `g47_geometry_contract.json`: `8a97043d13f9130cd9917dba0c4d5a37251a5b5de2390707880a01ae1fecd65b`.
- `g15r_realization_contract.json`: `b892962c1f342fb4053331db1c441563ce2066e75a2514b6c905bbc9fec68f0a`.
- `t0_decision_packs_contract.json`: `f1aa3bf8f58fa06817267075da8d94891bdea00a35313cd3f501ec5119a5fae7`.

Supplementi G15: dettagli temporali, classificazione checkpoint, scheduling indipendente e riuso esatto; supplemento G47 Jacobiani offline. Copie ed hash nei bundle e revisioni Git conservate.26test mirati/regressioni PASS,6negativi geometrici e7negativi adapter iniziali più1negativo di contenuto reale; negativi G46 con scope distinto. Tutti i build/log, config/argv, dati grezzi, input, campi, failed trials, rectification e source snapshot sono conservati. Il generatore rifiuta root già sigillate.

Protezione finale:14inventari completi parent di programma più C10 con121membri;15binding G15, SOURCE congelato901cbb4a38916190df6a881bb561b6558dd997dd pulito, storico con92749metadata invariati e8binari G45 identici;58file storici protetti. 808identità PID/starttime controllate, nessun processo osservato vivo residuo; nessun job estraneo terminato. Picco PSS supervisionato massimo1.072363GiB. Guard campionato0.5s, swap job64MiB, riserva host max64GiB/25%iniziale; PSS campionata può perdere picchi brevi e non è un limite kernel.

Root esterne write-once:
- A: `/home/jlpfritas/HPC-POMDP/Arcana/ARCANA_WORLD_EVIDENCE/R6/R6_G47_GEOMETRY_COMPATIBILITY_20261128_NEW01`.
- B: `/home/jlpfritas/HPC-POMDP/Arcana/ARCANA_WORLD_EVIDENCE/R6/R6_G15R_CORRECTED_REGIONAL_20261128_NEW01`.
- C: `/home/jlpfritas/HPC-POMDP/Arcana/ARCANA_WORLD_EVIDENCE/R6/R6_G47_T0_DECISION_PACKS_20261128_NEW01`.

Tre manifest distinti, verifica indipendente dell’inventario completo e archivio LFS integrale con fallimenti. La ricevuta finale esterna ai bundle lega SHA/commit dell’archivio, manifest, documenti e verifica del nuovo download remoto; i bundle non vengono modificati dopo il sigillo. Alias file materializzati a contenuto identico; alias directory mantenuti relativi senza file extra fuori inventario. La fixture reale di pack/extract verifica il caso problematico G46. Codice sul branch sviluppo, evidenze su branch separato; nessun force-push.

## Prossime azioni e obiettivo planetario

1. G47: definire un’effettiva formulazione curva/FE/condizione meccanica coerente o un problema esplicitamente non nullo con precondizionamento, prima di nuovi solve. Qualificare piccoli operatori, H/C/lift, costante di pressione e reazioni; solo dopo rank1/2/4/8, datum originale e parità grezza. Nessuna sottrazione rotazionale o correzione del forcing.
2. G15-R: rispettare il verdetto e i limiti raggiunti; qualsiasi seguito oltre il contratto richiede nuova autorità. Non usare la regione sperimentale come T0 globale o WORLD_HISTORY.
3. Autore: scegliere la famiglia P1, poi P2 condizionata; P3individua il primo fenomeno chiuso con reazione normale e budget energetico autorizzati. I valori si presentano dopo la scelta con fonti e closure, non si assegnano autonomamente.
4. Interfaccia reale SHELLS–ASPECT su tracce non coincidenti: test aggiunzione/forza/momento/lavoro, proprietà delle celle/facce/ghost, riferimento comune, reazione normale e partizione OneBar. Schemi non sostituiscono questa qualifica.
5. Dopo autorità T0: inizializzatore fisico limitato e primo sottosistema chiuso verso Physical T1; nessun gate universale di tutti gli engine (D024). HistoryStore nativo/retention, benchmark di storage e query/raffinamento derivato prima delle traiettorie lunghe.

L’obiettivo resta **WORLD_HISTORY210Ma→0ka**, ultimi200ka inclusi: geologia e topografia/batimetria, risorse naturali anche marine/acquatiche, Deep con leggi e budget propri, clima/idrologia/erosione/suoli/biomi, flora/fauna, popolazioni/insediamenti/civiltà. Query per regione/epoca/processo e raffinamento con provenance, parent/anchor consistency, convergenza e incertezza; assenza di risoluzione esplicita. Preservati12anchor[200,125,120,20,15,14,13,12,11,10,5,0]ka, CHA-1a66Ma, H0sigillato e500000000000byte provvisori. Physical T1 è una tappa.

`A_FULL_MANTLE_ADAPTIVE`; D024/D025ACTIVE; physical_T1=null; scientific_promotion=false; physical_acceptance=false; mantle_initial_state_admitted=false; mantle_provider_qualified=false; global_solve_authorized=false; WORLD_HISTORY_PRODUCTION_AUTHORIZED=false; material_assignments=0; M01_engine_executions=0; ARCANA_global_solves=0; WORLD_HISTORY_advance_years=0. Gli anni e solve regionali sperimentali sono quelli misurati sopra e non vengono etichettati zero.

## Sigilli e consegna del29novembre2026

Archivio completo: `G47_G15R_T0_FULL_EVIDENCE.tar.zst`, 1483728629byte, SHA256 `d91c40a3e982dd643a1dbd14a5d05bdb8ce75f60885db04a26848595e62c3bdb`. Inventari originali ed estratti locali verificati integralmente. Ulteriore audit read-only sui12checkpoint riusati e2restart:98endpoint generati più2T0 verificati nel contenuto effettivo; nessuna modifica ai bundle sigillati.

| Manifest | SHA256 |
|---|---|
| A | `5292d2ee1ebb149dccf203d1eb6545dd1dd7d66776666c78a478a0912487c644` |
| B | `826e6874f444c2b21c6633ea3a816acc1f20dec412e629ce7b5232a919b4add4` |
| C | `57d52d37693ede68b60f76e28fe8e692968f36fe77f7e0c87c1c63ad85c891f4` |
| VALIDATION | `cef590495c21395415f453a7e9e42ee44c606f1811040298048c55dbbbfbdaea` |

Pubblicazione GitHub LFS e nuovo download remoto conclusi: archivio completo e manifest scaricati in una clone nuova con storage LFS inizialmente vuoto;18checksum pubblicati e tutti275422membri dei4inventari estratti verificati. Non è stato riutilizzato il payload della cache LFS locale. Il blocco automatico per limite di utilizzo ha interrotto solo la lettura di un log; la pipeline già avviata ha completato sigilli e verifica locale.

## Ricevuta finale GitHub

Consegna completa il29novembre2026. Branch evidenze `evidence/g47-g15r-t0-20261128-new01`, commit **`d87e06f041e47441779678bf668c9a87f82a01cd`**, [archivio e istruzioni complete](https://github.com/siegmound/ARCANA_WORLD/tree/d87e06f041e47441779678bf668c9a87f82a01cd). Commit di chiusura del codice **`84a8070e2530924b9cfbd9c7cde156c75780bbbf`**. La storia Git della [ricevuta finale](../../experiments/r6_thermo_provider_pilot_v1/g47_fair_receipt_v1.json) identifica il commit di pubblicazione conclusivo; la [verifica dettagliata](../../experiments/r6_thermo_provider_pilot_v1/g47_delivery_verification_v1.json) conserva tutti i checksum e gli inventari del download effettivo. Nessun bundle scientifico è stato modificato dopo il sigillo.

I tre esiti restano indipendenti: G47 BLOCKED, G15-R162yr PASS, T0 decisioni aperte. Nessun risultato condizionale promosso a fisica globale o storia canonica.
