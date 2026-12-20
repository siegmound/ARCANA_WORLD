# R46-H · Ricostruzione e tempi

I due replay coprono ciascuno 43 transizioni interne per tre rami, 6064.185382 anni di storia R44. Lo starter originale ha richiesto 7626.08 s complessivi, quello numerico 7553.67 s. Ogni esecuzione è rimasta sotto 14400 s. Il ponte dal trasferimento R42 al primo stato R44 è stato provato a parte in 126,61 s. Nessuna reiniezione di stati originali nei due percorsi. A ogni endpoint sono verificati clock, identificatori associati, campi e rapporti fisici senza le durate. Le 44 proposte del controller sono state controllate a partire dalle misure registrate. Gli otto rifiuti storici sono conservati con le cause. Non si dichiara riesecuzione delle prove rifiutate né ricostruzione dei byte di padding.

## Finestre sovrapposte

| Passi | Finestre A+B | Wall max s | CPU max s | Max s/anno |
|---|---|---|---|---|
| 1 | 86 | 222.449 | 1370.615 | 126.695 |
| 2 | 84 | 441.109 | 2688.384 | 88.643 |
| 4 | 80 | 856.542 | 5311.979 | 44.257 |
| 8 | 72 | 1677.752 | 10398.993 | 17.473 |
| 16 | 56 | 3306.634 | 20659.471 | 8.918 |
| 32 | 24 | 6150.485 | 37408.053 | 1.907 |
| 43 | 2 | 7624.024 | 45956.143 | 1.257 |

Tutte le finestre contigue sono estratte dai timer delle due catene in memoria. Wall indica il massimo tra i tre tempi di ramo sommati nella finestra. CPU somma i tempi di processo dei rami. I massimi sono indipendenti. Avvio, ripristino e attesa del supervisore compaiono nel wall totale. Le finestre annidate non costituiscono lanci a freddo indipendenti.

| Starter | Indice | Singolo freddo s | Riuso s | Rapporto |
|---|---|---|---|---|
| raw | 0 | 134.58 | 127.67 | 1.054 |
| raw | 3 | 140.58 | 127.66 | 1.101 |
| raw | 24 | 182.6 | 177.54 | 1.028 |
| raw | 42 | 224.61 | 220.04 | 1.021 |
| numeric | 0 | 134.58 | 133.48 | 1.008 |
| numeric | 3 | 140.58 | 133.22 | 1.055 |
| numeric | 24 | 182.6 | 170.75 | 1.069 |
| numeric | 42 | 224.61 | 217.71 | 1.032 |

Ogni lancio usa tre gruppi di otto core, BLAS a un thread e kernel nativo a otto. Le due catene simultanee usano le CPU 0–23 e 24–47. Il riferimento singolo usa 0–23. Contesa di memoria, filesystem e allocazione dei core limitano l'interpretazione del confronto. Nessuna evidenza di un guadagno sistematico 2×. Il writer produttivo resta disabilitato. I tempi di costruzione offline includono lettura, codifica, commit e confronto. La costruzione HCH ha richiesto 1411.0 s, il confronto Morton 1230.4 s sommando le singole epoche. Questi tempi non misurano il costo aggiuntivo di un writer integrato nel solver.

## Interrogazioni esatte in secondi

| Caso | N | Freddo p50 | p95 | Max | Ripetuto p50 | p95 | Max |
|---|---|---|---|---|---|---|---|
| field | 18 | 1.0919 | 1.22072 | 1.27264 | 0.0012 | 0.00122 | 0.00123 |
| block | 18 | 1.15236 | 1.62188 | 2.54224 | 0.00245 | 0.00256 | 0.00258 |
| geo | 18 | 2.49921 | 6.1307 | 6.67017 | 0.00058 | 0.0006 | 0.0006 |
| column | 18 | 2.10064 | 5.58237 | 6.18183 | 4e-05 | 4e-05 | 5e-05 |
| HCH | 14 | 6.25084 | 20.85317 | 20.99822 | 5.12616 | 19.66808 | 19.67625 |
| Morton | 14 | 8.54403 | 10.53284 | 10.96266 | 7.50511 | 8.76801 | 9.71161 |
| RAW | 14 | 4.98971 | 6.94715 | 7.48939 | 4.86685 | 6.94943 | 7.37026 |

Il freddo applicativo riapre indici e dipendenze senza svuotare la cache del sistema. Per campi e blocchi il secondo accesso beneficia della LRU. Le letture globali attraversano i tre rami e ricalcolano i digest. I percentili sono statistiche descrittive. Il controllo dei 149 clock è separato dai 18 frame HTTP. Il picco campionato ogni 20 s ha raggiunto 39.980 GB PSS, 68.011 GB RSS e 44.732 GB di area R46-H. Sono campioni dei processi con directory di lavoro ARCANA. RSS può contare pagine condivise più volte.

## Ripristino effettivo

Dopo l'estrazione in una directory nuova, tre processi hanno letto il pivot numerico 1 e ricostruito il checkpoint 2 esclusivamente dal log verificato e dagli input ammessi. Il costo di calcolo e verifica è stato 136,51–140,37 s, oltre a 6,98–15,54 s di setup. Una seconda richiesta allo stesso stato in memoria, con controllo dei digest, ha richiesto 0,329–0,340 s. Questo risparmio riguarda solo la ripetizione della stessa interrogazione. La ricostruzione dell'intero intervallo resta dominata dal solver.
