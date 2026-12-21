# 362 · Risoluzione del centro e verifica della curvatura

v0.3.94 · CANDIDATE. Proseguimento diagnostico del collasso radiale del cap. 344. Il ramo B è un modello di ricerca e la v0.3.73 resta il riferimento ratificato. Non è stato aggiunto alcun operatore all'azione.

## Dati e griglie

Usiamo il risolutore armonico 5D di BHC88 con la stessa parete preesistente, c = 8, w = 0,30, κ = 0,01 e lo stesso potenziale. La coordinata compatta u ha periodo P. La mappa applicata in ciascuna direzione di griglia s è s − ε sin(2πs/P) P/(2π). Il rapporto fra passo centrale e passo nominale è 1−ε al limite. Rispetto a ε = 0,20 usiamo ε = 0,60, dimezzando il passo centrale a N fissato. È un raffinamento spaziale statico. I passi non vengono spostati in funzione della soluzione.

* Quattro griglie N = 128, 192, 256, 320 e una replica a 192 con N/8 celle radiali aggiunte al bordo. Stessa parità cartesiana al centro, stessa regola temporale RK4 con limite Δt ≤ 0,22 (1−ε)P/N. Uscite ogni 0,05.
* Un sesto calcolo a 192 usa limite 0,16 e uscite ogni 0,025 fino a 1,30. Nel codice ext = 2 identifica questa prova, senza allargamento del bordo.
* Due controlli con ε = 0,20 a 256 e 320 dai dati del 344. Il confronto con il nuovo campionamento è a pari coordinata armonica e dati continui iniziali.

Il centro è r = u = 0. Le tabelle riportano H e M normalizzati come in BHC88/diag.py e il residuo armonico GH in valore assoluto. Si prende il massimo dei tre per ciascuna palla coordinata di raggio 0,05 / 0,10 / 0,20 / 0,30 con distanza periodica in u. Il confronto con una soglia comune è un criterio numerico in unità di simulazione, privo di significato universale. Un piccolo residuo locale non certifica l'intero dominio di dipendenza. Il programma di evoluzione restituisce 3 quando una verifica di positività della metrica spaziale o del lapse al quadrato fallisce in uno stadio. Questo arresto da solo non classifica una singolarità.

## Due stime dell'invariante K = R_abcd R^abcd

La prima via usa le identità di Gauss e Codazzi e le equazioni di Einstein per le componenti elettriche, come in BHC88/diag.py. La seconda usa il getto locale della metrica direttamente, senza sostituire le derivate temporali seconde tramite il tensore di materia. Entrambe condividono la stessa evoluzione.

All'origine, per simmetria sotto rotazioni ordinarie e riflessione in u, bastano quattro componenti sezionali ortonormali. Indichiamo con x una direzione cartesiana ordinaria, con y un'altra e con U la direzione extra. tx, tu, xx e xu nelle tabelle indicano R₀ₓ₀ₓ, R₀ᵤ₀ᵤ, Rₓᵧₓᵧ e Rₓᵤₓᵤ. Quindi

    Kdiretto = 4 (3 tx² + tu² + 3 xx² + 3 xu²)
    Ric(n,n) = 3 tx + tu.

Le derivate spaziali sono interpolate in r² e u² con parità esplicita, dividendo prima i campi dispari per la coordinata corrispondente. Usiamo quattro raggi positivi e il centro più quattro vicini in u. Per le derivate seconde temporali si differenziano le velocità memorizzate su sette tempi. In coordinate cartesiane gᵢⱼ = A δᵢⱼ + (g_rr − A) xᵢxⱼ/r², con A coefficiente di r²dΩ². Il test isotropy misura |g_rr/A−1| estrapolato all'origine. La cancellazione delle parti singolari richiede regolarità di questo rapporto e le appropriate parità. Una discrepanza piccola ai tempi risolti non garantisce continuità in un limite futuro.
