# 359 · Curvatura intrinseca e vincolo di segno

v0.3.93 · CANDIDATE. Estensione del problema di Cauchy del cap. 356. Nessuna modifica alle leggi SEALED.

## Un risultato indipendente dal segno della curvatura

Consideriamo ds² = e^(2B)(−dt²+dz²) + S² dΣ²_K con S = e^A > 0 e Ric(Σ) = 2K gΣ. Le tre sezioni sono omogenee e isotrope. K è la curvatura sezionale della metrica di riferimento, K/S² quella fisica. Variarne il modulo equivale a variare il raggio iniziale di curvatura a parità di circonferenza propria del cerchio. Usiamo κ = 0,01 per l'accoppiamento gravitazionale. Non va confuso con K.

Definiamo D± = ∂t ± ∂z. La metrica di base bidimensionale ha Ricci proporzionale alla metrica. Nella contrazione nulla tale termine scompare. La parte residua di Ric(D±,D±) del prodotto deformato è −3 S⁻¹ [D±² S − 2(D±B)(D±S)]. Per campi scalari canonici Q vale κ |D± Q|². Segue

    D± [ e^(−2B) D± S ] = −(κ/3) e^(−2B) S |D± Q|² ≤ 0.

Questo passaggio non dipende da K né dal valore del potenziale. Se le due derivate direzionali sono negative sull'intera fetta iniziale, restano negative nel suo dominio regolare di dipendenza. Una traiettoria z(t) di tipo tempo ha |v| < 1 e

    dS/dt = [(1+v)D+S + (1−v)D−S]/2 < 0
    Θ₃ = 3 e^(−B)(A_t + v A_z)/√(1−v²) < 0.

Il risultato riguarda l'evoluzione del volume delle tre direzioni omogenee. Non dimostra l'impossibilità di una cosmologia figlia in una metrica arbitraria. Se la caratteristica arriva da un bordo diverso dai dati iniziali, oppure S si annulla, occorre una nuova analisi della continuazione.

## Controllo delle equazioni e dei dati

Con T = A_t²−A_z², R = (2κ/3)e^(2B)V e C = K e^(2B−2A), le equazioni del cap. 356 diventano

    A_tt − A_zz = −3T + R − 2C
    B_tt − B_zz = 3T − R/2 + 3C − (κ/2)(|Q_t|² − |Q_z|²).

Al vincolo hamiltoniano del 356 si aggiunge +3C. Momento ed equazione scalare sono invariati. Inizializziamo A=B=0, Q=(1,0), x_t=0, y_t=P(1+cos(2πz/L))/2 e H₀=A_t=−0,05. Per soddisfare il vincolo si deve usare

    B_t = κ(|Q_t|²/2 − 1,5)/(3H₀) − H₀ − K/H₀.

La velocità del cerchio cambia dunque con K. Il confronto non isola l'effetto di K a velocità del cerchio fissa. Il potenziale, la lunghezza iniziale L = 6,7528005115 e i campi del ramo B sono invariati. I mediatori restano sonde lineari senza retroazione.

## Trenta evoluzioni

Cinque curvature, P = 0 e 1,5, tre risoluzioni 192 / 384 / 768. Discretizzazione e tagli del cap. 356. Limite t = 5, oppure ultimo campione prima di |A_t| > 1, |B| > 1,3 o residuo dei vincoli > 0,001. Output ogni 0,05. La tabella usa P = 1,5 e N = 768. Gli intervalli indicano due zeri temporali di x. Sono possibili interfacce, senza richiedere tutti i criteri di fase del 357.

| K | Ultimo t valido | Intervallo con due zeri temporali | max Θ₃ | Circonferenza finale |
|---:|---:|---:|---:|---:|
| −0,0100 | 5,00 | 1,70–2,70 | −0,18493 | 3,635 |
| −0,0025 | 5,00 | 1,60–5,00 | −0,24254 | 11,778 |
| 0 | 4,30 | 1,60–4,30 | −0,26882 | 18,625 |
| +0,0025 | 3,45 | 1,60–3,45 | −0,29872 | 18,655 |
| +0,0100 | 2,30 | 1,55–2,30 | −0,41440 | 20,259 |

Con P = 0 non compaiono interfacce. Il caso piano recupera il 357. Non confrontare i valori finali come se fossero simultanei. Il massimo residuo dell'identità nulla, calcolato differenziando il flusso nello spazio e usando le accelerazioni dell'evoluzione, scende da 8,92×10⁻⁷ a 5,98×10⁻⁸ a 3,79×10⁻⁹. È un controllo numerico interno. Il massimo residuo hamiltoniano a 768 è 1,20×10⁻⁷ per arrotondamento superiore. Il segno è deciso anche analiticamente.
