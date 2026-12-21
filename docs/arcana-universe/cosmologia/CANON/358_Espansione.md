# 358 · Localizzazione dinamica e limite all'espansione

## Sonda lineare del Portal

Evolviamo per ciascuno dei due mediatori due soluzioni indipendenti f con valori iniziali (f,f_t) = (1,0) e (0,μ₀), uniformi. Usiamo l'equazione di Q del cap. 356 sostituendo ∇V con μ² f, con μ² = 2+X/2 per φ e 3+X/2 per a. μ₀ è la massa iniziale. Le ampiezze sono normalizzazioni lineari, senza retroazione. Le due quadrature evitano di privilegiare una fase.

Per unità di lunghezza propria trasversa e di volume coordinato lungo la brana sommiamo sulle quadrature

    F = e^(3A−2B) Σ(f_t² + f_z² + e^(2B) μ² f²).

La frazione efficace è ⟨F⟩²/⟨F²⟩ con media su e^B dz. Il rapporto locale è la media entro 0,5 di distanza propria dagli zeri divisa per la media globale.

A 768 nel caso principale, durante la coppia temporale, le frazioni efficaci minime sono 0,98748 per φ e 0,98692 per a. Il rapporto locale massimo è rispettivamente 1,0213 e 1,0186. Non si osserva forte accumulo. Questa misura di energia dinamica differisce dalla partecipazione del singolo autostato statico del cap. 354. Non copre altri stati iniziali e non determina il peso materiale w_M del cap. 16 §2. Nessun campo di materia è stato confinato per costruzione.

## Perché il volume si contrae

Sulla parete z(t), dτ = e^B √(1−v²)dt. Il volume per unità coordinata delle tre direzioni ξ è e^(3A), quindi

    Θ₃ = 3 e^(−B)(A_t + v A_z)/√(1−v²).

Il massimo sulle pareti di tipo tempo del caso principale è −0,26882. Al tempo finale Θ₃ ≈ −1,0253. Il segno ha una spiegazione analitica indipendente dal riconoscimento delle pareti.

Poniamo D± = ∂t ± ∂z e S = e^A. Combinando i vincoli del cap. 356 con l'equazione di A si ottiene

    D± [ e^(−2B) D± S ] = −(κ/3) e^(−2B) S |D± Q|² ≤ 0.

All'inizio entrambe le derivate lungo le direzioni nulle di S valgono H₀ < 0. Lungo ciascuna caratteristica futura il membro fra parentesi resta negativo finché la soluzione è regolare. Per |v| < 1, S_t + v S_z è la combinazione di D+ S e D− S con pesi positivi (1+v)/2 e (1−v)/2. Nessuna traiettoria temporale trasversa può dunque invertire il segno dell'espansione delle tre direzioni piane. Il potenziale si cancella dall'identità. Cambiarne i coefficienti non basterebbe mantenendo queste ipotesi.

Questo vincolo riguarda la simmetria piana, la dinamica Einstein-scalari canonica e dati ovunque contraenti nelle due direzioni nulle. Non esclude altre geometrie, né risolve la continuazione oltre una singolarità. Non è stato dimostrato un orizzonte, un ramo causale separato o un universo figlio.

## Decisione

Conservare la formazione dinamica di due interfacce come candidato. Nessuna promozione SEALED. Per v0.3.93 verificare il termine di curvatura intrinseca delle sezioni e le espansioni nulle nella geometria radiale del collasso, risolvendo i vincoli senza prescrivere una regione già in espansione. Prima di simulare un nuovo rimbalzo, verificare se permane un vincolo di segno. Un'eventuale espansione locale richiederebbe comunque controlli di regolarità, causalità e localizzazione.
