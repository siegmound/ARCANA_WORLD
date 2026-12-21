# 338 — Verdetto dinamico

**CANDIDATE. La transizione 1→2 è riprodotta. Nessuna stabilizzazione osservata nel tratto risolto.** Il limite statico del 335 rimane valido nelle sue ipotesi. La dinamica dopo la finestra numerica resta aperta.

| Tempo proprio centrale | Kretschmann centrale | Massimo di abs(C²) | Marea centrale | Ric(n,n) al centro |
|---:|---:|---:|---:|---:|
| 0 | 39,07 | 6,08 | 1,45 | 5,79 |
| 0,4404 | 232,58 | 13,62 | 3,38 | 13,50 |
| 0,4652 | 316,88 | 15,72 | 3,94 | 15,76 |
| 0,5082 | 593,89 | 21,49 | 5,39 | 21,57 |
| 0,5727 | 2217,63 | 43,69 | 10,46 | 41,83 |
| 0,5852 | 3137,57 | 52,63 | 12,47 | 49,88 |

N=256, ε=0,55. La marea è il massimo dei moduli delle componenti principali R_ninj nelle direzioni ordinaria e compatta all'asse di simmetria, riferite alla normale unitaria. Per simmetria all'origine si annullano i termini misti. Il massimo di Weyl è spaziale e può trovarsi altrove. Le ricostruzioni usano le equazioni di campo, come nel 334.

Il controllo N=320 dà 3136,82 all'ultimo campione condiviso. A tempi armonici corrispondenti lo scarto relativo fra le due serie centrali di Kretschmann resta sotto 0,2% nel tratto comune. A t=1,00 la griglia concentrata ha GH=0,00998 e il controllo GH=0,01097. Il primo punto è indicato tratteggiato nel grafico e resta fuori dal verdetto. La crescita di un fattore circa 80 del Kretschmann dal dato iniziale non prova divergenza futura. Nessuna evidenza di un rimbalzo della curvatura o di un regime oscillatorio stabile. Non è stato eseguito un raccordo globale o un nuovo tracciamento di orizzonti in queste coordinate.

## Vincolo fisico indipendente

Per ogni vettore nullo ℓ, Ric(ℓ,ℓ)=k Σ(ℓ·∂Q)²≥0. Il potenziale sparisce dalla contrazione. Su una congruenza nulla ortogonale alla superficie intrappolata del 334, parametrizzata affinemente e prima delle caustiche, Raychaudhuri in 5D dà

    dΘ/dλ = −Θ²/3 − σ_ab σ^ab − Ric(ℓ,ℓ) ≤ −Θ²/3.

Se Θ₀<0 la stessa congruenza non può tornare espansiva in modo liscio prima del fuoco. Se prolungabile, raggiunge un punto focale entro 3/|Θ₀| di parametro affine. Il cambio di fase non inverte il segno della sorgente. Una caustica non implica di per sé curvatura infinita. Non abbiamo stabilito le ipotesi globali per concludere incompletezza geodetica. Riferimento per le condizioni globali in dimensione arbitraria, Galloway e Senovilla, https://arxiv.org/abs/1005.1249 .

## Decisione per il ramo

Mantenere la transizione come risultato numerico condizionato e non promuoverla a meccanismo stabilizzante. Per proseguire, misurare il flusso di stress-energia attraverso superfici di raggio areale fissato, evolvere con raffinamento locale durante i passi e controllo dei vincoli armonici, verificare una seconda posizione del bordo esterno e ricostruire le congruenze nulle. Nessuna modifica alle leggi SEALED o a WorldSim.
