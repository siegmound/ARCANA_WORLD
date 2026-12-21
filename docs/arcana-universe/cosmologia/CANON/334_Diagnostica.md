# 334 — Intrappolamento, Weyl e topologia

## Finestra di misura

17 evoluzioni principali e 16 di confronto. results.csv e unfiltered.csv includono anche le code scartate. validity.csv registra il prefisso consecutivo con determinante della metrica di base positivo e massimi dei due residui normalizzati inferiori a 0,01 in r<1,4. Soglia diagnostica scelta nell'analisi, non errore certificato. diag.py ricostruisce i vincoli di Gauss e Codazzi. Il denominatore locale norm0 somma 1 e i moduli dei contributi geometrici indicati nel codice. firstTrapped richiede un margine di 0,01 su entrambe le espansioni ai tempi campionati ogni 0,1.

Per c=8 a N=512 i residui a t=0,5 valgono 0,00558 e 0,00342, peggiori che a 384 (circa 0,00218 e 0,00144). A t=0,6 raggiungono 0,0342 e 0,0213. Si esclude quel campione anche se griglie meno fini passano. Senza filtro il prefisso a 512 termina a 0,2. L'intrappolamento precoce è più affidabile dell'evoluzione tardiva. Nessuna convergenza uniforme dimostrata.

## Diagnosi locale di collasso

Per la normale spaziale unitaria s si calcola Θ±=tr_superficie P ± div s. Le superfici r=ρ sin α, u=ρ cos α chiudono le orbite S² ai poli e hanno topologia S³ per 0<ρ<D/2. Si provano 124 raggi da 0,12 a 1,35 a 160 angoli. A c=8, N=512 e ρ=0,51, i massimi di Θ+ e Θ− passano da (+0,03386, −0,03182) a (−0,20358, −0,28119) a t=0,1. Senza filtro si ottiene (−0,20348, −0,28119). A N=384 si osserva intrappolamento anche per c=4 a 0,2 e c=6,10 a 0,1. Non è una misura del tempo esatto di formazione.

mots.py risolve Θ+=0 per grafici riflessi ρ(α)=Σ a_j cos(2jα) con 8 e 16 coefficienti e verifica il residuo su 401 punti. A c=8, N=512, 16 termini, da t=0,1 a 0,5 il massimo residuo assoluto è inferiore a 0,000566 e Θ− resta negativa. Il raggio equivalente (Area/2π²)^(1/3) scende da 1,5284 a 0,7314 sul ramo interno e sale da 1,6035 a 1,6381 su quello esterno. Il raggio coordinato esterno arriva a circa 1,017, ben sotto D/2.

Nessun cilindro a r costante S²×S¹ risulta intrappolato nella scansione valida c=8. Forme avvolgenti deformate non escluse. Le superfici marginali dipendono dalla foliazione. Non è dimostrato che quella esterna sia la più esterna possibile, né che l'interna sia un orizzonte di Cauchy. Per il confronto geometrico con dati iniziali 5D in direzione compatta si veda Sorkin e Piran, https://arxiv.org/abs/hep-th/0211210 . Il modello e i calcoli qui sono specifici di ARCANA.

## Curvatura e cerchio

Gauss e Codazzi danno le componenti spaziali e miste del Riemann 5D. Le equazioni di Einstein chiudono quelle con due normali temporali n. Si usano le contrazioni lorentziane

    K₅ = R_ijkl R^ijkl − 4 Σ(R_nijk)² + 4 Σ(R_ninj)²
    C² = K₅ − (4/3) Ric_AB Ric^AB + R₅²/6

con somme in base spaziale ortonormale. I massimi dei moduli possono essere in punti diversi. La cancellazione vicino all'asse impedisce di leggere Cnear come misura precisa del valore centrale. Per c=8, N=512, la lunghezza è l'integrale di √g_uu sul primo anello radiale diviso per L.

| t | max abs C² | max abs K₅ | lunghezza / L |
|---|---:|---:|---:|
| 0 | 6,0763 | 39,050 | 2,1165 |
| 0,1 | 6,2483 | 41,300 | 2,1138 |
| 0,3 | 7,8600 | 72,895 | 2,0928 |
| 0,5 | 12,8936 | 520,273 | 2,0487 |

A N=384 l'ultima coppia è 12,8926 e 519,311. Il cerchio resta esteso mentre la curvatura cresce. Non si può attribuire la crescita di K₅ al solo Weyl né inferire una divergenza a tempo finito.

## Avvolgimento del campo

report.py somma gli incrementi principali di fase di x+iy lungo u e attorno alle celle, poi cerca gli zeri con spline bicubiche. A t=0,4 il numero di giri è 1 vicino all'asse e sul bordo della regione analizzata. A 0,5 vale rispettivamente 2 e 1. Uno zero interpolato di indice −1 nel piano orientato (r,u) appare a u≈0, r=0,26073274 a N=384 e 0,26073323 a 512. La sottile differenza fra griglie non stima l'intero errore. È una possibile riorganizzazione locale del campo, da replicare con altra formulazione. Il dominio spaziale mantiene il cerchio per costruzione. Nessuna prova di un cambiamento topologico dello spaziotempo.
