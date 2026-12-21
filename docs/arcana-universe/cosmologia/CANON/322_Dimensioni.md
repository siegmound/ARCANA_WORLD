# 322 — D dimensioni e diagnostica causale

Il canon prevede già 4 dimensioni spaziali e un tempo nel bulk. Il controllo D=6 ha cinque dimensioni spaziali e un tempo e sfere S⁴ al posto di S³. È una continuazione matematica esterna. Non rappresenta una seconda direzione compatta con raggio o spettro KK determinato. Una coordinata compatta piccola può rendere inappropriata la simmetria S⁴. La massa gravitazionale, le costanti e i campi hanno dimensioni fisiche diverse al variare di D. Si confrontano grandezze adimensionali. Ponendo n=D−2 e k=κ_D² in unità della scala di prova, si sceglie k=n(n+1), cioè 12 e 20. Così L⁻²=2kU₀/[n(n+1)]=1 per U₀=1/2. Si conserva la forma numerica del potenziale. Nessuna equivalenza di masse in kg viene presunta.

## Equazioni riproducibili

Per ds²=e^(2s)(−dt²+dz²)+r²dΩ_n², u=t−z, v=t+z, indicare con T e G i quadrati delle derivate temporale e spaziale di Q e con J il loro prodotto scalare. E=U+e^(−2s)(T+G)/2. Dalla componente angolare e dalla traccia bidimensionale di Einstein, con M=m/r^(n+1), si ottiene

$$m_z=(2k/n)r^n(E r_z−e^{-2s}r_t J),\qquad Mr²=1+e^{-2s}(r_t²−r_z²),$$
$$r_{tt}−r_{zz}=r e^{2s}[2kU/n−(n−1)M],$$
$$s_{tt}−s_{zz}=e^{2s}[n(n−1)M/2−(n−2)kU/n]−k(T−G)/2,$$
$$Q_{tt}−Q_{zz}=n(r_zQ_z−r_tQ_t)/r−e^{2s}∇U.$$

Asse e condizioni di parità come in 312, M(0)=2E(0). Inizialmente r=z, s=0, b=√(m/r^(n−1)), r_t=−b, s_t=(n−1)b/(2r)−krE/(nb), con limiti regolari al centro. La massa viene reintegrata radialmente a ogni stadio. I due vincoli nulli sono verificati come in 312 con coefficiente k/n al posto di 4. Operatore temporale RK4, spazio a differenze centrate, griglia fissa e dominio causale decrescente. Controlli analitici piatto e de Sitter con Ricci 0 e D(D−1). Riferimento sulla formulazione in dimensione arbitraria [collasso scalare in doppio nullo](https://arxiv.org/abs/gr-qc/0201026).

## Quale orizzonte?

Le espansioni delle sfere sono proporzionali a n(r_t±r_z)/r con normalizzazione positiva. Due segni negativi indicano intrappolamento futuro. firstTrap è il primo raggio campionato intrappolato, trap il massimo, anti il massimo con entrambi i segni positivi. Gli zeri di queste colonne indicano assenza di rilevamento. Le sonde fisse a z=1 non seguono un generatore. La prima sfera intrappolata può appartenere al bordo interno della regione. Non si identifica l'orizzonte esterno con quel raggio.

Il vincolo ∂ᵥ(e^(−2s)rᵥ)=−(k/n)re^(−2s)|Qᵥ|²≤0 e il suo analogo in u impediscono l'inversione da espansione negativa a positiva lungo lo stesso generatore regolare prima di una caustica. Una dimensione spaziale in più modifica i coefficienti, senza invertire il segno. L'orizzonte degli eventi dipende dal futuro globale e dalla regione asintotica scelta. Qui non c'è ricostruzione dell'infinito futuro, del raccordo di brana o dell'orizzonte di Cauchy. Una soglia di energia numerica non identifica una singolarità. Riferimento per la distinzione [Thornburg](https://arxiv.org/abs/gr-qc/0512169). Nessuna conclusione quantistica.
