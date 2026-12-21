# 328 — Contributo a S_stab e spettro di Kaluza–Klein

## Funzionale ridotto

Introducendo la dilatazione uniforme b rispetto alla soluzione trovata, la metrica è b⁻¹e^(2A)g₄+b²dχ² con periodo coordinato L. Per profili interni fissati, integrazione per parti sul cerchio ed eliminazione della divergenza gravitazionale danno
$$C=∮e^{2A},\quad P=∮e^{4A}V,\quad B=∮e^{4A}(|Q'|²/2-6A'^2/k),$$
$$S_{red}=∫√{-g_4}\left[\frac{C}{2k}R_4-\frac{3C}{4k}|\partial\ln b|²-\frac{P}{b}-\frac{B}{b³}\right].$$
Il termine gravitazionale in B è negativo e viene calcolato assieme ai gradienti. Nella v0.3.81 i gradienti interni mancavano. Qui la competizione tra P<0 e B>0 produce un minimo. Usando una coordinata interna di periodo fissato prima della soluzione, b_*²=−3B/P. Nelle coordinate del calcolo b=1 denota per definizione la circonferenza L già ricavata dal problema al contorno. Non si impone P=−3B al solutore. Si verificano dopo il calcolo P+3B=0 e P+B=3hC/k. Il valore della massa al quadrato a profili congelati è −6h. La deformazione uniforme da sola non soddisfa in generale il vincolo misto per A′ non nullo.

A livello quadratico il candidato per la stabilizzazione è l'azione dei modi propri fisici z_j,
$$S_{stab}^{(2)}=-\frac12∫√{-g_4}\sum_j[(∂z_j)^2+m_j²z_j²].$$
I modi sono normalizzati con la matrice cinetica sotto indicata e si intende il fattore globale di 327. È una descrizione ridotta della parte già inclusa nel funzionale 5D, non un termine da aggiungere a campi ancora espliciti. Nel linguaggio di 318 la correzione indotta si ottiene sottraendo l'azione di riferimento con modi eliminati a zero, alla stessa metrica e per la stessa scelta di modi trattenuti. Cambiare settore di avvolgimento non equivale a una piccola perturbazione del vuoto uniforme. La teoria non determina che questo sia l'intero S_stab universale del capitolo 20.

## Modi scalari con metrica dinamica

Per il settore scalare longitudinale generico si parametrizza la metrica con fattori e^(2A+2ψ) ed e^(−4ψ), usando la relazione lineare di Einstein priva di stress anisotropo 4D. ψ è la perturbazione metrica in questa gauge e non il radion canonico del 324. Si pone Q→Q+q. La componente mista richiede
$$ψ'+2A'ψ+(k/3)Q'·q=0.$$
La matrice di massa è la seconda variazione, all'origine, di
$$\mathcal V=∮e^{4A}\{e^{2ψ}V(Q+q)+e^{6ψ}[|Q'+q'|²/2-6(A'+ψ')²/k]\}.$$
La norma cinetica è ∮e^(2A)[6ψ²/k+|q|²]. Si discretizza su tutto il cerchio con differenze spettrali di Fourier su N nodi dispari. Si proietta nel nucleo del vincolo con SVD e si diagonalizza la coppia Hessiana e norma positiva. Nessuna parità di quarto di giro è richiesta alle perturbazioni del primo calcolo. Per i primi sei autovettori si verifica il residuo non proiettato e anche la componente normale
$$12A'(ψ'+2A'ψ)+(12h+3m²)e^{-2A}ψ=k[Q'·q'+2ψ|Q'|²-∇U·q].$$
La variazione di lunghezza è −2∮ψ. La colonna overlap è |media ψ|/RMS(ψ). Non è una probabilità. Per il modo più basso con variazione di lunghezza si risolve anche un problema differenziale su un quarto di giro con il vincolo misto, l'equazione
$$q''+4A'q'+(m²e^{-2A}-U_{QQ})q+6ψ'Q'+4ψ∇U=0,$$
le parità osservate, ψ(0)=1 e il vincolo normale a zero. Il secondo metodo parte dal modo spettrale e controlla indipendentemente la discretizzazione, non costituisce una nuova ricerca globale.

Per il tensore trasverso senza traccia e per ciascun mediatore si risolve
$$-(e^{4A}u')'+e^{4A}μ²u=m² e^{2A}u,$$
rispettivamente con μ²=0, 2+X/2, 3+X/2. Le masse sono i parametri del settore su AdS, con il consueto termine di curvatura separato nell'operatore tensoriale. Per integrazione per parti sono non negative. Il modo zero tensoriale costante è normalizzabile. Ciò non garantisce fenomenologia gravitazionale 4D accettabile. Non sono stati verificati modi vettoriali generali, perturbazioni eccezionali della gauge, ulteriori componenti interne, stato quantistico o stabilità non lineare.
