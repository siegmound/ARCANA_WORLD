# 364 · Contrazione del nucleo e decisione

**CANDIDATE completato. Evidenza di caustiche angolari attraversabili nella finestra studiata. Non è stato osservato un universo figlio.**

## Finestra di validità

Con ε = 0,60 e N = 320 prendiamo 0,01 come soglia diagnostica sui residui del 362. Nella palla coordinata di raggio 0,30 l'ultimo campione sotto soglia è 1,05. A 1,10 il massimo è 0,02046. Con ε = 0,20 a pari N l'ultimo era 0,90. Nella palla 0,10 la soglia è rispettata fino a 1,25 e superata a 1,30. Limitiamo comunque le traiettorie a 1,20. Con soglia più severa 0,001 i tempi a ε = 0,60 diventano rispettivamente 0,90 e 1,10. Le finestre sono locali e non certificano la soluzione globale.

Le cinque evoluzioni lunghe si fermano dopo 28, 29, 30, 29, 30 uscite rispettivamente per 128, 192, 256, 192 con bordo esteso e 320. Il codice 3 segnala perdita del controllo di positività nello schema di evoluzione. Le ultime uscite non giustificano una diagnosi di divergenza fisica. La replica temporale breve termina regolarmente.

## Osservatori centrali

Per simmetria il centro fisso è una geodetica temporale. Usiamo dτ = α dt. La terna ordinaria e la direzione extra normalizzate sono parallele lungo questa linea per simmetria e parità. Integriamo le deviazioni geodetiche inizialmente unitarie e a riposo, in tempo proprio, con le maree dirette del 362.

    Jₓ″ = −tx Jₓ,    Jᵤ″ = −tu Jᵤ
    V₃/V₃(0) = Jₓ³,    Θ₃ = 3 Jₓ′/Jₓ
    V₄/V₄(0) = Jₓ³ Jᵤ.

È il volume infinitesimo di questa famiglia di osservatori. Non è il volume globale della brana né il fattore di scala del cerchio. Per il tempo proprio usiamo spline cubiche e per il sistema DOP853. Le serie Jacobi fino a 1,30 includono campioni esclusi dal verdetto.

| t | τ | K da Einstein | K diretto | V₃ relativo | Θ₃ |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 39,067 | 39,064 circa | 1 | 0 |
| 0,90 | 0,57269 | 2 217,93 | 2 217,96 | 0,36286 | −5,742 |
| 1,05 | 0,60683 | 6 421,29 | 6 421,38 | 0,28962 | −7,639 |
| 1,20 | 0,63229 | 19 546,10 | 19 546,70 | 0,23171 | −10,114 |

A 1,20 il massimo residuo interno è 0,00277 mentre per la regione ampia raggiunge 0,136. La riga è esplorativa. Fino a 1,20 lo scarto relativo massimo fra i due K al centro è inferiore a 5,5×10⁻⁵. Lo scarto relativo su Ric(n,n) è inferiore a 3,8×10⁻⁵. Lo scarto di isotropia è sotto 1,9×10⁻⁹. La crescita di K fra tempi diversi è reale nel modello risolto e non si spiega soltanto con la discesa del lapse. Non prova una divergenza in tempo proprio finito.

## Decisione e limite

Il fuoco dei raggi e il restringimento della materia di prova sono fenomeni distinti. Nel tratto controllato i raggi riprendono ad allontanarsi dopo il fuoco, mentre le tre separazioni temporali continuano a diminuire. Non c'è evidenza di rimbalzo, di estensione oltre una singolarità o di separazione causale globale. La parete del fondo radiale era già presente. Non è stata generata una storia continua dalla coppia del 357.

Il passo utile è un confronto a pari tempo proprio con una seconda scelta di coordinate e controllo dinamico della risoluzione nei punti in cui crescono i residui. La priorità è mantenere i vincoli nel dominio di dipendenza del centro e confrontare K, maree e volumi senza imporre un prolungamento o una soglia di curvatura fisica. Nessuna modifica alle leggi SEALED.
