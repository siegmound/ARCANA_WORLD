# 356 · Dati iniziali senza pareti e gravità 5D

v0.3.92 · CANDIDATE. Esperimento di ricerca sul ramo B. Nessuna modifica alla v0.3.73 o a WorldSim.

## Ipotesi

Usiamo il potenziale del cap. 353 con φ = a = 0 sul fondo, κ = 0,01, X = x²+y² e V = 9X − 16,5X² + 8X³ + y²/2 − 2. La sottovarietà è invariante senza sorgenti materiali. I mediatori sono perturbazioni lineari. Impieghiamo unità adimensionali e una simmetria piana omogenea nelle tre coordinate ξ della brana. Il modello include la retroazione dei due campi sulla geometria, senza centro radiale, orizzonte o esterno del buco nero. È un nuovo problema di Cauchy, non il prolungamento temporale della soluzione del cap. 355.

    ds² = e^(2B)(−dt²+dz²) + e^(2A)dξ²
    z periodica, L = 6,752800511497059
    Q = (x,y), T = A_t² − A_z², R = (2κ/3)e^(2B)V
    A_tt − A_zz = −3T + R
    B_tt − B_zz = 3T − R/2 − (κ/2)(|Q_t|² − |Q_z|²)
    Q_tt − Q_zz = 3(A_z Q_z − A_t Q_t) − e^(2B)∇V

Vincoli monitorati come residui assoluti in queste coordinate

    C_H = 3(−A_zz−2A_z²+B_z A_z+A_t²+A_t B_t) − κ[(|Q_t|²+|Q_z|²)/2 + e^(2B)V]
    C_M = 3(−A_tz+B_z A_t+B_t A_z−A_t A_z) − κ Q_t·Q_z

All'inizio A = B = 0, Q = (1,0) ovunque. Poniamo A_t = H₀ costante e B_t = κ(|Q_t|²/2 − 1,5)/(3H₀) − H₀. Questo soddisfa entrambi i vincoli. La perturbazione porta energia iniziale esplicita. Non simula fluttuazioni del vuoto.

## Campione e controlli

Per H₀ = −0,05, oltre al controllo a riposo, usiamo P = 0,5 / 1 / 1,5 / 2. Per θ = 2πz/L le famiglie uniform, wave e bias hanno x_t = 0 e y_t rispettivamente P, P cos θ e P(1+cos θ)/2. radial usa x_t = −P cos θ con y_t = 0. mixed usa quattro armoniche per campo con fasi pseudocasuali, seme 92 e ampiezza totale quadratica media P². La famiglia bias privilegia un punto e una direzione nel piano dei campi. Non impone la presenza di due fasi. Il controllo uniforme non genera interfacce.

Le 21 configurazioni a N = 96, 192, 384 arrivano a t = 3,5. Per bias con P = 1 / 1,5 / 2 confrontiamo anche H₀ = −0,025 e +0,05 e una sonda piatta senza gravità (κ = H₀ = 0, A = B = 0 solo in questo controllo). Per le quattro geometrie estendiamo bias a N = 192, 384, 768 fino a t = 5 o al primo campione con |A_t| > 1, |B| > 1,3 o residuo > 0,001, escludendolo. Le serie estese sostituiscono le corrispondenti serie brevi. Restano 93 combinazioni di dati e griglia. Un tentativo iniziale fino a 6 ha prodotto overflow anche nel controllo omogeneo oltre 4. Nessuna estrapolazione oltre gli arresti.

Differenze periodiche centrate di ordine quattro, RK4 con passo ≤ 0,32 Δz e output ogni 0,05. Nello screening, specialmente radial a P = 2, i residui a 384 arrivano a circa 0,016. Non trattare questi casi come evidenza affidabile. La selezione del caso approfondito è esplorativa, successiva alla scansione. Non stima una probabilità di produzione.
