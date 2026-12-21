# 325 — Dinamica radiale e bilancio della quinta dimensione

Si evolvono r,s e cinque coordinate di campo P=(Q,ψ) nel riferimento di Einstein con ds_E²=e^(2s)(−dt²+dz²)+r²dΩ₂². Nel riferimento 5D il raggio ordinario è R=r/√b, il tempo proprio centrale soddisfa dτ=e^s dt/√b. L'area della superficie avvolta è 4πR²b=4πr². I segni delle espansioni di questa superficie seguono r_t±r_z. r è un raggio equivalente ricavato dall'area per periodo coordinato, non il raggio ordinario. La metrica richiesta è realizzata in gauge conforme sul piano tempo-raggio.

Con E_E=W+e^(−2s)(|P_t|²+|P_z|²)/2, J=P_t·P_z e M=m/r³, si usano le equazioni generali del 322 con n=2 e κ²=12, mantenendo la normalizzazione 5D. In particolare

$$m_z=12r²(E_E r_z−e^{-2s}r_t J),\quad Mr²=1+e^{-2s}(r_t²−r_z²),$$
$$r_{tt}−r_{zz}=re^{2s}(12W−M),\quad s_{tt}−s_{zz}=e^{2s}M−6(|P_t|²−|P_z|²),$$
$$P_{tt}−P_{zz}=2(r_zP_z−r_tP_t)/r−e^{2s}∇W.$$

L'asse regolare usa M=4E_E, parità dispari di r e pari degli altri campi. Dati r=z, s=0, b=1, r_t=−√(m/r), s_t=−r_t/(2r)+6rE_E/r_t e limite regolare. Si risolve il vincolo iniziale di massa con il termine J. Il profilo x e il momento seguono 320, w=0,8 e v=0,95. I tre momenti trasversi hanno ciascuno ampiezza A/√3. F iniziale uniforme nei casi wall, nei casi shell F(z)=F₀[max(0,1−((z−0,97)/0,26)²)]⁴. ψ_t=F/√8. Invertire F preserva energia, flusso e vincolo di massa iniziali nel riferimento ridotto. Non conserva la velocità del raggio fisico R. Al centro piatto iniziale H=−√(4E+F²/4)−F/2. F=0 iniziale lascia b libero di evolvere.

## Bilancio indipendente

Dalla componente χχ, con C=ln b, segue

$$∂_t(r²C_t)=∂_z(r²C_z)+8e^{2s}r²W.$$

Si integra da z=0 a 1 quando il dominio contiene la sonda. integral è l'integrale del lato sinistro prima della derivata, gradient il termine di bordo r²C_z e source l'integrale della sorgente positiva. La somma temporale dei due contributi deve riprodurre la variazione di integral. budgetErr è il massimo scarto cumulativo normalizzato con la somma dei moduli degli integrali temporali finali. gradientRatio è il rapporto con segno fra contributo di bordo e sorgente. La coordinata fissa non segue la parete. Se la sonda esce, gli zeri sono segnaposto.

Assegnando W al settore Q, la divergenza del tensore cinetico di ψ è −√8 W ∂_νψ. work integra e^(2s)r²W C_t, il termine di scambio verso ψ in tempo coordinato per angolo solido. fluxQ e fluxB sono −r²e^(−2s) volte i prodotti dei gradienti temporale e radiale dei rispettivi settori a z=1. È una separazione dipendente dal riferimento. Lavoro geometrico e flusso al bordo impediscono di identificarla con una riserva di energia globale conservata. Nessuna energia libera aggiunta.

## Diagnostica

RK4 e differenze centrate del 312 con dominio decrescente. Controllo del vincolo di massa e di entrambi i vincoli nulli con coefficiente 6. Prefisso ammesso fino a residui <0,01, E_E<100, |s|<2,5 e bordo fisico >0,90. Le due soglie energetiche hanno ruoli diversi. Per il nucleo connesso si richiede R_z>0, |x|≥√(2/3) e b e^(−2s)(|Q_t|²+|Q_z|²)/2≤0,05. ψ entra nella geometria. Il raggio è confrontato con 1/√1,25 come scala operativa. Si ripete con 0,025 e 0,075, senza taglio cinetico e usando r al medesimo bordo del nucleo con bordo esterno r>0,90. La soglia è convenzionale, non un orizzonte. Ricci5 è il massimo assoluto ricostruito dalla traccia. Le serie non ricostruiscono un orizzonte degli eventi, un prolungamento asintotico o la stabilità quantistica.
