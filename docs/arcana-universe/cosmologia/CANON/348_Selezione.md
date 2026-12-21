# 348 — Selezione delle dimensioni e superfici mobili

Le funzioni selezionate prima della misura sono indicate in protocol.md. Nessun livello viene regolato per ottenere crescita. Una superficie f=costante ha normale df e soddisfa localmente l'integrabilità per costruzione laddove df è non nullo. Non è garantita una singola superficie globale regolare, in particolare per la fase di x+iy.

Con n normale futura alle fette armoniche, m=Df/|Df| normale spaziale e s versore meridiano ortogonale a m, poniamo

    v = −n(f)/|Df|       W = (n+v m)/√(1−v²)
    h_AB = g_AB − N_A N_B,    N = ∇f/√(∇f·∇f).

La superficie è temporale solo se ∇f·∇f>0. W è un osservatore tangente ricavato dalla proiezione della normale armonica, non una corrente materiale derivata dal canon. Con P tensore di espansione della fetta armonica, R raggio areale e Γ=1/√(1−v²),

    H_l = Γ[P(s,s)+v Hess_spaziale(f)(s,s)/|Df|]
    H_Ω = Γ[n(ln R)+v m(ln R)]
    θ₃ = H_l + 2H_Ω.

Si ricostruiscono le derivate spaziali con spline di grado cinque. Per X si usa dX/2, per la fase la forma x dy−y dx fuori dagli zeri. Il fattore positivo di normalizzazione si cancella nelle proiezioni. Nell'archivio norm2 e grad sono relativi alle forme usate, non sempre al differenziale normalizzato. Le superfici quasi nulle sono sensibili al moto dell'osservatore. Non si usano tassi estremi per selezionare un esito.

## Zeri e livelli generici

Si cercano cambi di segno radiali di x,y,φ fra r=0,18 e 1,35 su linee u a passo 0,025 da 0 a 1,35. Si esclude la linea y=0 identica per riflessione e si applicano i limiti periferici del 344. Sono 281 rilevazioni di x=0 e 358 di y=0 fuori dal piano fisso, ripetute su tempi e posizioni diversi. Il massimo di ∇f·∇f è circa −0,000594. Tutti gli zeri rilevati sono di tipo spazio. Nessun cambio di segno radiale di φ. La scansione non intercetta necessariamente contatti tangenziali, radici doppie o componenti fuori dal dominio.

Sulle 639 etichette esterne del 345, al tempo finale, solo i livelli di x e X mostrano ancora traccia positiva rispettivamente in 51 e 1 casi. Nessuno dei cinque selettori dà tre direzioni simultaneamente espansive a quel tempo. Anche fra i 130 punti con massimo tridimensionale positivo della v0.3.88 il conteggio è zero. I tassi su livelli mobili e quelli su piani nella congruenza precedente si riferiscono a moti diversi.

## Persistenza sullo stesso livello

Per ogni evento con H_l e H_Ω entrambi positivi si integra la curva tangente al livello con dxⁱ/dt=−βⁱ+α v mⁱ e dτ/dt=α/Γ. Interpolazione temporale Hermite, RK4 con due e quattro sottopassi per uscita. Si verificano sia l'arresto della crescita simultanea sia quello della sola traccia positiva, partendo dagli stessi eventi. I confronti fra griglie e passi coincidono per l'indice dell'ultima uscita positiva e per il tipo di arresto. Lo scarto massimo del valore del livello nel controllo a quattro sottopassi è inferiore a 8×10⁻⁹.

| Livello | Eventi di avvio | Ancora tre tassi positivi all'uscita successiva | Massimo intervallo proprio fra avvio e ultima uscita con tre tassi positivi |
|---|---:|---:|---:|
| x | 24 | 0 | 0 |
| y | 0 | 0 | — |
| φ | 1239 | 712 | 0,10908 |
| X | 98 | 18 | 0,02818 |
| Fase | 0 | 0 | — |

I 1361 avvii non sono 1361 oggetti indipendenti. Possono appartenere allo stesso livello o allo stesso episodio. Dei 24 avvii di x, 7 perdono il carattere temporale prima del controllo successivo e 17 perdono almeno un tasso positivo. Tutti gli avvii su φ e X perdono la crescita simultanea. Anche consentendo una sola traccia positiva, nessuna di queste continuazioni arriva al termine della finestra. Si rilevano i segni ogni 0,05 in tempo armonico. Le durate tabulate non misurano l'istante esatto del cambio di segno, né escludono una riattivazione successiva. Le curve non sono seguite oltre il primo arresto. I livelli con sola traccia positiva fin dall'avvio non sono stati tracciati separatamente. La componente logVestimate usa trapezi fra campioni accettati ed è fragile vicino al limite nullo.
