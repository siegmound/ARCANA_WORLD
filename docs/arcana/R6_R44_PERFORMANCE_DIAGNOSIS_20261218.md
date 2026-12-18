# ARCANA R44 — Analisi delle prestazioni e ripresa per coppia SOURCE

## Stato effettivo alla pausa

- Clock fisico **27,881.452316626066 anni** da T0.
- Estensione R44 758.047160318599 anni.
- Ultimo checkpoint r6checkpoint_63ad2f60cf78c36f56d16b2410914c6e274ea327ae7b374c3dd136e3effcc566.
- 25 checkpoint temporali nuovi, 75 stati di ramo, otto trial rifiutati.
- Tempo cumulativo della campagna 5955.908 s (1 h 39 min 16 s).
- Verifica indipendente PASS di 30,734,162,394 byte e replay numerico esatto del checkpoint finale sui tre rami.
- RAM RSS di picco 56,764 GB, PSS 18,919 GB. Custodia complessiva 313,576 GB.

La pausa è stata richiesta dall'autore e attuata dopo il trial corrente, con commit causale e HistoryStore già riconciliati. Il checkpoint resta interrogabile. Le tre traiettorie mantengono massa relativa circa 1,8e-16, energia cumulativa relativa tra 1,34e-11 e 5,37e-11, equilibrio relativo sotto 1,83e-13, margine di fase almeno 49,33 K e massimo rapporto Coulomb 1,0.

## Rallentamento misurato

| Misura | R42 | R44 prima della pausa |
|---|---:|---:|
| Passo temporale mediano (anni) | 650.663 | 25.311 |
| Tempo mediano trial whole/half (s) | 158.707 | 179.851 |
| Tempo mediano checkpoint (s) | 4.317 | 28.902 |
| Tempo mediano step complessivo (s) | 163.220 | 217.603 |
| Secondi di calcolo cumulativi per anno simulato | 0.3175 | 7.8569 |

Il costo per anno simulato aumenta di 24.75 volte. Il passo mediano si riduce di 25.71 volte. Il costo del singolo trial aumenta di circa il 12%. La causa dominante è l'obbligo precedente di chiudere una finestra di forcing e materializzare il checkpoint a ogni crossing di edge. Il solver deve svolgere il confronto whole/half per tutte e tre le traiettorie, ossia nove integrazioni primitive per trial, con dipendenza sequenziale tra i due semipassi.

I rifiuti hanno assorbito 610.641 s (circa 10,3% del cumulativo). Le cause erano la cancellazione nella correzione GPE a piccolo spostamento e la consistenza della proiezione endpoint a precisione finita. Sono state corrette e qualificate conservando le soglie. I rifiuti originali rimangono nel registro.

## Profiling su un singolo passo reale dall'ultimo checkpoint

Il trial nominale all'orizzonte di 3,968 anni dura 62,43 s con il solver R44 e 54,65 s con il percorso R42 diagnostico. L'endpoint R44 costa 25,85 s, integrazione laterale 21,87 s, flusso verticale 7,00 s e ritorno verticale 5,68 s. Le cinque fattorizzazioni LU richiedono 13,88 s, già incluse nelle fasi precedenti. L'aggiornamento dei coefficienti termomeccanici costa 7,00 s inclusivi. Il carico numerico resta dominato da calcolo su array e fattorizzazione sparsa per processo. L'aggiunta di RAM o semplice aumento dei thread non risolve il numero di passi imposto dai guard.

Il kernel esteso nativo ha dato identità numerica su 42 combinazioni di blocchi reali e su replay completo a tre rami. Il tentativo di dispatch ibrido FP64/FP80 ha passato le soglie e prodotto identità numerica sul risultato half-step, ma ha richiesto 145.20 s contro 115.28 s del solver esteso, per le frequenti ripetizioni dopo il fallback. Rimane quindi una variante non adottata. Il riuso LU in R42 ha qualificato la parità numerica con un risparmio di circa 5%, insufﬁciente per risolvere la causa dominante da solo.

## Fix storage applicato e misurato

La politica Zstd1 con shuffle o XOR-shuffle ha preservato i byte di due checkpoint reali. Preparazione 45.169 → 34.580 s, riconciliazione 7.577 → 7.609 s. Packed 1,412,205,563 → 1,421,216,062 B (+0.638%). Il risparmio totale del writer è circa 20%. Il confronto codec su 48 blocchi effettivi mostra un risparmio del 62,5% dell'encoding e un incremento di dimensione inferiore allo 0,5%. Il costo di altre verifiche e copie resta distinto.

Il coupon MSRS Morton sulla nuova rappresentazione FP80 occupa 504.870.322 B aggregati per anchor e supera il replay del successore reale sui tre rami. I dati raw originali restano in custodia. Il risparmio storico R43-S non viene automaticamente attribuito al nuovo formato.

## Fix temporale P03/P09 ratificato

Alla pausa rimangono 439 crossing di edge sotto il riferimento SOURCE fino a 100 ka, pari a circa 26.54 h al costo mediano osservato, prima degli altri passi. Il nuovo contratto autorizza una finestra fino alla prima crossing di una coppia SOURCE esistente ancora da qualificare oppure al limite temporale ammesso di 1.000 anni. Le crossing successive della stessa coppia sono aggiornamenti analitici della sola eleggibilità cinematica e vengono preadjudicate con geometria, resistenza, fase e bilanci invariati, conservando clock esatto e bracket tra checkpoint. Nessuno split o cambio di legge viene simulato alla crossing. Un nuovo contatto o trigger fisico non qualificato riattiva il gate.

Le coppie 1:3 e 0:10 hanno superato il preflight su tutti i 160 edge. Restano 20 prime crossing di coppia. La prima finestra raggruppata termina a 27947.273865558931 anni e contiene 7 crossing, di cui la prima del pair 3:7. La riduzione delle scadenze obbligatorie è distinta dal timestep fisico, che resta derivato dal massimo errore whole/half, dal limite geometrico e dalle scadenze.

Il gate geometrico angolare R42 di 0,001 resta attivo. Alla pausa i tre rami sono a circa 0,000558–0,000600. L'orizzonte fino a 100 ka dipende anche dalla futura qualificazione della geometria di riferimento, dalla validità dei materiali, dallo stato del forcing e dal tempo residuo. In assenza di tali gate non è ammesso un ulteriore incremento.

## Provenienza e limiti

Il rapporto distingue i risultati calcolati dai target. R44 conserva la stessa storia sperimentale, il riferimento SOURCE e le tre traiettorie. Il driver è una forzante esterna condizionale e l'onset fisico resta UNKNOWN. CANON_R_G_SCOPE PASS, T0-R-D CLOSED_1_OF_8, WORLD_HISTORY/M01 = 0. Il modello per coppia è stato esplicitamente ratificato dall'autore dopo la pausa e sarà ammesso solo con whole/half, postflight e replay effettivi. Budget cumulativo precedente e diagnostico conservati.

Evidenze FAIR: profile_current_R44.json, profile_current_R42.json, codec_performance.json, fast_writer_coupon.json, hybrid_probe.json, paused_verification.json, pair_preflight.json, msrs_coupon.json, msrs_actual_replay.json.

## Risultato misurato dopo il fix e arresto finale

L'autore ha richiesto la conclusione della campagna. Il trial corrente ha completato regolarmente la riconciliazione e il processo si è arrestato prima del limite di risorse. L'ultimo stato reale è **33191.195442764991 anni**, checkpoint r6checkpoint_ad7337d039d61a10f3bf31901e5e0a091521454648da8a0d9a12d8d76eea80be. R44 ha avanzato 6067.790286457529 anni rispetto a R42. I 44 checkpoint temporali nuovi contengono 132 stati di ramo. Sono conservati otto trial rifiutati, 163 crossing di eleggibilità e sei coppie SOURCE qualificate.

| Misura | Per-edge alla pausa | Per-coppia dopo il fix |
|---|---:|---:|
| Anni simulati aggiuntivi | 758.047 | 5309.743 |
| Tempo cumulativo della fase (s) | 5955.908 | 4881.559 |
| Secondi per anno simulato | 7.856910 | 0.919359 |
| Mediana passo fisico (anni) | 25.311 | 288.247 |
| Checkpoint aggiunti | 25 | 19 |
| Crossing registrate nella fase | 24 | 139 |

Il fix ha prodotto un'accelerazione misurata di **8.546 volte** per anno fisico. Delle 139 nuove crossing, 135 sono state registrate analiticamente all'interno di un bracket temporale e quattro sono prime crossing di coppia localizzate. Il controllo indipendente del catalogo eventi e dei clock non materializzati è PASS. Nessun nuovo trial è stato rifiutato dopo la pausa.

Il costo cumulativo registrato è 11386.946 s, comprensivo del budget diagnostico prudenziale di 549.478 s. Restavano 3013.054 s rispetto al limite hard. Il motivo di arresto è la richiesta dell'autore. Il target 100 ka non è raggiunto.

L'ultimo stato conserva errore di massa massimo 2.132e-16, errore energetico cumulativo massimo 4.853e-11, margine minimo di fase 49.246837 K e deriva angolare massima 0.000713708 contro il limite 0,001. La rimozione delle crossing per-edge come scadenze obbligatorie non ha modificato le soglie. Il regime resta una storia condizionale sperimentale.

La cache di verifica da 6 GB ha conservato 405 hash di campo e 6.265.602.447 byte esatti, riducendo il tempo del coupon da 68,44 a 23,67 s. Il risultato accelera le interrogazioni e la verifica indipendente senza ridurre l'autorità dei dati.

La cache della vista storica immutabile ha restituito stati e provenance identici su cinque query reali, riducendo il tempo da 19,46 a 1,30 s (circa 15 volte). È utilizzata soltanto per la verifica di lettura, con invalidazione a ogni cambio di vista.
