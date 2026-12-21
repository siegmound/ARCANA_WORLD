# 352 — Stress del bulk, limite di strato e decisione

## Tensore locale

Dai campi Q del 333, firma −++++, si ha T_AB=∂_A Q·∂_B Q−g_AB[(∇Q)²/2+V]. Nel riferimento ortonormale W, N, L e due direzioni angolari del 348, W è l'osservatore tangente, N la normale e L la tangente meridiana spaziale. Gli scalari non dipendono dagli angoli. Posti A=|WQ|², B=|LQ|², C=|NQ|²,

    ρ=(A+B+C)/2+V
    pΩ=A−ρ         pL=pΩ+B        pN=pΩ+C
    T_WN=WQ·NQ     T_WL=WQ·LQ     T_LN=LQ·NQ.

V include la costante del candidato B secondo la convenzione del 333. Una costante isotropa si cancella in ρ+pΩ e pL−pΩ ma cambia i rapporti normalizzati a ρ. Una sorgente tangente di pura tensione richiederebbe ρ+pΩ=pL−pΩ=T_WL=0. L'assenza di scambio normale sarebbe una condizione ulteriore. Le identità mostrano come i gradienti tangenti impediscano l'uguaglianza esatta. Il tensore proiettato è ancora una densità 5D. Non è automaticamente lo stress superficiale 4D.

| Eventi espansivi | Numero | mediana (ρ+pΩ)/ρ | mediana (pL−pΩ)/ρ | mediana abs(T_WN)/ρ |
|---|---:|---:|---:|---:|
| x | 24 | 94,995% | 10,167% | 70,471% |
| φ | 1239 | 1,783% | 2,602% | 1,798% |
| X | 98 | 76,653% | 0,507% | 80,893% |

I due scarti sono positivi in tutti gli eventi. Le mediane non descrivono ogni punto. Su φ il 90° percentile del primo scarto è circa 10,69%. Il campo φ è costante lungo W e L sul proprio livello, quindi gli altri campi contribuiscono agli scarti. Gli stress calcolati erano già sorgenti della geometria del candidato. Aggiungerli di nuovo come tensione produrrebbe un doppio conteggio.

## Strato sul piano di riflessione

A r=0,8, 1,0, 1,2 e 1,3 e sette tempi si integrano le densità locali lungo il cerchio a r,t fissati con misura √g_uu du per |u|<δ. Si usano 20 nodi di Gauss–Legendre. I riferimenti locali sono adattati ai livelli u costante. È una prova di scalamento, non una sottrazione covariante del fondo né un'integrazione in coordinate gaussiane normali. L'intervallo in u non definisce la larghezza fisica della materia.

Per t=0,80 e r=1,00 si ottiene

| δ | Spessore proprio sul cerchio | Integrale di ρ |
|---|---:|---:|
| 0,120 | 0,38711 | 8,1892 |
| 0,060 | 0,19368 | 4,1239 |
| 0,030 | 0,09686 | 2,0657 |
| 0,015 | 0,04843 | 1,0333 |

Su tutti i 28 casi il rapporto fra gli ultimi due integrali è fra 0,50000 e 0,50034. Per densità regolare limitata l'integrale tende a zero con lo spessore. La quadratura di una soluzione liscia non può individuare una delta non inclusa nel modello, e restringere l'intervallo non equivale ad evolvere una famiglia di pareti sempre più sottili. Resta possibile una struttura estesa con energia in eccesso finita da misurare su una larghezza determinata dalla fisica. Sul piano esatto la simmetria impone flusso normale nullo. Non implica stabilità del confinamento.

## Verdetto

**CANDIDATE. Nessuna nuova brana materiale derivata, nessuna retroazione materiale calcolabile in modo univoco.** La parte tangente del tensore profondo è vicina alla forma di pura tensione in una parte del campione di φ, ma non ne soddisfa esattamente le condizioni. Il moto delle superfici provate non è sostenuto da una risposta universale del solo valore di φ. La crescita di volume del 347 resta un risultato di geometria e sonde. Non prova che vi sia materia autonoma su un nuovo ramo cosmologico.

Prima di introdurre ulteriori dinamiche è possibile verificare l'esistenza di una superficie fisica definita da un eccesso localizzato di energia, con un riferimento esplicito, analizzando come variano le pressioni attraverso lo strato e se il flusso ne consenta la persistenza. Senza una legge per w_M questa verifica riguarderebbe ancora il settore profondo. Nessuna modifica alle leggi SEALED o a WorldSim.
