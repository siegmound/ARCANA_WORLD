# 309 — Collasso sferico 5D | v0.3.76 CANDIDATE

## Sistema e dati

Si usa la direzione x del capitolo 307 con y=p=a=0. Le derivate trasverse del potenziale si annullano su tale piano. Si tratta di una restrizione della dinamica, senza prova di stabilità trasversa della parete. Restano le assunzioni 306 su Portal, stabilizzazione e materia. Nelle unità del benchmark L=1, κ₅²=12 e U=2x²−2,5x⁴+x⁶. Si intende il modello classico riscalabile del capitolo 308. Nessuna calibrazione fisica del cutoff.

Il calcolo principale usa sezioni spaziali piatte di Painlevé–Gullstrand per includere il centro e attraversare superfici marginali senza una coordinata statica singolare. Il capitolo 310 aggiunge un test doppio-nullo indipendente, con altri dati.

$$ds^2=-N^2dt^2+(dr+Nb\,dt)^2+r^2d\Omega_3^2,\quad b=\sqrt m/r,\quad P=x_t/N-bx_r,\quad D=x_r.$$

Qui b indica lo shift diviso per N e non la tensione di 304. Il ramo positivo descrive sezioni entranti. Con $E=(P^2+D^2)/2+U$ le equazioni di vincolo e di evoluzione sono

$$m_r=8r^3(E+bPD),\quad (\log N)_r=-4rPD/b,$$
$$x_t=N(P+bD),\quad P_t=r^{-3}\partial_r[r^3 N(D+bP)]-NU_x.$$

Si impongono m(0)=0, N(0)=1, parità regolare al centro, lapse costante nella cavità vuota. Il bordo a 6L resta a x=P=0. L'attività di x al penultimo nodo resta minore di 10⁻⁸. Le espansioni con normali n±eᵣ sono $3(\pm1-b)/r$. Un punto con b>1 è intrappolato. La scelta del ramo esclude una regione anti-intrappolata in questa carta. Nessuna conclusione negativa sul rimbalzo globale può dipendere solo da questa evoluzione.

- Impulsi senza seme. x=0, $P=A[1-((r-1.25)/w)^2]_+^5$. L'impulso contiene entrambe le direzioni di propagazione. Serie p con w=0,5 e A dal suffisso diviso 100. Serie b con w=0,75. Per thin e wide A=0,30, w=0,35 e 0,75 rispettivamente.
- Pareti spesse. $x=1-10z^3+15z^4-6z^5$ con $z=\mathrm{clip}((r-R)/w+1/2,0,1)$. R,w valgono (1,3; 0,8) per s0, sm e sp, (1,2; 0,6) per st e (1,4; 1,0) per sw. P inizialmente nullo salvo sm e sp, dove si usa lo stesso impulso centrato su R con A=−0,03 e +0,03. Tutte le pareti sono già in dati con superfici intrappolate e ramo contraente. Le perturbazioni cambiano anche la massa totale.

## Diagnostica e limite di massa

Il raggio diagnostico è l'ultimo nodo connesso al centro con $|x|\ge\sqrt{2/3}$ e $(P^2+D^2)/2\le0.05$ lungo tutto il segmento. La tolleranza è il 10% della densità di falso vuoto. Questo filtro, dipendente dalla sezione, è permissivo perché non impone prossimità esatta al minimo. Un singolo nodo non indica estensione risolta. La scala di confronto $R_*=1/\sqrt{1.25}$ segue dal caso bL=0,5 di 307. Non è una legge universale o una brana simulata.

Nel nucleo non intrappolato $E+bPD=U+[(P+bD)^2+(1-b^2)D^2]/2\ge1/2$. Integrando risulta $m(R)\ge R^4$. Se l'esterno è non intrappolato fino al bordo, m è non decrescente. Se c'è una superficie marginale più esterna con r≥R, da lì m cresce verso il bordo a partire da r². Per R=R*<1, in entrambi i casi serve almeno **m al bordo ≥0,64**. Se una parte del nucleo è già intrappolata, l'integrazione interna richiede un altro controllo. Il limite è necessario per un intero nucleo non intrappolato di riferimento. La massa è il parametro geometrico 5D, in unità L².

## Metodo

pg.cpp integra i vincoli a ogni stadio RK4 con quadratura a punto medio e peso radiale di guscio. Il valore intermedio di m è ottenuto risolvendo la quadratica per la radice positiva. La divergenza è a flussi sulle facce con volume esatto. Passo ≤0,25 Δr/max[N(1+b)]. Campioni ogni 0,01 e all'arresto. peakX e peakCore registrano massimi a ogni passo completo. RicciAbs usa il valore assoluto della traccia $12(D^2-P^2)+40U$, insufficiente a escludere singolarità di Weyl. fluxPlus e fluxMinus sono massimi di $(P\pm D)^2$. balance confronta la differenza temporale all'indietro di m con $8r^3 N(P+bD)(D+bP)$ in norma massima assoluta. Il controllo non equivale a una stima rigorosa dell'errore.

Riferimento per la scelta di coordinate e il caso senza potenziale: [Taves e Kunstatter](https://arxiv.org/abs/1105.0878). Il termine di potenziale e i dati sono quelli della presente candidata.
