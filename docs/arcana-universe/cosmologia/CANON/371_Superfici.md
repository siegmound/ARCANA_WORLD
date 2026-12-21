# 371 · v0.3.97 | La frontiera della regione intrappolata

**Risultato numerico nel modello del capitolo 333.** Riprendiamo il collasso a parete iniziale, ampiezza 8, senza inserire un orizzonte o una condizione di rimbalzo. Il tempo armonico t non coincide con il tempo proprio centrale del capitolo 370.

Cerchiamo superfici chiuse S³ descritte da (r,u) = h(χ)(sin χ, cos χ) attorno al centro, con u periodica e h = Σ cⱼ cos(2jχ). Il coefficiente c₀ è il raggio coordinato medio. La simmetria esclude famiglie disassate. Con n normale futura unitaria alla fetta, s normale spaziale esterna, ℓ tangente meridiana unitaria, γ metrica spaziale, P = ½ Lₙγ e R raggio areale delle orbite S², poniamo

    θ± = 2 n(ln R) + P(ℓ,ℓ) ± [2 s(ln R) − s·Dℓℓ]
    A₃ = 4π ∫₀^π R² |d(r,u)/dχ|γ dχ.

La superficie marginale soddisfa θ₊ = 0 e θ₋ < 0. Le due espansioni sono negative nel tratto intrappolato. L'area propria confronta superfici diverse nel tempo. Non segue una particella.

## Comparsa e separazione

Abbiamo ripetuto i primi 0,05 con uscite ogni 0,0025 su N = 256 e 320. I cambi di segno a χ = 0,78 per sfere tra 0,12 e 1 inizializzano il risolutore a 10 modi. Fino a 0,0125 non trova la coppia. A 0,015 la sfera di raggio 0,51 ha massimi angolari θ₊ ≈ −0,002494 e θ₋ ≈ −0,06838 su N = 320, controllo distinto dalla ricerca degli zeri.

| t | c₀ interno | c₀ esterno |
|---:|---:|---:|
| 0,015 | 0,48233 | 0,53644 |
| 0,050 | 0,38549 | 0,63981 |
| 0,400 | 0,16213 | 0,91415 |

Per localizzare la possibile coalescenza risolviamo F = θ₊ = 0, (∂F/∂c)v = 0, v₀ = 1 su quattro istanti interpolati fra 0,010 e 0,0175. Le due griglie con 5 e 8 modi danno t ≈ 0,01335 e c₀ ≈ 0,50922. Il residuo massimo del sistema è inferiore a 2×10⁻⁶. La dispersione fra griglie non stima l'intero errore temporale. Non abbiamo dimostrato l'unicità della biforcazione o la prima comparsa in ogni foliazione.

## Ramo esterno

Su 25 tempi da 0,20 a 1,40, con 6 e 12 modi, tre configurazioni di griglia e 800 angoli di verifica, max |θ₊| < 4×10⁻⁶, max θ₋ < −0,62. Spostando h di ±0,005 il segno di θ₊ passa da negativo a positivo. Il massimo di h cambia meno di 5×10⁻⁷ tra griglie a pari modi. L'area cresce da 83,637 a 89,650. Si tratta di una verifica radiale, non dello spettro di stabilità completo.

Per F = ρ − h con ρ² = r² + u², la velocità normale rispetto alla fetta è (∂ₜh + βⁱ∂ᵢF)/(α |DF|γ). Fra 0,30 e 1,30 su 400 angoli, spline e differenze centrate di ordine 2 e 4 danno valori superiori a 1,00138. Il tubo risulta spaziale nel campione. Nessun segnale lo percorre a quella velocità. Il ramo interno è seguito solo fino a 0,40. Non identifichiamo la superficie più esterna globale né un orizzonte degli eventi.

Metodo e limiti delle superfici marginali [Andersson, Mars e Simon](https://arxiv.org/abs/gr-qc/0506013). Dati in birth*, fold, *_mots e *_velocity.
