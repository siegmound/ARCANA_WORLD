# 353 · Pareti di spessore finito nel settore profondo

v0.3.91 · CANDIDATE · Unità adimensionali del ramo B. Nessuna modifica alle leggi SEALED.

## Come nasce lo strato

Riprendiamo il potenziale di ricerca B con k = 0,01, γ = 8 e costante −2. I valori sono mantenuti fissi. La domanda è se possa esistere una parete senza aggiungere una sorgente di tensione. Per Q = (x,y,φ,a) e X = x²+y² usiamo

    V = 9X − 16,5 X² + 8X³ + y²/2 + (1+X/4)φ² + (1,5+X/4)a² − 2.

I coefficienti positivi impongono φ = a = 0 agli estremi. Il fattore 9 − 16,5X + 8X² è strettamente positivo per discriminante negativo. L'origine è quindi l'unico minimo globale, V = −2. Le due equazioni residue sono 2x U₀′ = 0 e y(2U₀′+1) = 0, con U₀ il polinomio in X. Non esistono estremi misti con xy diverso da zero.

| Posizione nel piano | Classificazione |
|---|---|
| (±1,0) | Minimi locali degeneri, V = −1,5. Hessiana con autovalori 60 / 1 / 2,5 / 3,5 |
| (±√(3/8),0) | Selle con direzione radiale instabile |
| x = 0, y² = (66 ± √708)/96 | Direzione x instabile per entrambi i raggi. Anche la direzione radiale è instabile al raggio minore |

Non c'è protezione assoluta da componenti disconnesse del vuoto vero. Le condizioni al bordo fissano due fasi metastabili. La loro preparazione fisica resta da spiegare.

## Parete piana isolata

Sulla retta trasversa z, trascurando la gravità, Q″ = ∇V implica |Q′|²/2 = V − V_f per profili asintoticamente fermi con V_f = −1,5 ai due estremi. Una parete statica fra vuoti di energia diversa violerebbe lo stesso integrale primo. Anche il cammino rettilineo da −1 a +1 passerebbe per V − V_f = −0,5. Perciò la soluzione deve deviare. Moltiplicando le equazioni di φ e a per il rispettivo campo e integrando, la somma di gradiente quadratico e massa positiva per campo al quadrato ha integrale nullo. Entrambi i campi statici si annullano con questi bordi.

In wall.py risolviamo su [0,L] con x(0) = y′(0) = 0, x(L) = 1 e y(L) = 0. Estendiamo x dispari e y pari. Con tolleranza 2×10⁻⁹ e semi (tanh z, c sech z) per c = 1 e 0,75 troviamo due rami e, per riflessione in y, i loro equivalenti. La ricerca non classifica tutte le soluzioni. Due tentativi con c = 0,5 e 0,25 a L = 12 non sono convergenti.

| Ramo | y(0) | x′(0) | Larghezza a metà altezza | Tensione |
|---|---:|---:|---:|---:|
| Largo | 0,961460 | 1,001604 | 1,705828 | 1,952597 |
| Stretto | 0,519585 | 1,427965 | 0,87528 | 2,409115 |

Usiamo ρ = |Q′|²/2 + V − V_f e σ = ∫ρ dz. Il tensore in eccesso è ΔTμν = −ρ ημν lungo la parete e ΔTzz = 0 per l'integrale primo, con firma temporale negativa. A L = 16 il residuo massimo campionato è inferiore a 6×10⁻¹². Il confronto con L = 10 è in walls.csv. Lo spessore segue dal profilo. Integrare l'intero strato rispetto alla fase metastabile produce una tensione finita anche quando l'integrale in un tubo di raggio tendente a zero si annulla, come nel test del cap. 352. Nessuna sorgente delta è stata introdotta.
