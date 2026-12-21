# 335 — Limite statico e verdetto della v0.3.84

**CANDIDATE. Intrappolamento localizzato supportato numericamente. Nucleo statico regolare escluso nelle ipotesi sotto. Stabilizzazione dinamica non dimostrata.** Nessuna modifica delle leggi SEALED o promozione dei candidati.

## Esclusione analitica indipendente dal calcolo numerico

Si consideri una regione interna statica con metrica −N²dt²+g, N>0 all'interno, sezione spaziale compatta regolare, nessuna sorgente di bordo e soli eventuali bordi su orizzonti regolari a N=0. Si richiedono campi statici lisci e termini di bordo nulli nelle integrazioni seguenti. N indica qui il lapse. Non si presume simmetria sferica, né invarianza lungo la quinta dimensione.

1. Per ogni scalare Q vale Dᵢ(N DⁱQ)=N ∂_Q V. Moltiplicando per φ e integrando, si ha ∫N[|Dφ|²+(2+X/2)φ²]=0. Per a il coefficiente è 3+X/2. Quindi φ=a=0.
2. Segue Dᵢ(NDⁱX)=2N[|Dx|²+|Dy|²+2XU₀′(X)+y²]. Moltiplicare per max(X−1,0) e integrare. A sinistra resta −∫_{X>1} N|DX|². A destra l'integrando è strettamente positivo ovunque X>1 perché U₀′=24(X−1)(X−3/8). Perciò X≤1.
3. Su [0,1] il massimo di U₀ è 189/128 a X=3/8. Poiché y²≤1, il potenziale totale soddisfa V≤189/128+1/2−2=−3/128.
4. L'equazione tt di Einstein dà Δ_g N=−(2k/3)VN. Moltiplicando per N si ottiene

       −∫ |DN|² = −(2k/3) ∫ VN² > 0.

È una contraddizione. La dimostrazione vale per il potenziale del 333 e k positivo. Dipende dal segno e dai coefficienti scelti nel candidato B. Non costituisce un divieto universale del canon. Restano fuori regioni non compatte o con flusso di bordo, campi dipendenti dal tempo, geometrie solo stazionarie e nuclei dinamici. Non identifica la superficie marginale interna del 334 con un orizzonte di Killing.

## Decisione

Nel caso c=8 la circonferenza sul primo anello si riduce del 3,2% rispetto al dato iniziale già dilatato, mentre i massimi dei moduli di C² e K₅ crescono di fattori 2,12 e 13,32. Nessun arresto osservato nella finestra accettata. I dati non dimostrano né una singolarità né un rimbalzo successivo. Non si deduce un universo figlio.

La prossima verifica utile consiste nel ripetere gli stessi dati del 333 con evoluzione iperbolica in gauge armonica generalizzata e raffinamento presso asse e zero di x+iy. Confrontare a tempi propri e raggi geometrici corrispondenti, controllare le componenti di marea in un riferimento trasportato e cercare anche superfici avvolgenti deformate. Per accettare un nucleo dinamico servono prolungamento regolare oltre la fase di crescita, controllo dei vincoli al raffinamento e persistenza sotto perturbazioni. Non basta la sopravvivenza del cerchio.
