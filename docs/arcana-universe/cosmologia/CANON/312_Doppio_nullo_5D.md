# 312 — Collasso doppio-nullo con centro regolare

**v0.3.77 · Candidata di ricerca.** Riprende 306–311. Unità e cutoff del 308. I campi evoluti sono Q=(x,φ,a), y=0 per simmetria delle equazioni di 307. Nessuna nuova interazione. U=2x²−2,5x⁴+x⁶+φ²+1,5a²+x²(φ²+a²)/4.

## Due vincoli analitici

1. A B=φ²+a² fissato, gli estremi non nulli in X=x² soddisfano $6X^2-10X+4+B/2=0$. Il discriminante è 4−12B. Per B<1/3 il minimo laterale è a $(10+\sqrt{4-12B})/12$, la barriera al segno meno. Si fondono a B=1/3. Per B superiore resta solo il minimo in x=0. È una proprietà istantanea a mediatori congelati, non una prova dinamica. Se x e la sua velocità sono ovunque nulli, la sola eccitazione classica dei mediatori lascia x=0. L'accoppiamento è moltiplicativo.
2. Dal vincolo nullo del 310 segue $\partial_v(e^{-2s}r_v)=-4re^{-2s}|Q_v|^2\le0$ e analogamente in u. Un'espansione già negativa non può diventare positiva **lungo lo stesso generatore regolare prima di una caustica**. I mediatori canonici aggiungono termini di focalizzazione. Questo non esclude un minimo lungo una brana temporale, un altro dominio o una differente geometria globale. Esclude l'inversione per semplice defocalizzazione di questi raggi nella teoria ridotta.

## Formulazione

Si pongono u=t−z, v=t+z, $ds^2=e^{2s}(-dt^2+dz^2)+r^2d\Omega_3^2$. Entrambe le famiglie nulle hanno pendenza ±1. Si evolvono dati di Cauchy, non due segmenti caratteristici come in 310. Il centro resta a z=0. Il solutore usa la massa sferica per eliminare la cancellazione singolare al centro. Con $E=U+e^{-2s}(|Q_t|^2+|Q_z|^2)/2$,

$$m_z=8r^3(E r_z-e^{-2s}r_t Q_t\cdot Q_z),\quad M=m/r^4,\quad M(0)=2E(0).$$

$$r_{tt}=r_{zz}+re^{2s}(8U-2M),\quad s_{tt}=s_{zz}+e^{2s}(3M-4U)-6(|Q_t|^2-|Q_z|^2),$$
$$Q_{tt}=Q_{zz}+3(r_zQ_z-r_tQ_t)/r-e^{2s}\nabla U.$$

All'asse r è dispari, s e Q pari. Il rapporto nell'ultima equazione diventa $Q_{zz}-s_tQ_t$. Si controllano $r_z e^{-s}=1$ al centro e $1+e^{-2s}(r_t^2-r_z^2)=Mr^2$ fuori asse. Per ciascun segno si calcola anche il residuo della somma di
$A=r_{tt}+r_{zz}\pm2r_{tz}$, $-B=-2(s_t\pm s_z)(r_t\pm r_z)$, $C=4r|Q_t\pm Q_z|^2$, diviso per $1+|A|+|B|+|C|$. Il residuo di massa è normalizzato con $1+|Mr^2|$. Le espansioni sono proporzionali a $3(r_t\pm r_z)/r$. Le colonne Probe si riferiscono a z=1 solo finché incluso, non a una traiettoria nulla.

## Dati e discretizzazione

Radice della massa positiva sulla sezione iniziale del 309. Si pone r=z, s=0, Q_t=P, r_t=−b, $s_t=b/r-4rE/b$ dalla curvatura estrinseca. Nel vuoto piatto si usa il limite nullo. Per il controllo espandente si invertono r_t e s_t con flusso iniziale netto nullo. Confrontare tempi propri centrali $\tau=\int e^{s(t,0)}dt$. Le sezioni successive differiscono da 309.

Differenze centrate, integrazione della massa con peso z³, RK4 con Δt=0,30 Δz. Dominio z≤6. Si usano diagnostiche per z<5,2−t. L'adattamento raddoppia la griglia intera mediante interpolazione cubica quando il gradiente spazio-temporale moltiplicato per Δz supera 0,012, il residuo di massa supera 0,001 oppure il centro di un impulso supera 0,8 con nucleo sotto 16 celle. Non è AMR locale a blocchi. Il secondo solutore limita il dominio a z+t<Z, usa estrapolazione cubica sul bordo nullo entrante e verifica la dipendenza da Z. Il taglio esclude la zona esterna, non ne simula la prosecuzione.

Per il metodo doppio-nullo in dimensioni superiori si veda [Sorkin e Oren](https://doi.org/10.1103/PhysRevD.71.124005). Riduzione con potenziale, dati e controlli sono specifici di ARCANA.
