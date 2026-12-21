# 336 — Evoluzione armonica in cinque dimensioni

Ramo di ricerca sul candidato B, con dati del 333. I valori k=0,01, γ=8, λ=−2 e w=0,30 restano fissi. Le ampiezze c=7,6 e 8,4 perturbano i dati di c=8. Il controllo c=0 conserva il fondo. Il riferimento normativo rimane v0.3.73. Nessun aggiornamento di WorldSim.

## Seconda formulazione

Si evolvono direttamente sette componenti metriche e quattro scalari con le rispettive velocità, in coordinate armoniche con sorgente nulla. Si conserva SO(3) sulle tre direzioni ordinarie. Nell'ordine (t,r,u,A,B) si lavora sul semiasse cartesiano, con due coordinate tangenti A,B equivalenti, T=g_AA=g_BB. r indica la coordinata cartesiana positiva su questo semiasse. Il raggio areale è r√T. La direzione periodica u non è una simmetria continua.

La condizione è Γ_b=g^cd Γ_bcd=0, con Γ_bcd di prima specie. Con D_a=∂_a g, T_a=g⁻¹D_a, (U_a)^p_q=Γ^p_aq, la forma ridotta implementata in gh.cpp è

    g^cd ∂_c∂_d g_ab = tr(T_a T_b) − 2 tr(U_a U_b)
       + (g⁻¹ D_a g⁻¹)^pq Γ_bpq + (g⁻¹ D_b g⁻¹)^pq Γ_apq
       − 2 k [∂_a Q · ∂_b Q + (2/3) V g_ab]
    g^cd ∂_c∂_d Q = ∇_Q V.

La simmetria determina i termini trasversali. La somma delle derivate seconde tangenti vale 2∂_r/r per uno scalare. Per g_tr e g_ru si sottrae 2g/r², per g_rr si sottrae 4(g_rr−T)/r², per T si aggiunge 2(g_rr−T)/r². Il codice ricostruisce anche le derivate prime fuori diagonale. Nessuna estrapolazione forzata della metrica sull'asse. Si usano parità e punti sfalsati.

Inizialmente lapse 1 e shift nullo, ∂ₜg_ij=∂ₜg_tt=0, ∂ₜg_ti=g^jk Γ_ijk per indici spaziali cartesiani. Le velocità dei campi sono quelle del 333. La riflessione su u=0 e la simmetria radiale annullano lo shift all'origine. Si ricava τ integrando il lapse centrale con Simpson e si estrapola all'asse con (9f₀−f₁)/8. I tempi delle due formulazioni sono confrontabili sulla linea centrale. A τ fissato i punti lontani dal centro possono appartenere a sezioni fisiche differenti.

## Risoluzione e controlli

Il metodo usa differenze centrate di quarto ordine, RK4, filtro numerico di sesta derivata del 333, periodicità in u e due celle radiali esterne fisse. La griglia computazionale uniforme di passo h=D/N è trasformata separatamente nelle due direzioni con f(s)=s−ε sin(2πs/D) D/(2π). Il solutore usa la regola della catena anche nelle derivate seconde. Le coordinate armoniche fisiche restano r,u. Il passo temporale divide intervalli di 0,05 in ceil[0,05/(0,22 h (1−ε))] parti, raddoppiate nel controllo fine=2.

L'adattamento è a posteriori. Dopo il pilota N=256, ε=0,35, la crescita di K centrale oltre 10 volte il dato iniziale al campione 18 e il residuo armonico oltre 0,01 al 20 hanno motivato una seconda integrazione da zero con ε=0,55. La regola in refine.py riproduce la decisione esplorativa. Il passo vicino al nucleo scende da 0,01714 a 0,01186. Si sacrifica risoluzione lontano dal centro. Nessuna gerarchia di celle mobili o AMR durante i singoli passi. Ulteriore controllo con N=320, ε=0,35. zoom.py ripete N=192 con campioni ogni 0,01 attorno al passaggio, conservando solo dati centrali e anelli. Questo controllo temporale non ha un audit autonomo dei vincoli su tutto il volume.

measure.py estrae lapse α, shift β e P=(∂ₜg_spaziale−Lie_β g_spaziale)/(2α) e riusa per il controllo i vincoli del 334, corretti per la mappa. Si misura anche il massimo assoluto delle componenti di ∂_a(√|g| g^ab)/√|g| in coordinate cartesiane, incluse le derivate tangenti. In r<1,4 si tiene il prefisso con H, M normalizzati e residuo armonico GH tutti minori di 0,01. GH è dimensionale nelle unità del test e dipende dalle coordinate. La soglia è diagnostica, non una stima rigorosa di errore. Si conserva il più breve intervallo condiviso dalle due griglie migliori per il verdetto. Dati successivi in archivio per audit.

Riferimento metodologico per la formulazione armonica e la riduzione per simmetria, F. Pretorius, https://arxiv.org/abs/gr-qc/0407110 . La specializzazione 5D e i dati ARCANA sono calcoli del presente ramo.
