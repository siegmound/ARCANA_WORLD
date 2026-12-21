# 360 · Espansioni nulle nella geometria radiale

## Due esperimenti distinti

Qui riutilizziamo gli stati armonici del cap. 344, con una parete già presente. Non sono l'evoluzione della coppia del 357. Il tempo armonico non è il tempo conforme del 359. Le convenzioni geometriche seguono la classificazione tramite le due espansioni di superfici di codimensione due. Per il contesto si veda [J. M. M. Senovilla, Trapped surfaces, horizons and exact solutions in higher dimensions](https://arxiv.org/abs/hep-th/0204005). Le formule di seguito sono specializzate alla metrica del candidato.

Usiamo normali future n ± s con prodotto reciproco −2. Una superficie chiusa è anti-intrappolata se entrambe le espansioni future sono positive ovunque. È intrappolata se entrambe sono negative ovunque. Un segno locale non classifica l'intera superficie. I valori delle espansioni dipendono dalla normalizzazione. I segni sono invarianti per riscalamenti positivi.

## Sfere interne alla parete 4D

Su ogni fetta troviamo x = 0 nel semicerchio positivo come nel 355. Il raggio areale è R = r√gΩ, dove il coefficiente angolare della metrica è r²gΩ. Indichiamo con W la normale futura unitaria alle sfere nella parete ortogonale alla tangente radiale spaziale ℓ, orientata verso r crescente. Le espansioni sono 2(W ± ℓ) ln R. In radial.py ℓ viene orientata con il segno della sua componente radiale. La parete rimane di tipo tempo e tale componente non si annulla.

A N = 320, sugli 11 raggi tra 0,80 e 1,30 e sui 29 tempi armonici tra 0 e 1,40, l'espansione uscente varia da +0,96424 a +1,86832 e quella entrante da −2,22804 a −1,14662. Tutte le 319 sfere hanno segni opposti. Lo scarto sull'uscente rispetto alle due griglie N = 256 con bordi diversi è inferiore a 6×10⁻⁸. Il tasso volumetrico Θ₃ sulla parete resta negativo nei 308 campioni con t > 0. Un fascio luminoso uscente che si allarga non implica che si espanda il volume della parete.

## Superfici chiuse nello spazio-tempo 5D

Sulle fette spaziali usiamo gᵢⱼ per la metrica sul piano (r,u), P = (∂t g − L_β g)/(2α) e H = n ln R. Per S² × S¹ a r costante, sⁱ = gⁱʳ/√gʳʳ. La traccia temporale T e la curvatura media spaziale J danno

    T = 2H + P_uu/g_uu
    J = 2sⁱ∂ᵢ ln R − Γʳ_uu/(√gʳʳ g_uu)
    θ_out = T + J,    θ_in = T − J.

Le derivate spaziali sono periodiche in u e del quarto ordine. Le espansioni sono interpolate radialmente prima di calcolare gli estremi sul cerchio. Per t > 0 risultano 12 sezioni su 308 con θ_in positivo in almeno un punto. Tuttavia max_u min(θ_out,θ_in) resta negativo per tutte, con massimo −0,05609 a N = 320. In 294 sezioni esistono punti con entrambe negative. In nessuna sono negative ovunque. A t = 0 T = 0 e una coppia strettamente positiva è impossibile anche dove J si annulla.

## Estensione a profili deformati

Su una superficie regolare r=f(u) che avvolge il cerchio e conserva la simmetria sferica, esiste un massimo di f. In quel punto f′=0 e f″≤0. La traccia temporale coincide con T del cilindro tangente e la curvatura spaziale uscente vale

    J_f = J − f″/(√gʳʳ g_uu) ≥ J.

Per due espansioni positive servirebbero quindi T > 0 e θ_in del cilindro > 0 nello stesso punto. Calcoliamo M = max_(r,u) min(T,θ_in) su tutti i nodi dell'anello 0,75 ≤ r ≤ 1,38 a ogni tempo positivo. Il massimo temporale è −0,05477 a 320 e −0,05484 in entrambe le versioni a 256. La condizione necessaria fallisce sui reticoli esaminati. Il test geometrico è esatto, la valutazione sull'anello è numerica e non certifica i punti fra i nodi o fra i tempi.

I residui locali di Hamilton, momento e gauge armonico restano inferiori a 0,00026. Sono esclusi il centro non risolto, superfici fuori dall'anello, tagli con tempo variabile e profili che rompono la simmetria. Il bordo esterno è privo di raccordo globale. Non si può localizzare un orizzonte degli eventi con queste sole misure.
