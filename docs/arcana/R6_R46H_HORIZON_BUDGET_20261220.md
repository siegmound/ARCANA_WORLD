# R46-H · Capacità condizionale

| Anni | Profilo | Regolari | Extra | R45-C GB | R46-H GB | Gap GB | A max MB | Replay giorni |
|---|---|---|---|---|---|---|---|---|
| 100000 | lean | 5 | 2 | 436.28 | 378.37 | 0.0 | 17778.703 | 0.7 |
| 100000 | central | 8 | 2 | 461.97 | 384.0 | 0.0 | 6202.766 | 1.2 |
| 100000 | dense | 737 | 8 | 1836.39 | 1580.91 | 1080.91 | 0.0 | 122.5 |
| 1000000 | lean | 61 | 2 | 455.79 | 401.1 | 0.0 | 1972.66 | 10.0 |
| 1000000 | central | 106 | 8 | 810.45 | 471.69 | 0.0 | 527.015 | 17.6 |
| 1000000 | dense | 10654 | 98 | 19331.52 | 16420.38 | 15920.38 | 0.0 | 1772.1 |
| 21000000 | lean | 1303 | 12 | 889.75 | 909.4 | 409.4 | 91.498 | 216.6 |
| 21000000 | central | 2293 | 168 | 8590.75 | 2449.13 | 1949.13 | 6.824 | 381.4 |
| 21000000 | dense | 231040 | 2098 | 408112.7 | 346196.38 | 345696.38 | 0.0 | 38431.7 |
| 210000000 | lean | 13041 | 106 | 4994.02 | 5713.06 | 5213.06 | 6.307 | 2169.2 |
| 210000000 | central | 22960 | 1680 | 82112.39 | 21135.88 | 20635.88 | 0.0 | 3819.1 |
| 210000000 | dense | 2313684 | 20998 | 4082103.44 | 3462575.13 | 3462075.13 | 0.0 | 384864.1 |

Il saldo parte da 310.531 GB misurati dopo la pulizia, inclusi i pivot. Sono aggiunti 20 GB di riserva e 45 GB di lavoro temporaneo prudenziale. Il limite operativo resta 500 GB decimali. Il massimo per ancora vale zero se gli altri costi esauriscono il budget. Il modello conserva il raw storico. La simulazione futura richiederebbe una decisione sulla conservazione raw e sulla ridondanza. Le proiezioni numeriche sono condizionali alla rappresentazione futura e non autorizzano produzione.

Il costo prudenziale per ancora completa è 402.828 MB, massimo della chiusura Morton osservata più l'intero overhead dell'indice. I flussi di log contano 190.859 B/anno prima dei moltiplicatori. La capienza temporale divide 14400 s meno 28 s per i tassi 0.89260, 1.57153, 158.36914 s/anno. Il primo tasso prende il massimo fra due stime sul tratto raggruppato, il secondo usa il replay completo e il terzo il singolo passo più oneroso per anno. È incluso un margine del 25%. Un intervallo più esteso di quello osservato non ha verifica sperimentale. Il costo forward proxy usa separatamente 0,919359 s/anno. Nessun tasso dimostra validità fisica futura.

Per ogni scenario budget_inputs.json mantiene conteggi, cadenze, repliche e supporti R45-C. I domini comprendono materiali e chimica profonda, atmosfera, oceano, idrologia e suoli, vegetazione e fauna, popolazione e insediamenti, eventi, flussi ai confini, raffinamento e cache Viewer. I dati biologici, ecologici, demografici, culturali e tecnologici sono proxy di capacità. Restano da qualificare griglie native, interazioni, stagionalità, migrazioni, speciazione, semi casuali, trasferimenti e causalità. Nessuna deduplicazione tra domini è assunta. La variante lean a copia singola non modifica la politica di backup. Il file sensitivity.csv varia separatamente cadenza, costi, repliche, eventi, velocità e SLA. Il JSON include il confronto incrociato a perimetro costante.

## Ottimizzazione storica

| Formato | SLA s | Uniforme GB | Greedy GB | DP GB | MILP GB | Ancore | Max stimato s | Gap |
|---|---|---|---|---|---|---|---|---|
| HCH | 900 | 16.2384 | 18.9997 | 15.6842 | 15.6472 | 17 | 856.3 | 0.0 |
| HCH | 3600 | 6.6571 | 13.4106 | 6.6569 | 6.6569 | 11 | 3361.7 | 0.0 |
| HCH | 14400 | 5.4241 | 5.4241 | 5.4241 | 5.4241 | 9 | 4090.9 | 0.0 |
| HCH | 43200 | 5.4241 | 5.4241 | 5.4241 | 5.4241 | 9 | 4090.9 | 0.0 |
| HCH | 86400 | 5.4241 | 5.4241 | 5.4241 | 5.4241 | 9 | 4090.9 | 0.0 |
| Morton | 900 | 6.2501 | 5.8807 | 5.8804 | 5.8804 | 16 | 856.3 | 0.0 |
| Morton | 3600 | 4.041 | 4.0432 | 4.0404 | 4.0404 | 11 | 3584.3 | 1.1327249432839302e-16 |
| Morton | 14400 | 3.3063 | 3.3063 | 3.3063 | 3.3063 | 9 | 4090.9 | 1.386225637383255e-16 |
| Morton | 43200 | 3.3063 | 3.3063 | 3.3063 | 3.3063 | 9 | 4090.9 | 1.386225637383255e-16 |
| Morton | 86400 | 3.3063 | 3.3063 | 3.3063 | 3.3063 | 9 | 4090.9 | 1.386225637383255e-16 |

L'ottimizzazione minimizza i byte a SLA fissato sui 44 stati noti. La DP somma chiusure individuali, il MILP addebita una sola volta ciascun gruppo di blocchi con uguale raggiungibilità. I metadati fissi usano un limite prudenziale. Ogni arco controlla tutti i punti interni, con margine e costo di apertura. Gli SLA di 12 e 24 ore sono soltanto scenari. La futura politica online dovrebbe creare un'ancora prima del superamento del limite, agli eventi irreversibili e ai cambi di legge, mantenendo i passi fisici. Le scelte non sono attivate.

## Riconciliazione dopo il rilascio

Il clone indipendente ha riprodotto bit per bit le tabelle dell'estratto con la misura congelata. Al rilascio delle directory temporanee, gli archivi finali, i rapporti e il clone di verifica portano la misura a 310735396864 B. La differenza è 204570624 B rispetto alla base congelata. La stessa formula con questo solo aggiornamento restituisce i seguenti totali in GB, riportati anche in receipt.json.

| Anni | Lean | Centrale | Denso |
|---|---:|---:|---:|
| 100000 | 378.57 | 384.21 | 1581.11 |
| 1000000 | 401.31 | 471.89 | 16420.58 |
| 21000000 | 909.60 | 2449.34 | 346196.59 |
| 210000000 | 5713.26 | 21136.09 | 3462575.34 |
