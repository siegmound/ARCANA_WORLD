# Qualificazione del runtime parallelo ARCANA su FAIR

Il lavoro riparte dal commit `10bfeadac336a038b20333c8905565c78ebd92bf`. I budget, i confronti e i gate sono stati congelati in `6048cb59` e negli addenda in `47da04c8`, `f1f94957` e `102c33e5`. Il [contratto CPU](../../experiments/r6_parallel/contract.json), il [contratto CUDA](../../experiments/r6_parallel/gpu_contract.json) e le [istruzioni di riproduzione](../../experiments/r6_parallel/RESTORE.md) documentano i comandi. Le prove negative e gli output parziali dei tentativi iniziali sono inclusi nell'evidenza. Sono stati corretti la dipendenza opzionale assente, la gestione dell'eccezione nativa SLB2024, e la serializzazione di scalari NumPy nei rapporti.

## A — Runtime comune

FAIR esponeva 64 core fisici, 128 CPU logiche, quattro nodi NUMA, circa 962 GiB di RAM disponibile su 1 TiB e due RTX 5090 di 32 GiB. Prima della prova non c'erano quote attive di memoria o CPU sul cgroup della sessione. L'executor Linux implementa riferimento seriale, pool di processi, affinità su una CPU logica per core fisico in ordine interlacciato tra NUMA, limite di memoria virtuale per worker, addebito atomico del budget, ID derivati dalla chiave del task, raccolta ordinata e una finestra di al massimo due richieste per worker. La supervisione fa fallire la campagna se un worker muore o viene sostituito. I test verificano timeout, terminazione dei worker, budget, ordine, duplicati e backpressure. Per il riferimento seriale il limite hard è quello del comando esterno.

BLAS e OpenMP usano un thread nei runner. HiGHS riceve la configurazione a un thread. Le finestre con 64 worker sono sequenziali. Le finestre indipendenti hanno maschere disgiunte quando eseguite insieme. I valori di memoria indicano la somma dei picchi RSS dei processi osservati, una stima che include pagine condivise e picchi raggiunti a tempi diversi. I valori temporali includono avvio e chiusura del pool. L'affinità garantisce il piazzamento CPU e favorisce la località dei working set allocati dai worker. Non è stata imposta una policy di binding della memoria. [Architettura e interfaccia MPI](../../experiments/r6_parallel/ARCHITECTURE.md)

## B — Termochimica P1

Due modalità riusano lo stesso minimizzatore. La prima parallelizza punti e seed indipendenti; la seconda delega la costruzione degli pseudocomposti e il pricing delle fasi al pool. Il coordinatore genera gli stessi numeri casuali nella stessa sequenza, accetta colonne in ordine fisso e mantiene molteplicità, LP, KKT e controlli originali. Ogni worker dispone dei propri oggetti BurnMan. Il profilo CPU individua le attività e interazioni delle soluzioni e le chiamate ripetute SLSQP. I benchmark separano 64 stati completi, con le otto prove R3 ripetute, da una campagna di composizioni a punti P/T ammessi. Entrambe conservano la parità a 1, 2, 4, 8, 16, 32 e 64 core. Il percorso interno a otto worker riproduce gli otto esiti, compresi i due arresti, in 10,59 s, distribuendo 3735 task di colonne e pricing.

SLB2024 conserva i limiti del provider. A 2000 K l'albite fallisce già a 100 GPa e il campionamento con modulo isotermo positivo arriva a circa 87,99 GPa. La coesite a 150 GPa ha invece un bracket ammissibile. L'inversione indipendente dell'identica EOS produce 1,03102e-5 m³/mol e un modulo isotermo di 257,62 GPa, con residuo di pressione zero alla precisione riportata. Il controllo a 125 GPa riproduce il volume nativo entro 1,20e-15 relativo. L'inversione è diagnostica e il provider rimane congelato. SLB2011 supera anche i quattro punti condizionali da 40 a 110 GPa a 2000–2150 K con entrambe le inizializzazioni. Sono uno screen P/T isolato, senza certificazione delle transizioni o di una colonna radiale.

A inventario fisso REFERENCE_METAL_CONTROL, il bilancio stechiometrico con sei ossidi e Fe/Ni metallici individua una frazione metallica di 0,30. Aggiungendo una colonna stechiometrica NiO, l'intervallo diventa 0,299272–0,300000. Le frazioni 0,20 e 0,40 sono incompatibili con queste basi. La differenza rispetto al test aritmetico R3 a 0,20 viene dal vincolo sullo stock di ossigeno e dal site di Ni ammesso nella base, non da una nuova scelta di composizione. Il bilancio degli elementi è entro 1e-10. L'equilibrio di partizione richiede un riferimento Gibbs coerente e un modello di Ni/ossigeno nelle due fasi.

L'archivio Zhai–Wei–Gao–Sun è CC BY 4.0. Il README attribuito agli autori e il checksum pubblicato sono conservati. Il contenuto descritto riguarda nuclei critici e forze motrici del modello cinetico. La nuova fonte e il lavoro metodologico su Ni puro e Fe–O non forniscono una griglia Gibbs solido/liquido compatibile e completa per il benchmark ARCANA. Nessuna nuova chiusura radiale, nessuna assegnazione di P2 o P3. [Zhai et al.](https://doi.org/10.1029/2026GL124720) · [Dataset CC BY 4.0](https://doi.org/10.5281/zenodo.20534802) · [Wei e Sun](https://doi.org/10.1103/9ctg-8fp7)

## C — G48 sparse e azione locale

Assembly locale parallelo di celle e facce, riduzione ordinata, restrizioni sparse e lift conservativo. Le matrici dense e le evidenze seriali originali restano oracle. Il confronto dei blocchi a 20 celle ha errore relativo massimo 7,23e-11 rispetto all'oracle con quadratura differente. A 48 celle la stessa quadratura dà parità esatta nei blocchi confrontati. Per 192 celle l'operatore globale rimane sparse e l'inf-sup L2 proviene dal problema generalizzato di Schur con azione implicita. L'azione per tensori locali è verificata anche simulando l'ownership di 1/2/4/8 partizioni logiche senza comunicazioni MPI.

| Celle | Mesh | Inf-sup L2 | H^(-1/2), grado 16 | Errore velocità | Norma reazione | Residuo DG |
|---:|---|---:|---:|---:|---:|---:|
| 6 | Base | 0,24444 | 0,34477 | 0,24090 | 1,54e-14 | 2,21e-2 |
| 13 | AMR | 0,25336 | 0,34657 | 0,21775 | 0,56150 | 1,50e-2 |
| 20 | AMR | 0,24461 | 0,34656 | 0,21765 | 0,57169 | 1,31e-2 |
| 48 | Uniforme | 0,23348 | 0,35823 | 0,03584 | 3,04e-13 | 1,05e-3 |
| 192 | Raffinamento tangenziale uniforme a due strati radiali | 0,17330 | — | 0,03423 | 0,00846 | 3,86e-5 |

Green, gauge, kernel rotazionale, forza, momento, lavoro virtuale e residui nelle equazioni della variante passano alle tolleranze originali. L'errore di velocità sui casi AMR da 13 e 20 celle ristagna. La reazione manufactured esatta è zero e l'errore sui due operatori AMR non scende. La famiglia finita supporta la variante Q1 continua come candidata, con stabilità asintotica e accuratezza sotto AMR ancora aperte. Matrici sparse, azione locale e test di ownership preparano l'integrazione. Mancano vettori distribuiti, scambio ghost, precondizionatore qualificato e riproduzione nativa. Zero chiamate ASPECT G48.

## D — HistoryStore

Hash e compressione dei chunk sono calcolati in processi indipendenti. Il coordinatore verifica l'hash ricostruito di ogni file, conserva una copia per hash e codec e pubblica il batch e il lineage in una transazione SQLite. Le prove usano il checkpoint G46 e tre checkpoint G15-R consecutivi con metadati sperimentali. Il ripristino è verificato byte per byte. Il test interrompe una transazione con exit 33; il record rimane invisibile e gli oggetti marcati restano recuperabili. I test concorrenti qualificano la deduplicazione del medesimo chunk e la coerenza del catalogo. Compressione e fsync dominano il profilo. Nessuna nuova esecuzione ASPECT per HistoryStore e nessuna epoca canonica associata ai checkpoint.

## E — CUDA

Un task su ciascuna RTX 5090, con CPU sul NUMA vicino al dispositivo. Il riferimento single-core C++ testa la Birch–Murnaghan fredda su rapporti di volume ammessi, la miscelazione hcp Fe–Ni sulla slice della fonte e una contrazione di quadratura Q1 a 64 punti. Le misure separano contesto, allocazione, invio, kernel e ritorno. In FP64 l'errore normalizzato massimo osservato è 1,63e-15 e l'errore di partizione dell'unità è dell'ordine di 1e-15. FP32 e mixed (dati float, calcolo double) sono misurati con la stessa metrica e mantengono errori troppo grandi per il gate. A circa un milione di valutazioni, FP64 raggiunge 13,6–13,9× per il kernel Birch–Murnaghan e 10,5–10,7× per la miscelazione, con i trasferimenti a contesto caldo rispetto a un singolo core. In quadratura il trasferimento annulla il vantaggio e il GPU resta più lento. Mancano il confronto con il backend CPU ottimizzato a più core e la parità della catena EOS/FE completa. GPU mantenuta come prototipo isolato, senza produzione.

## F — Scaling e configurazioni su FAIR

| Misura | 1 core | Miglior misura | Speedup | Efficienza | RSS aggregato stimato |
|---|---:|---:|---:|---:|---:|
| P1, 64 stati | 238,15 s | 10,95 s su 64 | 21,76× | 34,0% | 8,06 GiB |
| P1, 43.776 valutazioni P–T–X | 3,12 s | 1,67 s su 8 | 1,87× | 23,4% | 1,30 GiB |
| G48, assembly 48 celle | 12,26 s | 1,03 s su 32 | 11,93× | 37,3% | 5,73 GiB |
| HistoryStore zlib6 | 0,49 s | 0,49 s su 1 | 1,00× | 100% | 0,04 GiB |
| HistoryStore lzma3 | 0,88 s | 0,49 s su 4 | 1,81× | 45,4% | 0,21 GiB |

Per stati P1 costosi, usare 64 core per ridurre la latenza di un batch pieno. Per dividere la workstation tra campagne, 16 core per gruppo danno 12,26× sul carico misurato. Per valutazioni P–T–X brevi, otto worker danno il minimo misurato. L'assembly G48 a 48 celle beneficia di 32 worker per latenza, oppure 8–16 per impiego concorrente. A 192 celle, otto worker danno 6,97× nel test. Il carico di archivio da 15,8 MB è adatto a zlib seriale o a lzma con quattro worker. Per lzma 4 e 16 worker differiscono di meno di 1 ms, a favore del profilo con meno risorse. La scelta del codec conserva la semantica esatta. Il CSV riporta tutti i punti di scaling forte, incluse le misure in cui il costo di avvio e riduzione supera il vantaggio.

I risultati CUDA riguardano batch isolati. Il percorso di produzione mantiene CPU FP64. Gli errori massimi normalizzati misurati in FP32 e mixed sono dell'ordine di 1e-7. La memoria device massima osservata è circa 65 MiB. Il calcolo della reazione e il residuo DG G48 restano parte di ogni qualifica futura. [Tabella completa dei benchmark](../../experiments/r6_parallel/benchmark_summary.csv)

## Ammissione scientifica

P1-B, A_FULL_MANTLE_ADAPTIVE, D024/D025, canon v0.3.73 e G15-R restano le autorità. T0 completo resta bloccato dalla copertura di fase e composizione del mantello, dal Gibbs del nucleo caldo su un dominio utile, dal partizionamento e dalla stabilità meccanica AMR. Zero M01, spin-up, traiettorie regionali, assegnazioni canoniche, solve globali e avanzamento WORLD_HISTORY. Nessun benchmark G44 ripetuto.

Il [receipt e manifest](../../experiments/r6_parallel/receipt.json) identificano l'archivio, i commit e il download verificato.
