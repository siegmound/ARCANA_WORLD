# 369 · Superfici chiuse e caduta libera periferica

## Una famiglia diversa dal cap. 360

Il 360 ha studiato S² × S¹ a r costante o deformato con avvolgimento del cerchio. Qui poniamo r = ρ sin χ, u = ρ cos χ con 0 ≤ χ ≤ π. La S² angolare collassa regolarmente ai due poli r = 0. Si ottiene una S³ che racchiude il centro senza avvolgere il cerchio compatto. Il periodo supera il doppio del diametro massimo considerato. Le due famiglie possono avere segni diversi nello stesso spazio-tempo. Riferimento geometrico generale [Senovilla, Trapped surfaces, horizons and exact solutions in higher dimensions](https://arxiv.org/abs/hep-th/0204005).

Definiamo f = (r²+u²)/2, s = ∇f/|∇f| sulla fetta, ℓ tangente spaziale unitaria al meridiano e R raggio della S². Con la convenzione di segno del cap. 360,

    T = 2 n(ln R) + P(ℓ,ℓ)
    J = 2 s(ln R) + Hess f(ℓ,ℓ)/|∇f|
    θ± = T ± J.

Usiamo 30 raggi tra 0,76 e 1,05, 29 tempi armonici da 0 a 1,40 e 401 angoli compresi i poli, trattati per parità. Si calcolano prima le espansioni sui nodi e poi le si interpola. I test sono max su angoli e segni < 0 per intrappolamento futuro, min > 0 per anti-intrappolamento. Non basta la media. È una verifica discreta, non una certificazione fra i nodi.

| Prova | Risultato |
|---|---|
| Superfici intrappolate nei campioni | 597 su 870 |
| Superfici anti-intrappolate | 0 su 870 |
| Primo tempo con un segnale di intrappolamento | 0,20, cinque raggi |
| Tutti i 30 raggi intrappolati | Da 0,90 a 1,40 |
| Massimo scarto del criterio fra N 320 e 256 | inferiore a 1,5×10⁻⁵ |
| Minimo valore assoluto del criterio a 320 | circa 9,26×10⁻⁵ |

Il conteggio si ripete a 256, con il bordo esteso a 256 e a 320. I residui periferici del 344 per ρ ≥ 0,75 nella finestra sono sotto 0,00065. Il risultato è locale. Il centro non è certificato per l'intera evoluzione periferica.

Controllo indipendente della formula sulle stesse metriche. Per tre raggi, quattro tempi e due direzioni, cross.py varia la superficie con velocità −β ± αs e stima la derivata del logaritmo dell'area 4π∫R²√g(∂χ,∂χ)dχ. La metrica è variata al primo ordine con le velocità salvate. I segni concordano dove uniformi, dimezzando l'incremento da 10⁻⁴ a 5×10⁻⁵. A t = 1,30 e ρ = 0,90 i tassi integrati sono circa −0,382 e −1,704.

A t = 1,40 e ρ = 1,05 il massimo della velocità coordinata uscente è ancora +0,051, ma entrambe le espansioni sono negative. La contrazione dell'area include l'evoluzione della metrica. Il cambio di segno delle velocità coordinate non localizza un orizzonte degli eventi.

## Traiettorie non centrali

Per ciascuna delle tre griglie evolviamo 40 × 40 osservatori inizialmente normali alla fetta, sul quadrato di etichette da 0,48 a 1,32, con il metodo di BHC88/flow.py. Le coordinate iniziali sono ai centri delle celle. V₃ è il determinante volumetrico della direzione di etichetta radiale e della S² nel riferimento locale di riposo. V₄ include anche la variazione della coordinata extra. Non sono volumi di una brana materiale identificata.

Su tutte le griglie manteniamo la stessa intersezione di 1 162 etichette che restano a ρ > 0,75, con coordinate sotto 1,38 e Jacobiano positivo. Le altre 438 non partecipano al verdetto. A ogni intervallo campionato entrambi i volumi relativi diminuiscono per ogni traiettoria selezionata. A 320 le frazioni finali di V₃ sono 0,551 / 0,831 / 0,980 per minimo, mediana e massimo. Per V₄ sono 0,719 / 0,834 / 0,941. I tempi propri finali variano da 1,262 a 1,372. L'assenza di un aumento fra i campioni non esclude un'inversione molto breve. La selezione per permanenza nella regione valida non definisce una probabilità cosmologica.
