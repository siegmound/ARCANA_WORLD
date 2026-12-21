# 351 — La forza di un singolo mediatore

Il test è una condizione cinematica per una sonda ipotetica del bulk, non la promozione della materia ordinaria a campo 5D. Si riprendono le superfici temporali φ=costante con i tre tassi positivi del 348, le velocità W ottenute proiettando la normale armonica e la normale spaziale unitaria N orientata lungo ∇φ. Vale Wφ=0 e Nφ=√(∇φ·∇φ)>0. Si usano unità adimensionali del 333.

## Condizione necessaria

Derivando Wφ=0 lungo la stessa traiettoria,

    0 = Hess φ(W,W) + (Nφ) g(N,∇_W W).

Per una risposta normale della sola forma a_N=−α(φ) Nφ segue

    α_richiesta = Hess φ(W,W)/(Nφ)².

Il segno dipende dalla convenzione scelta. Un termine di massa di sonda −∫m(φ) ds darebbe α=d ln m/dφ. Questa è un'interpretazione condizionale della risposta, non un'identificazione con c_T/Λ_T. Una forza può essere sufficiente a seguire la superficie e insieme instabile rispetto a spostamenti normali. La verifica precede la prova di stabilità. Inoltre un'interazione lineare con coefficiente costante non ha un minimo locale su un livello regolare di φ quando viene considerata da sola. Nel sistema reale possono intervenire altri operatori, accelerazioni e correnti.

## Ricostruzioni indipendenti della derivata temporale

stress.py usa le derivate spaziali e il campo di velocità della metrica. Si calcola Hess φ(n,n) dalla Klein–Gordon con termine (2+X/2)φ. cross.py ricalcola il tensore covariante nella base di coordinate con ∂ₜ²φ dalla differenza centrata di ordine quattro delle velocità salvate, senza usare quell'equazione di campo per la derivata seconda. Sui 1 239 eventi iniziali la differenza relativa massima è inferiore a 5,3×10⁻⁶. I controlli condividono la geometria e non rappresentano due misure fisiche indipendenti.

## Seguire lo stesso livello

Dei 1 239 eventi iniziali di φ, 712 mantengono i tre tassi positivi all'uscita successiva. Sono coppie di campioni correlati, non brane indipendenti. La differenza fra le uscite è Δt=0,05 in tempo armonico. La variazione effettiva di φ lungo le coppie è minore di 2,4×10⁻¹⁰ in valore assoluto. Confrontando i due α richiesti sulla stessa curva si misura

    δ = |α₁−α₀| / |α₀|.

La mediana è 70,95%, il minimo 29,65% circa. In tutte le 712 coppie il cambiamento supera dieci volte la dispersione stimata confrontando i due reticoli e i due passi del tracciamento. Restano 609 coppie imponendo |v|<0,90 a entrambe le uscite, con mediana 70,48%. Il limite di velocità è solo un controllo di sensibilità. Non è un parametro della teoria. Le accelerazioni estreme vicine al cono nullo non sono usate per calibrare una forza.

Una risposta regolare dipendente solo dal valore di φ non riproduce questi dati a precisione numerica. Per una particella vincolata a un livello con velocità tangenziale diversa da W, il termine Hess φ cambia. Il risultato non esclude una dipendenza da altri campi, dai gradienti, dall'ambiente o dal moto, né sostituisce una teoria di confinamento. Nel grafico i punti rossi hanno almeno una velocità |v|≥0,90, i verdi restano sotto. La diagonale è l'uguaglianza dei moduli. La ricostruzione dà segno negativo per α agli avvii di φ nella convenzione indicata.
