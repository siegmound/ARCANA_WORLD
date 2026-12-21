# 339 — Test di massima compressione

Candidato B dei capitoli 333 e 336, c=8 con controlli 7,6 e 8,4. Si cercano un minimo positivo del volume e la successiva espansione con forze mareali finite. Non si aggiungono sorgenti. La regione di prova non è presupposta omogenea. I valori sono adimensionali.

## Volume in caduta libera

Una cella di coordinate può restringersi per scelta del gauge. Al centro di simmetria la normale alla fetta coincide con la geodetica centrale. Gli assi ortonormali tangenti alle tre dimensioni ordinarie e al cerchio sono preservati per simmetria lungo questa linea. I campi di separazione infinitesima di geodetiche vicine, lanciate ortogonalmente alla fetta iniziale P=0, soddisfano

    A″ = −E_r A       B″ = −E_u B
    A(0)=B(0)=1       A′(0)=B′(0)=0
    J₃=A³             J₄=A³B         θ=3A′/A+B′/B.

Le derivate sono in tempo proprio τ, E_i=R_nini in base ortonormale. B è una separazione locale e non la circonferenza globale. Le maree sono ricostruite da Gauss ed Einstein come nel 334. Si integra con spline cubica e RK adattivo. Il confronto 3E_r+E_u con Ric(n,n) ha scarto relativo massimo sotto 0,02% nel tratto condiviso. I controlli sintetici usano A=(1−τ)^(1/4) e A=cosh τ per verificare sia contrazione sia inversione. Sono test dell'integratore, non soluzioni proposte per il canon.

| τ | A | B | J₄ | θ | K₅ centrale |
|---:|---:|---:|---:|---:|---:|
| 0 | 1 | 1 | 1 | 0 | 39,07 |
| 0,4131 | 0,86828 | 0,86829 | 0,56839 | −3,209 | 172,03 |
| 0,4652 | 0,82830 | 0,82831 | 0,47071 | −4,084 | 316,88 |
| 0,5082 | 0,78860 | 0,78862 | 0,38676 | −5,101 | 593,89 |
| 0,5852 | 0,69557 | 0,69559 | 0,23408 | −8,428 | 3137,57 |

A τ≈0,5852 sulla griglia 320 risulta J₄=0,23411. Le due perturbazioni del 5% hanno J₄ ancora decrescente fino a τ≈0,478 e 0,538 rispettivamente. Le finestre più brevi non autorizzano un confronto tardivo fra ampiezze. Si misura una famiglia locale di geodetiche, non il volume globale di un universo.

## Raggi nulli

Sul tempo armonico t=0,15 si scelgono le due normali n±s alla S³ con r=0,51 sin α, u=0,51 cos α. Per orbite S² a momento angolare nullo si integrano 80 e 160 angoli di lancio per verso, escludendo i poli esatti. Il momento spaziale iniziale è ±s_i. Il sistema hamiltoniano usa w²=γ^ij p_i p_j,

    dxⁱ/dt = α_lapse γ^ij p_j/w − βⁱ
    dpᵢ/dt = w/(2α_lapse) (∂ᵢg_ab) vᵃ vᵇ
    v=(1,dx/dt)       dλ/dt=α_lapse/w.

rays.py interpola il metrico con Hermite nel tempo, polinomi di grado cinque nelle due coordinate di griglia e regola della catena. RK4 con passi 0,01 e 0,005. Per ogni raggio, l'elemento di area è proporzionale a r² g_AA volte la norma spaziale della derivata della posizione rispetto all'angolo di lancio. La sua derivata logaritmica rispetto al parametro affine dà Θ. Il vincolo nullo è imposto per costruzione. Per il controllo si raffina l'integrazione e si confrontano le aree su due metriche numeriche. Non sono due codici indipendenti.

| Verso iniziale | max Θ iniziale | max Θ finale | area finale / iniziale |
|---|---:|---:|---:|
| Esterno | −0,314 | −0,968 | 0,58059 |
| Interno | −0,405 | −4,225 | 0,41964 |

A t=0,95 le due famiglie restano convergenti. Nessuna caustica risolta, nessuna area che ritorni crescente. Gli scarti sulle aree relative sono inferiori a 0,0001 tra le varianti verificate. Il tempo proprio centrale etichetta la fetta nel grafico, non il parametro affine dei raggi. I risultati riguardano il fronte campionato e non identificano l'orizzonte degli eventi.
