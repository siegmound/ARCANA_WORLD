# 345 — Bilancio della focalizzazione e deformazione

Si prosegue il trasporto geodetico del 342. Il tempo proprio è integrato lungo ogni traiettoria. Con U velocità della geodetica e k=0,01, le quantità cumulative sono

    K = ∫ k Σ(UQ)² dτ          P = ∫ (2k/3)V dτ
    F = K − P                 S = ∫ σᵢⱼσⁱʲ dτ
    D = ∫ θ²/4 dτ             θ = −F − S − D.

Qui K è un contributo cinetico integrato e non il Kretschmann. L'identità usa θ iniziale nulla, vorticità nulla e nessuna caustica nel tratto considerato. La parte meridiana del tensore di deformazione si calcola da B=G⁻¹G′/2, con G del 342. Le due direzioni angolari hanno tasso h=R′/R. Allora θ=tr B+2h e σ²=tr(B²)+2h²−θ²/4. Derivate da spline in τ e integrali di Simpson. Il residuo assoluto finale di θ+F+S+D è inferiore a 0,00052. I dati originari di metrica e campi sono condivisi fra le diagnostiche.

| Mediane finali | 84 a t=1,25 | 639 a t=1,40 |
|---|---:|---:|
| K | 0,2920 | 0,0978 |
| P | 0,0884 | 0,0380 |
| F | 0,2035 | 0,0600 |
| S | 0,5882 | 0,4116 |
| D | 0,0371 | 0,0131 |
| θ | −0,8294 | −0,4845 |

Le mediane si calcolano separatamente. La somma non è tenuta a coincidere esattamente. La mediana di S/(−θ) è circa 71% e 84% nei due gruppi. Il termine di taglio domina il bilancio osservato. Non segue che eliminarlo artificialmente produrrebbe un rimbalzo, perché F resta positivo.

Nel primo gruppo Ric(U,U) è negativo in 72 casi su 84 alla fine. F finale varia da 0,1123 a 0,2618 e J₄ da 0,6806 a 0,7893. Nel secondo gruppo tutti i 639 hanno Ric(U,U)<0 a t=0,95 e nessuno a 1,40. F finale varia da 0,0263 a 0,1271 e J₄ da 0,7187 a 0,9277. F è positivo a tutti i campioni dopo il lancio. Nessun aumento fra uscite successive per J₃ o J₄. Il segno istantaneo di Ricci non è il segno dell'espansione.

## Geometria tridimensionale

Agli ultimi campioni i quattro autovalori di espansione hanno segni (+,−,−,−). Si usano tre diagnostiche diverse.

1. J₃ del 342 segue tre direzioni inizialmente ordinarie. La sua derivata logaritmica resta negativa ai due estremi finali considerati.
2. Il sottospazio istantaneo ortogonale alla proiezione della coordinata compatta nello spazio di riposo ha tasso θ−B(e_u,e_u), con e_u unitario e B ora inteso come tensore completo. La preimmagine di e_u nel piano delle etichette è proporzionale a (∂r/∂u₀,−∂r/∂r₀). La stima utilizza differenze sulle etichette. Massimi finali −0,912 e −0,261. Questa è una proiezione locale dipendente dalla scelta della direzione compatta.
3. Il massimo tasso istantaneo su tutti i tre-piani è θ−λ_min. Infatti si sottrae il tasso lungo la normale unitaria al piano e il minimo quoziente di Rayleigh è λ_min. Nessun valore positivo nel primo gruppo. Nel secondo 130 su 639 sono positivi su entrambe le metriche, fino a +0,04370. È un limite superiore ottimizzato a posteriori. Non identifica uno spazio fisico integrabile, persistente o omogeneo. Un solo autovalore positivo esclude tre direzioni principali simultaneamente espansive della congruenza, ma non una crescita di volume molto anisotropa su un piano particolare.

Nel grafico le bande indicano minimi e massimi, le linee le mediane delle 84 traiettorie e il tratteggio il tempo di riferimento del 342. L'ultimo pannello usa il secondo gruppo.
