# 333 — Collasso localizzato in cinque dimensioni

Ricerca condizionata al candidato B del 329. L'autorità esterna resta v0.3.73, in particolare i capitoli 16, 20, 24 e 30. I valori del modello ridotto sono ipotesi di ricerca. Non vengono ricalibrati dopo il collasso.

## Campi e geometria

Nelle unità adimensionali del ramo, Q=(x,y,φ,a), X=x²+y², k=0,01, γ=8 e λ=−2 in tutto il dominio. Si usa gravità di Einstein 5D con scalari canonici e

    U₀(X) = 9X − 16,5 X² + 8X³
    V = U₀ + y²/2 + (1+X/4)φ² + (1,5+X/4)a² − 2
    R_AB = k [∂_A Q · ∂_B Q + (2/3)V g_AB].

Nessun termine di controllo della curvatura. Il profilo periodico del 327 ha L≈6,75280051, Ric₄=3h g₄, h≈−0,00285309. Poniamo q=√(−h), S=sinh(qr)/q, du=exp(−A)dχ, periodo D≈6,74968. La simmetria SO(3) lascia dipendenza da t,r,u. La quinta dimensione può deformarsi localmente e g_ru può evolvere. Si perde l'omogeneità spaziale usata nei test interni del 331.

## Vincoli iniziali

    dℓ² = ψ² dℓ̄² = ψ² exp(2A) [dr² + S² dΩ₂² + du²]
    ψ = 1 + c w² (r/S) Σ_j [r² + (u+jD)² + w²]⁻¹,   j intero, w=0,30.

Il kernel è finito anche all'origine. initial.py somma le immagini in forma chiusa. Il coefficiente c qui è adimensionale e moltiplica w², corrisponde al rapporto indicato nel protocollo. Valori testati 0, 4, 6, 8, 10. Nessuna identificazione diretta con una massa ADM.

Sulla fetta iniziale P=∂ₜg_spaziale/2=0, x,y sono quelli del fondo, φ=a=0. L'unico momento non nullo ammesso è πφ, con ∂ᵢφ=0. Ne segue il vincolo di quantità di moto. Con V₀=V(x,y,0,0), la legge conforme della curvatura scalare in quattro dimensioni spaziali e il vincolo del fondo danno

    k πφ² = [−6 Δ̄ψ − 2k V₀ (ψ³−ψ)]/ψ³
    Δ̄ψ = exp(−2A)[ψ_rr + 2(S′/S)ψ_r + ψ_uu + 2A_u ψ_u].

Si sceglie la radice positiva e si controlla il segno sulla griglia con tolleranza 10⁻¹⁰ su πφ². La famiglia è costruita risolvendo il vincolo a ritroso. È già fortemente deformata. Non descrive l'origine cosmologica dell'impulso. Inizialmente le due espansioni sono opposte su ogni superficie, quindi nessuna è strettamente intrappolata in entrambe le direzioni. Restano possibili superfici marginali o un orizzonte degli eventi preesistente.

## Evoluzione

Tempo proprio sincrono, lapse unitario e shift nullo. Con metrica spaziale g, θ=tr P, π=∂ₜQ,

    ∂ₜPᵢⱼ = −Ric[g]ᵢⱼ − θPᵢⱼ + 2PᵢₗPˡⱼ + k∂ᵢQ·∂ⱼQ + 2kVgᵢⱼ/3
    ∂ₜπ = Δ_g Q − θπ − ∇_Q V.

La parte angolare è r² exp(2W)dΩ₂². Passo spaziale d=D/N, N/2 celle radiali centrate, N periodiche. Due celle esterne fisse a r≈3,375. Nessun raccordo a un esterno globale. La regione di misura r<1,4 lascia un margine spaziale ampio per la breve evoluzione, senza una prova di indipendenza dal bordo. RK4 e differenze centrate di ordine quattro, passo 0,1/ceil[0,1/(0,21d)] diviso per fine. Parità all'asse e regolarizzazione con estrapolazione in r² dei difetti g_rr−exp(2W) e P_rr−∂ₜW exp(2W) divisi per r² dai quattro nodi successivi. Le prove preliminari instabili hanno motivato questo trattamento. Il ramo principale applica un filtro di sesta derivata con coefficiente 0,65 Δt/(64d) per passo. Il ramo senza filtro mantiene il trattamento dell'asse. Sono controlli dello stesso metodo. Il filtro numerico non rappresenta dissipazione fisica.
