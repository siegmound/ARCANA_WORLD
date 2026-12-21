# 316 — Calibrazione vincolata e collasso

## Un grado di libertà, due effetti distinti

Si usa il taglio y=φ=a=0 dei capitoli 16, 24 e 307. X=x². Imporre U(1)=1/2 e U_X(1)=0 nella famiglia αX−βX²+γX³ dà
$$α=1+γ,\quad β=1/2+2γ,\quad U_γ=U_1+(γ-1)X(1-X)^2.$$
Per γ>1/2 valgono 3αγ<β²<4αγ e il minimo a x=1 ha m²=8γ−4. La barriera è a X_b=(1+γ)/(3γ), con eccesso ΔU=(2γ−1)³/(54γ²). Il centro esatto mantiene la stessa curvatura. Anche il vuoto esterno resta a zero. La parete invece attraversa 0<X<1, dunque a dati scalari fissi cresce la sua energia potenziale al crescere di γ. A x=0 cambia anche la massa quadrata 2(1+γ). Aumentare γ può ostacolare l'ingresso nella fase che si vuole proteggere.

La scelta dei due vincoli conserva il riferimento del 307. Non è una misura sperimentale di γ. Da una misura indipendente della massa radiale nelle stesse unità seguirebbe γ=(m²+4)/8. Nessun valore è fissato dal tempo di sopravvivenza desiderato.

## Risultati

Protocollo e script sono in EVIDENCE/BHC78. Equazioni, unità e diagnostica in 308 e 312–314. 70 integrazioni su griglie fisse, dieci per valore. Le colonne seed e flow riportano il primo campione di tempo proprio centrale sotto R*=0,894427 L con bordo oltre 0,90 L. Per wide si mostra il massimo centrale assoluto e il massimo raggio connesso in unità L. Non si interpreta una singola cella come struttura risolta.

| γ | m² | seed 320 | flow 640 | wide 640 picco | wide 640 raggio |
|---:|---:|---:|---:|---:|---:|
|0,625|1|0,04939|0,15272|0,92182|0|
|0,75|2|0,04939|0,15272|1,09523|0,000460|
|1|4|0,04939|0,15714|0,84913|0,001906|
|1,5|8|0,04939|0,15714|0,63606|0|
|2|12|0,04939|0,16153|0,51884|0|
|4|28|0,04939|0,16551|0,29140|0|
|8|60|0,05384|0,17422|0,48959|0|

Gli impulsi wide e b50 partono con x nullo e velocità non nulla. Entro ciascuna famiglia la massa iniziale è comune ai sette γ. Nessuno forma il nucleo richiesto nella finestra accettata. In b50 a 320 tutti i raggi massimi sono nulli. Il picco superiore a uno per wide a γ=0,75 mostra perché il solo valore centrale darebbe una risposta ingannevole.

Per flow, P=−0,95 x_z, Z=1,30. A 640 i campioni ai lati della perdita sono [0,15272, 0,15714] per γ=1 e [0,16987, 0,17422] per γ=8. Il confronto dei secondi estremi dà +10,9% circa. A 320 risultano 0,15754 e 0,17422. La tendenza fra questi estremi è riprodotta, non si risolvono tutte le differenze adiacenti. Le soglie propria e comune danno gli stessi tempi di perdita a 640. I semi hanno massa iniziale potenzialmente diversa. Il vantaggio non è attribuibile alla sola rigidità. A 160 i casi senza perdita misurabile prima dell'arresto rimangono inconclusivi.

Per seed e flow la prima perdita non implica distruzione irreversibile. Per flow a 640 il tempo accettato termina a 0,19680, insufficiente per verificare una successiva ripresa persistente. Non si è raggiunto il filtro di una unità continua. Nessuna estrapolazione tardiva.

## Integrità numerica

Dieci confronti γ=1 con il 314 su x, τ, core, maxX e residui di massa e nulli superano la tolleranza assoluta e relativa 10⁻⁸. Nella prima esecuzione seed a 160 per γ=2 e 4 ha avuto un errore numerico dopo il prefisso ammesso. Si è anticipato lo stop al campione già escluso per residuo di massa o nullo ≥0,01. Ripetendo le 70 integrazioni sono cambiati soltanto quei due codici di uscita. Le righe terminali fuori tolleranza restano escluse. In summary.csv −1 significa perdita non osservata e 0 all'inizio degli impulsi indica assenza iniziale. peakCore include passi intermedi, sampledPeakNative solo campioni registrati.
