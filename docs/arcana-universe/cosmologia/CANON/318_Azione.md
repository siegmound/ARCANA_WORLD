# 318 — Quale parte di S_stab è derivabile?

v0.3.79 · CANDIDATE. Autorità fisica v0.3.73, capitoli 16 §§2,5,6,16, 20 §2, 24 §§2–4 e 30. I capitoli 303–317 forniscono modelli di prova. Restano invariati i coefficienti ratificati.

## Separazione senza doppio conteggio

Si raccolgano le componenti noetiche e i mediatori già presenti in Q, con metrica cinetica K positiva e U comprensivo di anisotropia e interazioni locali senza derivate del modello ridotto. Il Portal è inattivo, la materia di brana è esclusa dal bulk liscio. Le azioni esistenti danno

$$S_D=-∫d^5X√{-G}\,[K_{ij}∂Q^i·∂Q^j/2+U].$$

Il loro contributo è già contato. Scindendo Q in modi trattenuti q e modi da eliminare h, si risolva δS_D/δh=0 a metrica e q fissati, con dati al bordo fisicamente specificati. La correzione classica rispetto al taglio h=0 è

$$ΔS_D[G,q]=S_D[G,q,h_*(G,q)]-S_D[G,q,0].$$

Soltanto questa differenza potrebbe rappresentare il contributo indotto a S_stab se si usa come azione esplicita il taglio. Con tutti i campi espliciti non va aggiunta. La variazione implicita di h si annulla per stazionarietà con condizioni al bordo compatibili. Il tensore è quindi la differenza dei tensori sui due profili. In presenza di bordi dinamici occorre variare anche i termini di superficie. Nessuna ipotesi su correzioni quantistiche.

Nel 307, q=x e h=(y,φ,a). A h=0 il gradiente trasverso è identicamente nullo per ogni x. Dati trasversi nulli, nessuna sorgente di bordo e buona posizione del problema di Cauchy selezionano h*=0. Quindi **ΔS_D=0 su questo ramo**, anche durante il collasso. Ciò non annulla lo stress di x. Non implica S_stab totale nullo, unicità di ogni problema al bordo o stabilità trasversa. In particolare la curvatura in y è 1+2U_X e può variare nella parete.

## Il modulo della dimensione extra

Per esibire cosa manca si considera solo come controllo una coordinata periodica di lunghezza coordinata ℓχ, senza warp né bordi, con ds²=b⁻¹g_E+b²dχ², b>0 omogeneo sulle sezioni. b parametrizza la metrica esistente. Il coefficiente di R_E è M₅³ℓχ/2, il campo canonico associato è √(3/2) M_Pl ln b. A profili fissati il determinante dà b⁻¹ e l'inverso lungo χ dà b⁻². Il potenziale in 4D è

$$V(b)=A/b+B/b^3,\quad A=∫dχ(U+M₅³Λ₅),\quad B=∫dχ\,K(Q_χ,Q_χ)/2≥0.$$

Per un estremo finito A b²=−3B e V″=6B/b⁵. Con vuoto effettivo nullo e U≥0 del 307 manca un minimo isolato. Se A=B=0 il modulo resta piatto. Per B>0 servirebbe A<0 e V sarebbe negativo all'estremo. Anche quel caso richiederebbe equazioni complete e Hessiana congiunta. È una prova di variazione a profilo fissato, non una compattificazione postulata per ARCANA.

Controllo ulteriore con sezioni 4D piatte, ds²=e^(2W)η+ dχ² e Q=Q(χ). La differenza delle equazioni di Einstein dà 3W″=−κ₅² K(Q_χ,Q_χ). Su un cerchio liscio l'integrale del lato sinistro è zero. Servono quindi campi costanti e warp costante. Su un intervallo resta il salto di W′ agli estremi. Il profilo w_M di 16 descrive la localizzazione materiale e da solo non assegna tale salto.

Per chiudere S_stab mancano la geometria globale in χ, dati e azione di bordo o condizioni asintotiche, profili ammessi, normalizzazione del modo zero e spettro congiunto. Un cerchio non è dedotto dal capitolo 20. Questi due test non escludono una fetta curva o uno spazio extra aperto.
