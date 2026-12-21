# 330 — Inserimento esatto e limite del meccanismo

v0.3.83 CANDIDATE. Autorità v0.3.73 cap. 16, 20, 24 e 30. Si mantengono le ipotesi di ricerca 327–329. γ=8, λ=−2, k=12 per A e 0,01 per B. Ogni prova usa una sola scelta delle costanti in tutto il dominio. Si lascia invariata l'anisotropia. Il fondo è il cerchio deformato con profilo noetico periodico del 327. È un ramo AdS, distinto dal fondo del 304. Nessun termine aggiunto al funzionale già usato. Il radion è geometrico.

## Una prova esatta, indipendente dal codice di collasso

Per ds₅²=e^(2A(χ))g₄+dχ² e Q=Q(χ), il Ricci 5D dipende da g₄ attraverso il suo Ricci. Se Ric(g₄)=3h g₄, il problema interno del 327 è invariato. Si può scegliere
$$ds₄²=-f dz²+dr²/f+r²dΩ₂²,\quad f=1-μ/r-hr²,\quad μ=r_h(1-hr_h²).$$
Per h<0 e μ>0 la derivata di f è positiva. Esiste un unico orizzonte semplice. All'interno r è temporale, z è la direzione spaziale di Killing. L'orizzonte avvolge il cerchio, con sezione S²×S¹. Questo è un esempio di stringa nera deformata. Non descrive un buco nero localizzato con orizzonte S³. Come contesto sulle stringhe nere con sezioni Schwarzschild–AdS si veda [Hirayama e Kang](https://doi.org/10.1103/PhysRevD.64.064010). Non si importa il loro spettro di stabilità.

La circonferenza e il profilo dei campi rimangono esattamente quelli di equilibrio per ogni μ. Il quadrato del tensore di Riemann è
$$K₅=12 μ² e^{-4A}/r^6+24(he^{-2A}-A'^2)^2+16(A''+A'^2)^2.$$
Gli apici sono in distanza propria χ. Il primo termine è la parte di Weyl importata dalla geometria 4D. Per qualunque warp liscio e finito e μ non nullo diverge al centro. Un radion perfettamente fermo è compatibile con curvatura illimitata. Il Ricci, da solo, non lo vedrebbe. Questo controesempio vale per tutta la famiglia di fondi del 327 e non dipende dall'accuratezza del solutore. La divergenza è della teoria classica estrapolata. Il cutoff fisico non è fissato.

## Cosa viene provato

Il candidato non garantisce la regolarità di un nucleo. Per stabilire se possa generare un altro ramo si esamina in 331 l'evoluzione non separabile nella direzione interna. I dati perturbati partono da una fetta intrappolata e non vengono raccordati a un esterno. Non si simula la formazione di un orizzonte degli eventi a partire da dati dispersi. Il riferimento r_h nei casi perturbati è una scala, non un orizzonte misurato.
