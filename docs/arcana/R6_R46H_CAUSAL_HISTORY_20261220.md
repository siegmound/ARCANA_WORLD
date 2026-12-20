# ARCANA R46-H · Storia causale gerarchica

**Decisione.** Mantenere la custodia raw originale. Per la consultazione sperimentale usare nove ancore Morton numeriche, log sigillato e ricostruzione globale offline. Esito parziale per la produzione. Nessuna modifica fisica e nessun nuovo istante.

R45-C b323cb9d20c35f38b947cc9394337ac5bbc9d58e resta il riferimento. La storia fisica termina al checkpoint r6checkpoint_ad7337d039d61a10f3bf31901e5e0a091521454648da8a0d9a12d8d76eea80be, 1047434469304.6006 s. Rimangono 44 storie ereditate, 105 ancore antecedenti e 44 R44. CANON_R_G_SCOPE PASS, T0-R-D CLOSED_1_OF_8, WORLD_HISTORY e M01 invariati. Sono conservate le evidenze negative dei provider.

| Gate | Risultato verificato |
|---|---|
| G0 | Identità, 149 clock, 132 stati R44, tre rami, otto rifiuti, 163 eventi di eleggibilità |
| GA | PARTIAL. Tre lotti verificati. Checkout e risorse condivise con dipendenze aperte restano in custodia |
| GB | PASS numerico sullo stesso ABI. Due eccezioni geometriche esplicite. Raw sempre necessario per fedeltà byte a byte |
| GC | NO_GAIN per la catena XOR provata. Conservato il riferimento Morton a un salto |
| GD | PASS sullo schedule registrato, 43 passi per ramo per entrambi gli starter. PARTIAL per le decisioni, otto rifiuti non rieseguiti |
| GE | PASS per il catalogo e i campioni misurati. Nessuna nuova qualifica grafica |
| GF | Capacità condizionale a 100 ka e 1 Ma nei profili lean e centrale. 21 e 210 Ma eccedono il limite |
| GG | Inventario, SHA256 e riproduzione delle tabelle. Vedere receipt.json e chiusura PROJECT_LEDGER |

## Informazione necessaria

Il grafo in field_contract.json conserva il legame al manifest raw di ogni campo, supporto, unità e dipendenze. Stato necessario comprende spostamento, velocità, tensioni, memoria, energia, stock, stato basale, clock e inviluppo del controller. La geometria viene rigenerata da u, geo/b, geo/sea, geo/mass e dalle colonne di riferimento. La prova di ablazione ha restituito parità numerica per 130 stati. L'indice 0 nominal e il 41 upper_viscosity richiedono la geometria integrale. I campi privi di prova di eliminabilità sono conservati. Il contratto non dimostra minimalità matematica.

L0 mantiene mesh SOURCE, runtime, riferimenti di fase, precarico e archivi. L1 conserva gli indici 0, 1, 3, 4, 24, 25, 41, 42, 43. L2 usa la chiusura delle dipendenze a un salto e una transazione per i tre rami. L3 associa log e digest ai passi interni. L4 ammette cache rigenerabili di sola lettura. I 216 record del segmento comprendono una testata, 44 accettazioni, 8 rifiuti e 163 eleggibilità. La prima era già presente all'ingresso R42. Il segmento compresso occupa 601257 B. I riferimenti a inviluppi, contratti, runtime e dati esterni rimangono indispensabili. Il log da solo non costituisce un restart.

## Confronti

| Copertura | Rappresentazione | Byte |
|---|---|---:|
| 132 stati | Raw logici verificati | 54543295251 |
| 132 stati | Primo conteggio dei blocchi raw compressi | 32338641091 |
| Archivio R44 con ingresso | Raw allocati inclusi indici | 32788045824 |
| 132 stati | HCH numerico nativo, profondità osservata 7 | 25105117184 |
| 132 stati | Morton numerico R45-C con padding canonico | 16175067136 |
| 27 stati diretti | Nove pivot Morton e dipendenze | 3285499904 |
| 44 istanti, accesso differito | Stima MILP a 4 h inclusi costi fissi di indice e controllo | circa 3306300000 |

Il prototipo HCH nativo costa il 55,21% in più del confronto numerico Morton. La selezione causale riduce di circa il 79,6% la stima di spazio rispetto alle 44 ancore Morton, con tempi di accesso differiti. Questa è una differenza fra due rappresentazioni numeriche alternative, senza risparmi aggiuntivi sulla custodia protetta. La stima del MILP non include i 310,53 GB già presenti e non è il peso dell'intero FAIR. Per passare da nove pivot a uno stato successivo si devono mantenere validi il runtime, lo schema, gli ingressi e il log. Le due catene complete sono partite dall'indice zero. La verifica di tutti gli stati materializzati non equivale a rieseguire ogni possibile finestra da ogni pivot.

I 10 byte significativi degli slot x87 da 16 preservano segno dello zero e payload numerici. Il padding azzerato non recupera il digest raw. Sulle 256 colonne complete campionate, 64 livelli e tre componenti, il modello di frequenze marginali dei byte addestrato nel prefisso ha misurato sul suffisso 69,18 bit per slot significativo diretto, 61,38 per XOR temporale, 66,48 tra modi e 41,71 tra livelli consecutivi. I valori escludono il costo dei riferimenti, del modello e delle condizioni iniziali. Sul campione nominale i gruppi da uno a otto salti riducono lo spazio da 6926276 a 6666845 B con decodifica cumulativa da 24,5 a 73,6 ms. Non si può dedurre un guadagno sull'intera griglia da questi margini. Il confronto integrale prevale.

Per una sorgente nota il costo medio di un codice univocamente decodificabile è limitato inferiormente dall'entropia. Il prossimo stato può essere deterministico dati programma, eventi, stato iniziale e parametri. L'accesso casuale trasferisce parte del costo sul calcolo. Senza una distribuzione dei futuri domini non è nota alcuna soglia assoluta di compressione. In particolare il caso lean a 210 Ma consentirebbe circa 6,31 MB per ancora rispetto a 402,83 MB prudenziali. Il caso centrale esaurisce il budget anche senza le ancore. Né l'aggregazione di eventi né un incremento del passo fisico sono strumenti di compressione autorizzati.

[Pulizia](R6_R46H_CLEANUP_20261220.md) · [Prestazioni](R6_R46H_REPLAY_PERFORMANCE_20261220.md) · [Scenari](R6_R46H_HORIZON_BUDGET_20261220.md) · [Ripristino](../../experiments/r6_t0_r46h/RESTORE.md)
