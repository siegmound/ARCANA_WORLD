# 323 — Esito v0.3.80

**CANDIDATE. Nessuna stabilizzazione dimostrata nella famiglia esplorata.** La sesta dimensione è un controllo esterno. Nessun aggiornamento normativo di 00–320 o WorldSim. Nessun nuovo settore fondamentale.

## Criterio e dati

Come in 316, si segue la regione connessa al centro con r_z>0, |x|≥√(2/3) per i due γ scelti e (T+G)e^(−2s)/2≤0,05. Prima perdita significa primo campione con raggio sotto 0,894427 L e bordo oltre 0,90 L. coreX ripete il controllo contando solo il contributo di x all'energia cinetica e di gradiente. Entrambe sono convenzioni operative, non invarianti di curvatura. Non si azzera una serie troncata. Si applicano i limiti di 314 ai campioni, con registrazione ogni 0,001 di t. I confronti comuni a γ=1 e 8 con le serie 316 controllano tempo proprio, raggio, x e rProbe. La cadenza più fine cambia i primi campioni rispetto alla versione precedente. In particolare a 320, γ=8, 5D senza eccitazione si rileva un residuo nullo oltre soglia prima della perdita, non visibile a cadenza più rada.

96 integrazioni principali su due griglie, incluse 8 di controllo, 16 impulsi e 72 pareti iniziali. 114 verifiche successive comprendono 32 prove di fase, 18 prove a 960 e 64 variazioni del cono. Totale 210 integrazioni distinte, non modelli indipendenti. Il primo avvio tecnico del programma aveva indici degli argomenti errati ed è stato scartato prima dell'analisi. I dati inclusi derivano dall'eseguibile corretto. I controlli 5D/6D verificano il tempo proprio e il Ricci delle soluzioni esatte, i residui sono testati nel prefisso ammesso.

Per flow si parte dai dati di 320 con w=0,8 e v=0,95. Modalità j=0 riferimento, 1,2,3 momento uniforme lungo y,φ,a rispettivamente, 4 ripartizione in tre parti uguali in norma quadrata. A parità di A le direzioni 1–4 hanno E e J identici al tempo iniziale. Il riferimento ha energia inferiore di A²/2. Le direzioni singole non mostrano un vantaggio risolto rispetto alla ripartizione. Per pulse il profilo wide ha momento 0,30 volte il bump di 312 su x oppure metà di tale valore per ciascuno dei quattro campi. A energia iniziale identica nessuno dei 16 impulsi raggiunge R* nel tratto valido. A 640 il massimo raggio misurato fra questi impulsi è 0,00191 L, troppo piccolo per una struttura risolta.

## Confronto sulla stessa regione

Primo campione di perdita a Z=1,24, γ=1, griglia 640, tempi propri in unità L con c=1.

| D | riferimento | j=4 A=0,10 | j=4 A=0,25 | j=6 A=0,25 |
|---|---:|---:|---:|---:|
|5|0,15393|0,13193|0,05467|0,15158|
|6|0,14424|0,12161|0,04533|0,14150|

Il controllo a 960 usa Z=1,30 in 5D e Z=1,26 in 6D. Per γ=1 le prime tre colonne diventano 0,15379 / 0,13206 / 0,05467 e 0,14410 / 0,12133 / 0,04518. Per γ=8 diventano 0,17238 / 0,13452 / 0,05556 e 0,16392 / 0,12327 / 0,04518. Le differenze di poche unità sull'ultima cifra non sono significative. Questi tempi sono corti rispetto a un'oscillazione trasversa libera del centro. Nessuna serie dimostra persistenza per una unità.

Nel cono 6D originale Z=1,30 l'energia massima supera 100 presto. In 20 dei 36 casi flow manca una perdita osservabile. Si è quindi riutilizzata la parte interna degli stessi dati con Z=1,20, 1,24 e 1,26, senza spostare i limiti di affidabilità. Questi coni eliminano la porzione esterna critica e restringono il dominio osservabile. Non prolungano lo spazio-tempo esterno. I tempi riportati si riferiscono solo alla parte ancora misurabile. Il file phase.csv usa M13 come massa iniziale integrata a 1,30 anche se la parte evoluta è minore. Non è la massa al bordo di un cono ridotto. La colonna last include l'ultimo campione valido numericamente, tauEndVisible applica anche la condizione sul bordo.

## Controllo a uguale energia e flusso puntuali

Dato il profilo di partenza x=q, P_x=p, il caso 5 aggiunge P_y=Aq. Nel 6 si ruotano (x,y)=q(√(1−A²),A) e (P_x,P_y)=p(√(1−A²),A). L'energia anisotropa y²/2 nella seconda preparazione uguaglia il supplemento cinetico della prima. Gradiente quadratico, flusso e massa iniziale coincidono. La pressione e il valore iniziale di x possono differire. Il confronto non assegna al campo una carica conservata.

A 960 in 5D per γ=1, A=0,25, j=5 perde il criterio totale a 0,05644 e j=6 a 0,15158. Usando coreX i valori diventano 0,15138 e 0,15425. La distanza dipende quindi soprattutto dalla quota di energia cinetica ammessa. Anche nel caso j=4 a 0,25 la misura solo x dà 0,15218 rispetto a 0,05467. Il risultato non prova né distruzione né stabilizzazione. Restano da testare flussi uscenti localizzati, volume proprio, variazioni della soglia e serie sufficientemente lunghe per ricostruire più cicli e generatori nulli. La dinamica di una dimensione compatta e il raccordo con la brana restano aperti.
