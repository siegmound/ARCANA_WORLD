# 342 — Una regione interna si espande durante il collasso?

Ricerca sul candidato B del 333, con metrica armonica del 336 ed evoluzioni del 340. Le condizioni fisiche restano identiche. Questa versione ricostruisce nuove traiettorie su quelle metriche, senza prolungarne la validità. Il dato c=8 è confrontato su N=256, ε=0,55 e N=320, ε=0,35 fino a t=0,95. I casi c=7,6 e 8,4 usano N=192 e arrivano rispettivamente a t=0,65 e 0,75. La griglia di traiettorie è distinta dalla griglia della metrica.

## Metodo

Si lanciano geodetiche temporali normali alla fetta iniziale, con momento spaziale nullo. Si sfruttano SO(3) e la riflessione in u. Le etichette iniziali sono i centri di celle nel quadrato 0<r₀,u₀<0,84. Per agevolare il confronto con la scala del 339 si definisce un campione interno con r₀²+u₀²<0,51². Questa selezione iniziale non coincide necessariamente con l'interno del fronte luminoso lanciato più tardi. Gli assi esatti sono esclusi. La linea centrale è trattata nel 339.

Come nel 339, w²=1+γⁱʲpᵢpⱼ, dxⁱ/dt=αγⁱʲpⱼ/w−βⁱ, dpᵢ/dt=(w/2α)∂ᵢg_ab vᵃvᵇ e dτ/dt=α/w, con v=(1,dx/dt). Si usano Hermite nel tempo, polinomi spaziali di grado cinque e RK4. Rispetto ai raggi nulli compare 1 in w². I connettori fra geodetiche vicine alla stessa t si proiettano nello spazio di riposo della geodetica. Questa proiezione rimuove il contributo parallelo alla velocità dovuto alla scelta del tempo.

Posti M=∂(r,u)/∂(r₀,u₀), G=Mᵀ(γ+p pᵀ)M sul blocco meridiano e R=r√g_AA, si normalizzano ai valori iniziali

    J₃ ∝ R²√G₁₁
    J₄ ∝ R²√det G.

M è calcolata con differenze centrate di ordine quattro e due celle ausiliarie. J₃ segue le direzioni inizialmente ordinarie a u₀ fissato. È una scelta di sottospazio trasportato, non l'unica riduzione 4D. J₄ è il volume locale della congruenza scelta. Il determinante di M rimane positivo ai campioni. Non si dimostra assenza di caustiche fra i campioni. Un controllo cinematico separato con a(t)=1−t/2+t²/2 ricostruisce J₃=a³ e J₄=a⁴ con il minimo a t=0,5 entro 10⁻¹⁰ sui valori campionati. Non è stato aggiunto questo fattore alla fisica ARCANA.

## Esito

Per le 1 024 etichette condivise fra le due metriche, gli scarti assoluti massimi sono sotto 0,000010 in J₃ e 0,000009 in J₄. Anche portando le etichette a 2 304 e i sottopassi per intervallo da quattro a sei non si osserva crescita fra due uscite consecutive. Le perturbazioni del 5% conservano questo comportamento nelle proprie finestre. Sono controlli correlati, non prove statistiche indipendenti.

Nell'insieme interno di 294 etichette su 1 024, a t=0,95 si trova J₄ fra 0,2345 e 0,4986. Il tempo proprio trascorso dipende dalla posizione. Confrontando invece a τ=0,58 mediante interpolazione monotona, nello stesso campione J₄ è fra 0,2453 e 0,6595 e J₃ fra 0,3485 e 0,7535. La monotonia è misurata sui campioni originali. L'interpolazione non esclude un'inversione molto breve.

## Perché il segnale esterno è insufficiente

Per la velocità temporale U, Ric(U,U)=k[Σ(UQ)²−2V/3]. Al tempo finale è negativo su 84 delle 1 024 etichette, tutte esterne al campione interno. Sul reticolo da 2 304 sono 189. Questi conteggi non sono percentuali di volume fisico. Il segno indica un contributo defocalizzante istantaneo, non un'espansione.

La congruenza geodetica inizialmente ortogonale resta irrotazionale prima delle caustiche, con θ(0)=0. Dalla 341, posto F(τ)=∫₀^τ Ric(U,U) ds,

    θ(τ) = −F(τ) − ∫₀^τ (θ²/4 + σᵢⱼσⁱʲ) ds ≤ −F(τ)
    J₄(τ) ≤ exp(−∫₀^τ F(s) ds).

Per arrivare a θ>0 occorre quindi F<0. Simpson sui tempi propri dà F positivo a ogni campione successivo all'avvio. Nelle 84 traiettorie esterne F finale è compreso fra 0,126 e 0,268, mentre J₄ finale è fra 0,800 e 0,879. Questo limite integrale riguarda la congruenza specificata. Il verso di una singola componente della marea non determina quello del volume.

Nel grafico la curva bianca tratteggiata delimita il campione interno nelle coordinate iniziali. Il pannello centrale usa scale cromatiche diverse sui due lati dello zero per rendere visibili i piccoli valori negativi. Il terzo pannello integra ciascuna storia fino alla stessa fetta armonica.
