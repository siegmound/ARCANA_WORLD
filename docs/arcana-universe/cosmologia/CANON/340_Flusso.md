# 340 — Flussi e risoluzione

## Contabilità locale

Il volume di controllo è r≤0,6 e |u|≤0,3 in coordinate armoniche. I bordi sono coordinati, non a raggio areale costante. Misuriamo l'energia della materia vista dalle normali n alle fette. Include il potenziale e il fondo. Non è una massa ADM. Con j_i=−π·D_iQ, ρ=T_nn e S lo stress spaziale,

    E=∫√γ ρ
    Fⁱ=√γ(α jⁱ−βⁱρ)
    W=∫√γ(−α P_ij S^ij−jⁱ∂ᵢα)
    ΔE=∫W dt−∫Fⁱ dΣᵢ dt.

Si integrano il fattore angolare 4π, entrambi i lati in u con la simmetria di riflessione, spline spaziali e Simpson nel tempo. Positivo indica flusso uscente. Al termine condiviso t=0,95 la griglia 320 dà le quantità cumulative seguenti.

| Contributo | Valore |
|---|---:|
| Energia iniziale | 24 317,55 |
| Energia finale | 46 587,06 |
| Flusso lungo u rispetto alle normali | +744,74 |
| Correzione del bordo dovuta allo shift lungo u | −2 324,55 |
| Flusso netto lungo u sul bordo coordinato | −1 579,82 |
| Flusso radiale netto | −659,54 |
| Termine geometrico integrato W | +20 030,33 |
| Residuo di bilancio | −0,18 |

Lo shift cambia il segno del flusso sul bordo coordinato. Una parte dell'energia scorre localmente verso |u| maggiore per gli osservatori normali, ma ciò non svuota il volume di controllo. La quinta dimensione è periodica e non fornisce uno scarico verso l'infinito. Non si attribuisce al campo gravitazionale un'energia locale positiva, né si deduce un flusso invariante attraverso l'orizzonte. L'errore cumulato assoluto sul tratto comune è sotto 10⁻⁴ dell'energia iniziale in entrambe le griglie.

## Raffinamento

Sono state rieseguite da zero le evoluzioni armoniche su 256 celle con ε=0,55 e 320 con ε=0,35, oltre ai controlli su 192. Il criterio del 336 resta H, M e GH tutti sotto 0,01. Gli stati salvati ogni 0,05 arrivano fino a t=1 per le griglie fini. La finestra condivisa termina a t=0,95. La prima griglia passa ancora a t=1. Non è usato il punto isolato.

Un'ulteriore esecuzione applica durante il calcolo un cambio globale di griglia quando K₅ centrale supera 100. È una soglia di risoluzione scelta per il test, senza significato fisico. A t=0,45 si passa da 192 con ε=0,35 a 256 con ε=0,55 interpolando tutte le variabili con spline, parità all'asse e periodicità. I vincoli sono misurati prima e dopo senza proiettarli. Si tratta di un singolo raffinamento globale adattivo, non di AMR locale ricorsivo. Nel tratto accettato fino a t=0,80 lo scarto massimo relativo di K₅ rispetto alla griglia 256 fissa è 0,2493%. A t=0,85 il residuo GH supera la soglia e il campione è escluso. L'operazione non estende l'intervallo attendibile. Il dominio conserva il bordo esterno del 336, senza prova di indipendenza globale dal bordo.
