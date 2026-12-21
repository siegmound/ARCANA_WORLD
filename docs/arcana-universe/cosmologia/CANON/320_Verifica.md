# 320 — Collasso a massa e flusso iniziali confrontabili

**v0.3.79 · CANDIDATE. Stabilizzazione non dimostrata.** Leggere 318 per l'azione indotta e 319 per il limite statico. Nessun campo o termine aggiunto. 00–317 invariati. Nessuna autorizzazione di universo discendente o modifica a WorldSim.

## Protocollo

Si riprende il solutore doppio nullo di 312 e 316. Il test statico di 319 è separato. All'istante iniziale r=z, Z=1,30. La parete ha x=1−10u³+15u⁴−6u⁵ con u limitato a [0,1] e u=1/2+(z−1,3)/w nel tratto interno. P=−v x_z. Si impongono uguali m(Z) dal vincolo iniziale e J=−∫₀^Z r³ P x_z dr con estremo superiore Z. J misura il flusso radiale integrato sul volume iniziale per angolo solido, non la luminosità alla superficie né una carica conservata. v è un coefficiente dei dati iniziali. Si fissa v(w) tramite J e si cerca la radice della differenza di massa con Brent su intervalli di passo 0,005. Il codice C++ controlla indipendentemente la massa discreta del calcolo Python.

Due bersagli da w=0,8 e v=0,95, γ di riferimento 1 e 8, sette γ di prova, due risoluzioni. A 640 i bersagli hanno J=1,486077 e masse rispettivamente 1,876848 e 2,581350. Il confronto del 316 cambiava quindi anche la massa di circa il 37,5% al bordo. Per il bersaglio leggero nessuna radice rilevata a γ=1,5, 2, 4, 8 nell'intervallo scelto. A γ=8 lo scarto minimo stimato è +0,68895. Non è una prova per altre forme della parete.

## Risultati

40 integrazioni su 20 configurazioni con raccordo. In 26 si misura la prima perdita, 12 partono già sotto soglia e 2 sono troncate dal bordo. Altre 8 combinazioni di bersaglio, γ e risoluzione non hanno una radice rilevata e non sono state evolute. Gli indici 0 e 1 ordinano le radici per larghezza. Un campo vuoto tBelow non indica stabilità.

| Bersaglio | γ | w a 640 | v a 640 | R iniziale / L | prima perdita 320 | prima perdita 640 |
|---|---|---|---|---|---|---|
|1|1|0,80000|0,95000|0,96719|0,15754|0,15714|
|1|1|0,83594|1,00273|0,95313|incerta|incerta|
|8|1|0,48644|0,52880|1,09063|0,10913|0,10913|
|8|8|0,69078|0,79549|1,01094|0,12249|0,12249|
|8|8|0,80000|0,95000|0,96719|0,17422|0,17422|

Per γ=8 a parità di m(Z) e J il secondo profilo perde la soglia circa il 42% più tardi del primo pur partendo da un raggio inferiore. La distribuzione locale di energia e momento resta diversa. Questo impedisce di attribuire il ritardo al solo γ. I tempi sono primi campioni, con gli estremi precedenti disponibili in matched.csv. Non sono vite medie né tempi di distruzione.

Per il caso incerto il bordo raggiunge la regione misurata. Dopo il test principale sono state aggiunte otto prosecuzioni esplorative a Z=1,4 e 1,5 dei due profili a γ=1 con bersaglio 1. L'uguaglianza dei dati integrati è riferita ancora a 1,30. Il limite di energia numerica di 314 arresta la verifica, ultimo campione ammesso τ=0,05384. Nessuna soglia è stata allentata.

## Decisione

Non selezionare γ sulla base di questa scansione. Nessun test dimostra stabilità globale, controllo della mass inflation o separazione dal cutoff. Il ramo statico radiale minimale è escluso per il profilo completo di 304. Il ramo dinamico rimane aperto. Priorità successiva alla dinamica dei modi trasversi già esistenti, con perturbazioni e bilancio di energia espliciti, e alla derivazione dei dati al bordo in χ. Prima di introdurre accoppiamenti verificare se lo stress ottenuto cambia davvero la differenza tra componente temporale e angolare. Il criterio statico di 319 non basta per decidere il collasso dinamico.
