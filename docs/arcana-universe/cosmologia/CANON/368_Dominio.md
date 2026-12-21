# 368 · Raffinamento bidirezionale e dominio causale del centro

v0.3.96 · CANDIDATE. Stesso ramo radiale B del 362, stessa parete preesistente, potenziale e dati fisici invariati. Tutti i valori sono nelle unità adimensionali del modello. Il calcolo centrale a ε = 0,60 e quello periferico a ε = 0,20 sono repliche distinte. Non sono stati incollati domini di due simulazioni per costruire un universo.

## Scambio fra livelli

Partiamo dallo stato armonico della v0.3.94 al primo campione K > 500, t = 0,70. Il passo fine è dimezzato. Per ciascun intervallo 0,05 il livello grosso produce un predittore. Le condizioni per i quattro strati esterni fini provengono da spline spaziali di grado cinque e da interpolazione cubica di Hermite nel tempo, con derivate temporali coerenti. La griglia fine avanza con il proprio passo RK4. A sincronizzazione avvenuta le 22 componenti vengono trasferite al livello grosso. In u i punti coincidono, in r si interpola a metà passo con pesi (3,−25,150,150,−25,3)/256 e parità al centro. La correzione sfuma su quattro celle verso l'esterno. Il successivo predittore parte dai dati corretti. È un accoppiamento di campi a differenze finite e non garantisce conservazione esatta dei flussi.

Sulle facce fini con velocità normali v₋ < 0 < v₊, v± = −βⁿ ± α√γⁿⁿ, si penalizza lo scarto della combinazione entrante ∂t q + v₊ ∂n q rispetto al predittore. Si aggiunge all'accelerazione −0,4 |v₋|/Δn per tale scarto. È un controllo della parte principale normale. Restano gli strati interpolati, le derivate tangenziali e il bordo esterno originale. Non si tratta di un bordo esatto privo di riflessioni o di una prova di preservazione dei vincoli. Il parametro numerico non entra nell'azione.

| Griglia | Semilarghezza | Controllo caratteristico | Ritorno dati | Ultimo t interno | K centrale |
|---|---:|---|---|---:|---:|
| 192 → 384 | 0,20 | No | No | 1,30 | 41 533 |
| 192 → 384 | 0,20 | No | Sì | 1,30 | 41 533 |
| 192 → 384 | 0,20 | Sì | Sì | 1,30 | 41 533 |
| 192 → 384 | 0,26 | Sì | Sì | 1,30 | 41 533 |
| 256 → 512 | 0,20 | Sì | Sì | 1,35 | 60 628 |

Il massimo dei residui interni del 366 entro ρ < 0,10 è 0,007006 a 1,35 e 0,01658 a 1,40 per la griglia più fine. Il secondo campione è escluso. Il taglio 0,01 non è una costante fisica. La finestra interna finisce allo stesso tempo proprio della v0.3.95, τ ≈ 0,651352. Il limite ampio di riferimento rimane 0,606827. Le correzioni all'interfaccia aumentano tardi. La colonna correction è il massimo assoluto dell'incremento proposto su componenti eterogenee, anche nel controllo senza ritorno. Non va interpretata come errore relativo di K.

## Quali segnali possono arrivare al centro

Con ρ = √(r²+u²) nella carta centrata e nᵢ = ∂ᵢρ, la massima velocità coordinata verso l'interno è βⁱ nᵢ + α√(γⁱʲnᵢnⱼ). Nella palla ρ < 0,15, da 0,70 a 1,35, il massimo campionato è inferiore a 0,11. Mantenendo questo limite tra i campioni, un segnale percorrerebbe al massimo 0,0715 nell'ultima parte del tragitto. Non coprirebbe i 0,15 necessari neppure se partisse dalla superficie interna all'attivazione.

Questo spiega la scarsa sensibilità del centro allo scambio tardivo. È un limite condizionale sui segnali fisici, non una certificazione continua o del dominio numerico. Interpolazione, stencil, errori preesistenti e gauge possono trasmettere errori diversi da un segnale luminoso. Nessuna conclusione di disconnessione permanente. Il passo successivo utile è anticipare il raffinamento ai dati iniziali e controllare il dominio di dipendenza allargato.
