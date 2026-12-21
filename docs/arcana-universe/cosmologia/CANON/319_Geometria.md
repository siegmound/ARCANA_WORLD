# 319 — Due funzioni metriche e numero di orizzonti

Si assume il settore di Einstein minimale del 306, campi statici radiali regolari, nessun bordo interno e r areale monotono. δ è la funzione Φ della proposta, distinta dal campo noetico. Si scrive ds²=−e^(2δ)f dt²+dr²/f+r²dΩ₃², f=1−m/r². Con p=Q′ le variazioni danno

$$m′=(2κ₅²/3)r³(U+f|p|²/2),\quad δ′=(κ₅²/3)r|p|²,$$
$$D_r(e^δ r³fp)=e^δ r³\,grad_K U.$$

D_r include la connessione di K. Per il test K=1, κ₅²=12. Al centro δ(0)=0 fissa il tempo, Q=Q_c+r² grad U_c/8+O(r⁴), m=2U_c r⁴+O(r⁶). Un orizzonte semplice regolare richiederebbe f′p=grad U. Fermarsi a f piccolo non prova tale condizione.

## Un vincolo più forte del 315 per il settore minimale

Il gradiente radiale permette Tʳᵣ diverso da Tᵗₜ, ma lascia **Tᵗₜ=Tᶿᶿ** in componenti miste. Per B=e^(2δ)f/r² e C=r⁵e^(−δ)B′, sottrarre la componente angolare da quella temporale dà

$$C′=-4r e^δ+2κ₅²r³e^δ(T^θ{}_θ-T^t{}_t).$$

Per scalari radiali il secondo termine scompare. La regolarità impone C(0)=0, perciò

$$C(r)=-4∫_0^r s e^{δ(s)}ds<0.$$

Quindi B decresce strettamente per r>0. L'identità si prolunga attraverso orizzonti regolari con δ finita. B parte positivo, può annullarsi al più una volta e non può tornare positivo. Un centro statico regolare, una regione intrappolata e un esterno statico richiederebbero due zeri. Il profilo richiesto è escluso in questa classe indipendentemente da γ. De Sitter con un solo orizzonte resta compatibile. Lo stesso argomento non vale per campi dinamici o dipendenza angolare. Per invertire il segno di C una sorgente addizionale dovrebbe soddisfare κ₅²∫r³e^δ(T^θ{}_θ−T^t{}_t)dr > 2∫r e^δ dr tra il centro e il punto considerato. È un test necessario, non una prescrizione per creare lo stress.

Riferimenti di confronto per la struttura causale degli scalari statici in più dimensioni [Bronnikov e Shikin](https://arxiv.org/abs/gr-qc/0109027) e [Bronnikov, Fadeev e Michtchenko](https://arxiv.org/abs/gr-qc/0212065). La formula qui è espressa direttamente nella coordinata del 306.

## Raccordo del 304

Con la stessa orientazione, simmetria Z₂, tensione pura costante e b=κ₅²σ/6 del 304, ponendo H=√(ȧ²+f), la componente angolare dà H=ba. Quella temporale diventa
$$(ä+f′/2+δ′H²)/H=b.$$
Differenziando la prima lungo un tratto mobile si ottiene ä+f′/2=b²a. Segue δ′H²=0 e quindi Q′=0 nel tratto attraversato se b,a>0. Vale per continuità a un minimo isolato. Non si può riutilizzare il raccordo a tensione costante attraverso una parete statica con gradiente. Una brana ferma o dotata di scambio energetico richiede un'analisi distinta.

## Test numerico indipendente

static.py integra anche I′=r exp δ e confronta C=r³ exp δ(f′+2δ′f−2f/r) con −4I. Dodici dati centrali, due tolleranze, 24 integrazioni DOP853. Massimo di |C+4I|/(1+4I) inferiore a 8,7×10⁻⁹. Le soluzioni esatte x=0 e x=1 riproducono Minkowski e de Sitter. Con x_c=0,99 il punto f=0,02 passa da r=0,98886 e δ=0,01855 a γ=1 a r=0,72637 e δ=1,35064 a γ=8. La seconda funzione è effettivamente dinamica nelle equazioni radiali. Questi raggi sono arresti di calcolo, non orizzonti misurati.
