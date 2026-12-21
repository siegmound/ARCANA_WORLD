# 363 · Caustiche angolari e prosecuzione dei raggi

## Metodo

Il piano u = 0 è fisso per la riflessione della geometria radiale di BHC88. Su un diametro cartesiano usiamo una coordinata con segno x, distinta dal campo omonimo. Il semiasse negativo è il lato opposto dello stesso centro. La simmetria impone la continuazione pari di T = g_tt, G = g_rr e A = g_ΩΩ/r² e dispari di b = g_tr. Questa scelta costituisce un'ipotesi di regolarità locale che controlliamo tramite parità, isotropia e curvatura. Non crea un secondo foglio dello spazio-tempo.

Con w = dx/dt e kᵗ = dt/dλ il raggio inizialmente entrante soddisfa

    w = (−b − √(b²−TG))/G
    d ln kᵗ/dt = −Γᵗ_tt − 2w Γᵗ_tx − w² Γᵗ_xx
    dλ/dt = 1/kᵗ.

Poniamo kᵗ(0) = 1 e λ(0) = 0. Usiamo spline di quinto grado su metrica e tempo, DOP853 e ricerca di eventi su x = 0. Il parametro affine è definito con la stessa normalizzazione per tutti i raggi. R = x√A è il raggio con segno. Il raggio areale fisico è |R|. Le due deviazioni angolari per rotazione della geodetica sono proporzionali a R. La loro area si annulla come R². Per dR/dλ finita e diversa da zero si ha un fuoco angolare con ripresa dell'area sul lato opposto. È una caustica della famiglia sferica considerata. Non si sta assumendo un punto coniugato a un'origine puntiforme iniziale né si è integrata l'intera matrice ottica 5D.

Per il quadro generale delle caustiche si veda [V. Perlick, Gravitational Lensing from a Spacetime Perspective](https://arxiv.org/abs/1010.3416). I numeri sono specifici del modello ARCANA.

## Dati a N = 320, ε = 0,60

| r iniziale | t al centro | λ al centro | dR/dλ | Controllo |
|---:|---:|---:|---:|---|
| 0,020 | 0,185184 | 0,177982 | −1,02406 | regione ampia |
| 0,040 | 0,397560 | 0,338620 | −1,10102 | regione ampia |
| 0,060 | 0,680357 | 0,468524 | −1,25482 | regione ampia |
| 0,070 | 0,877229 | 0,519051 | −1,38397 | regione ampia |
| 0,075 | 1,001010 | 0,540344 | −1,47188 | regione ampia |
| 0,080 | 1,151146 | 0,558873 | −1,58486 | solo interno, esplorativo |

Le quattro partenze 0,10 / 0,12 / 0,15 / 0,20 non arrivano all'origine entro t = 1,20. Non sono classificate come cattura o fuga. A N = 256 e 320 il massimo scarto sui sei tempi è 1,30×10⁻⁶ per arrotondamento superiore. A 192 il bordo esteso cambia i tempi di meno di 10⁻¹² e la prova a passo ridotto di meno di 2,5×10⁻⁷. Questi sono scarti fra esperimenti, non barre d'errore rigorose. Ripetendo il calcolo con metrica tagliata a 1,05, i primi cinque tempi cambiano di meno di 1,2×10⁻⁹. Il test limita il rischio che le spline incorporino dati tardivi di qualità inferiore.

## Interpretazione

L'attraversamento ricostruito è compatibile con un centro localmente regolare durante la contrazione. Non dimostra che la massima compressione sia stata raggiunta o superata. Una curva che attraversa l'origine spaziale prima del termine del collasso non prosegue automaticamente oltre il limite temporale della soluzione.
