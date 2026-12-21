# 315 — Che cosa può fare S_stab

v0.3.78 · CANDIDATE. La fonte normativa è v0.3.73. I capitoli 303–314 descrivono ipotesi e test di ricerca.

## Distinguere le due stabilità

Il capitolo 20 §2 aggiunge S_stab all'azione di Einstein in cinque dimensioni. Stabilizzare la geometria extra e mantenere una bolla di falso vuoto durante il collasso sono due problemi distinti. Per il secondo serve il tensore
$$T^{stab}_{AB}=-2(-G)^{-1/2}δS_{stab}/δG^{AB}$$
insieme alle variazioni rispetto ai campi e alle condizioni al bordo. La menzione di S_stab non determina questi dati. Un numero additivo puro ha variazione nulla. Un contributo costante alla densità lagrangiana covariante sposta Λ₅, con proiezione nulla lungo k nullo. Non offre una parete localizzata. Il riferimento [Goldberger e Wise](https://arxiv.org/abs/hep-ph/9907447) illustra la stabilizzazione di un modulo mediante un campo nel bulk e termini di bordo. Importare quel modello richiederebbe giustificare la geometria, i campi e i bordi.

Il capitolo 30 §12 consente calibrazioni numeriche. Il capitolo 88 contempla simboli principali non minimali derivati. Nessuno dei due prescrive un coefficiente di x²R₅. Prima di attribuirlo a S_stab occorrono una derivazione dal settore esistente, il controllo del modo zero gravitazionale 4D e delle condizioni di raccordo. Un nuovo operatore fondamentale richiederebbe revisione del Level 1.

## Test condizionale fuori canon

Si considera il coefficiente totale F(Q) di R₅/(2κ₅²), con termine cinetico −Kᵢⱼ∂Qⁱ·∂Qʲ/2, K definita positiva e potenziale U comprensivo di eventuali costanti. F è regolare e positivo, F=1 nel riferimento. La variazione dà

$$F G^{Ein}_{AB}=κ₅² T_{AB}+∇_A∇_B F-G_{AB}□F.$$

Lungo un raggio nullo affine λ vale F Rₖₖ=κ₅² K(dQ/dλ,dQ/dλ)+d²F/dλ². Il secondo termine ammette segno locale variabile. Nel riferimento di Einstein la metrica è F^(2/3)G, il potenziale W=U/F^(5/3) e la metrica cinetica è K/F + 4 dlnF ⊗ dlnF/(3κ₅²), positiva. La focalizzazione in tale riferimento non identifica automaticamente le espansioni nelle due metriche.

### Ostruzione per il profilo esatto del 304

Per ds²=−f dt²+dr²/f+r²dΩ₃² e soli scalari statici radiali, le componenti miste radiale e temporale del tensore di Einstein coincidono. Sottraendo, i termini in f′F′/2 si cancellano e resta
$$0=f[κ₅² K(Q′,Q′)+F″].$$
Qui gli apici sono derivate in r. Per continuità attraverso zeri isolati regolari di f, F″≤0. Al centro liscio F′(0)=0. Se F′ diventasse negativa, resterebbe almeno altrettanto negativa e F raggiungerebbe zero a r finito. Per un dominio fino a infinito con F>0, oppure un raccordo liscio a F′=0 a r finito, segue F′=0 ovunque e per positività Q′=0. Resta ammissibile un vuoto costante. Non si può ottenere in questa classe l'intero profilo a densità decrescente cambiando F.

È una deduzione interna. Per un confronto con teoremi scalare-tensore con ipotesi diverse si veda [Bronnikov, Fadeev e Michtchenko](https://arxiv.org/abs/gr-qc/0212065). La deduzione non copre due funzioni metriche indipendenti, sorgenti di bordo, campi dipendenti dal tempo o altre tensioni anisotrope.

## Controllo algebrico locale

Nel solo esempio del 307, κ₅²=12, K=1, X=x², F=1+cX. Per x≠0, W_x=2xP/(3F^(8/3)) con
$$P=4cX³+(9-2.5c)X²-(15+4c)X+6.$$
A una radice fisica, K_E=1/F+4c²X/(9F²) e m²=4XP′(X)/(3F^(8/3)K_E). Il file coupling.csv riporta tutti gli estremi X>0 con F>0 per nove c. Differenze finite indipendenti verificano la curvatura. A −0,25 e −0,10 manca il minimo laterale. A −0,05 esiste localmente ma ogni c negativo raggiunge F=0 a X=−1/c. A c=0,5 la massa quadrata sale da 4 a 6,433 mentre W al minimo scende da 0,5 a 0,241. Cambia quindi anche il fondo. Nessuna integrazione non minimale viene dedotta da questo controllo.
