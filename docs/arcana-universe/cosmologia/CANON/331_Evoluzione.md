# 331 — Evoluzione non lineare nel settore interno

Si assume invarianza per traslazioni in z, simmetria delle sfere S², metrica senza twist e coordinata u periodica con du=e^(−A)dχ sul riferimento. Si usano
$$ds²=e^{2s}(-dt²+du²)+e^{2B}dz²+e^{2C}dΩ₂²,\quad Q=(x,y,φ,a).$$
B,C sono logaritmi metrici locali, distinti dai coefficienti integrati del 328. G=B+2C, V=U+λ del 327, W=2kV/3. Le equazioni risolte sono Ric_AB=k ∂_A Q·∂_B Q+W g_AB e le quattro equazioni dei campi. Con D=∂tt−∂uu,

$$DB=B_u G_u-B_tG_t+e^{2s}W,$$
$$DC=C_u G_u-C_tG_t+e^{2s}(W-e^{-2C}),$$
$$2Ds=-DG-B_t²+B_u²-2C_t²+2C_u²+k(|Q_u|²-|Q_t|²)+2e^{2s}W,$$
$$DQ=Q_uG_u-Q_tG_t-e^{2s}∇U.$$

I vincoli indipendenti sono
$$-G_{tt}-G_{uu}+2s_tG_t+2s_uG_u-B_t²-B_u²-2C_t²-2C_u²=k(|Q_t|²+|Q_u|²),$$
$$-G_{tu}+s_uG_t+s_tG_u-B_tB_u-2C_tC_u=kQ_t·Q_u.$$
Non si reinietta la soluzione di equilibrio nell'evoluzione. Il tempo proprio τ è calcolato a u=0. I tempi di attraversamento altrove sono etichettati con questo orologio.

## Dati iniziali

Con r₀=0,8 r_h e d=√(−f(r₀)), si pone B=A+ln d, C=A+ln r₀, s=A+ln b, s_t=p/r_h. Il doppietto iniziale è quello del 327. Si impongono φ=shift, a=0, e momenti dei mediatori di norma amp/r_h distribuiti come coseno e seno di un giro. Le velocità di x,y sono nulle. Quindi Q_t·Q_u=0. Il momento richiede G_t=g+3s_t(A−media A). Nel ramo standard g=f′(r₀)/(2d)−2d/r₀. Nella prova alternativa speed=0 si usa g=−√(1/r_h²+1,5 max(0,max D₀)) con p=0, per costruire un'altra fetta contraente a discriminante reale. Non è un confronto a uguale massa. Indicando con V₀ il valore sul fondo,
$$D₀=6h-2/r₀²+2ke^{2A}(V-V₀)+(b²-1)(2ke^{2A}V-2/r₀²)+k|Q_t|²,$$
$$C_t=(G_t-\sqrt{G_t²-1,5(D₀-2s_tG_t)})/3,\quad B_t=G_t-2C_t.$$
Si segue la radice connessa all'interno Schwarzschild–AdS. Nessun segno viene imposto dopo l'istante iniziale. Dati con radice non reale sono rifiutati. Una prima prova esplorativa con shift diverso da zero ha rivelato che mancava la variazione V−V₀ nel vincolo iniziale. È stata scartata. Tutte le serie allegate sono rigenerate con la formula completa.

## Identità di controllo e ostacolo a un secondo orizzonte

Con parentesi angolari per la media periodica si ottiene

$$I=⟨e^G C_t⟩,\qquad I'=⟨e^{G+2s}(W-e^{-2C})⟩,$$
$$J=⟨e^G(B_t-C_t)⟩,\qquad J'=⟨e^{B+2s}⟩>0.$$

Ora gli apici indicano d/dt. La seconda identità nasce sottraendo le due equazioni orbitali. W si cancella anche quando V cambia segno. Per la radice iniziale usata B_t−C_t è la radice del discriminante, quindi J parte positivo. Un equilibrio con B_t=C_t=0 o un ciclo periodico esatto dell'intera geometria è escluso in questa gauge e simmetria. Se V≤0, anche I resta negativo partendo da sfere in contrazione.

Una seconda superficie regolare in cui la stessa norma e^B del Killing vada uniformemente a zero, le sfere restino finite e non nulle, e ∂t(e^B) abbia limite non positivo con e^B C_t→0, richiederebbe J finale non positivo. È incompatibile con la monotonia. Questa conclusione richiede una foliazione regolare fino al limite in questione e il passaggio al limite sotto la media. Non esclude ogni tipo di orizzonte, un cambio di topologia o una soluzione dipendente da z. La monotonia da sola non prova divergenza della curvatura nei casi perturbati.

## Diagnostica

Lunghezza ∮e^s du divisa per L del 327. Area delle sezioni avvolte proporzionale a ∮e^(2C+s)du, normalizzata al dato iniziale. Raggio locale fisico e^C, indicatore di arresto min_u e^(C−A)/r_h riferito al warp iniziale. I due segni di espansione lungo le normali nulle alle sezioni t,z costanti coincidono per simmetria e sono quelli di s_t+2C_t. Non sono necessariamente espansioni di un orizzonte globale. La curvatura è calcolata dalla metrica. Con a=e^B, R=e^C, base g₂=e^(2s)(−dt²+du²),
$$K₅=R_{(2)}²+4|∇²a/a|²+8|∇²R/R|²+4[(1-|∇R|²)/R²]²+8(∇a·∇R/(aR))².$$
Le contrazioni sono lorentziane. Si riporta max_u |K₅| a ciascun tempo. Il numero di giri è la somma delle differenze di fase principali sul reticolo divisa per 2π. All'origine del piano noetico la fase è indefinita. Il controllo aggiuntivo interpola i campi reali ai punti di simmetria in u e cerca gli zeri temporali separatamente.
