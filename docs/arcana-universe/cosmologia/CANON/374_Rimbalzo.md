# 374 · v0.3.98 | Un rimbalzo che si arresta

**Controllo matematico indipendente.** Per distinguere l'assenza di un rimbalzo nella simulazione dalla sua impossibilità nelle equazioni, scegliamo sezioni omogenee chiuse S⁴ di raggio A. Questa topologia di controllo non è ricavata dal collasso con direzione periodica. Non si sostituisce alla geometria di ARCANA.

Con x = y = a = 0 le rispettive equazioni restano soddisfatte esattamente. Scriviamo q = φ, p = dq/dτ, H = A'/A, V = q²−2. Il tempo τ è proprio del controllo. La componente temporale di Einstein, la sua evoluzione e l'equazione scalare danno

    H² + 1/A² = κ (p²/2 + q² − 2)/6
    H' = 1/A² − κp²/3
    q' = p
    p' = −4Hp − 2q.

A H = 0 serve V > 3p²/2 per un rimbalzo con H' positivo. In geometria piatta o aperta H' = k/A² − κp²/3 ≤ 0 con k = 0 o −1. In questa riduzione isotropa il termine di curvatura positiva è essenziale. Non abbiamo aggiunto alcuna forza.

## Prova numerica

Tutte le corse iniziano con H negativo. Scegliamo il prodotto cartesiano q ∈ {2,3,4,5}, p ∈ {−1,0,1}, H ∈ {−0,01,−0,001,−0,0001}. A è fissato dal vincolo. Questa griglia esplora la vicinanza al rimbalzo e non rappresenta una distribuzione cosmologica. Nessun dato è estratto dal nucleo.

DOP853 con passi massimi 0,01 e 0,005, tolleranze relativa 10⁻¹¹ e assoluta 10⁻¹³. Arresto al primo H = −0,1 oppure a τ = 10. I 36 casi danno gli stessi esiti nelle due repliche. Il residuo assoluto massimo del vincolo ai passi accettati è sotto 2×10⁻¹⁶. I tempi degli zeri e gli incrementi logaritmici concordano entro 10⁻⁹.

| Esito nella finestra | Casi |
|---|---:|
| Nessun cambio di segno rilevato | 15 |
| Contrazione, espansione, nuova contrazione | 21 |
| Espansione ancora in corso al termine | 0 |

Il maggiore incremento tra i due zeri è ln(A₂/A₁) = 0,00643587, circa +0,646% in raggio. Si ottiene per (5,1,−0,0001) con zeri a 0,002784 e 0,794863. Non è un limite universale. Il file closed.csv riporta entrambe le repliche. Gli zeri sono trovati per eventi, senza imporre il segno successivo.

## Perché il ramo non può restare in espansione

Supponiamo H ≥ 0 da un certo istante per tutto il futuro. Con z = 1/A abbiamo z' = −Hz ed E = p²/2 + q² − 2 con E' = −4Hp². Il vincolo impone E ≥ 0. Pertanto q, p, H e z restano limitati e il sistema polinomiale ammette continuazione futura. E e z convergono per monotonia. Traslando il tempo lungo una successione tendente all'infinito, la compattezza e la dipendenza continua producono una traiettoria limite su cui E e z sono costanti. Il vincolo e H ≥ 0 rendono costante anche H.

Se H > 0 sulla traiettoria limite, E' = 0 impone p = 0 e quindi q = 0. Questo dà E = −2, impossibile. Se H = 0, H' = 0 impone p² = 3z²/κ costante. Un p costante diverso da zero renderebbe q illimitato. Con p = 0 si ricade nella contraddizione precedente. Nessuna traiettoria limite è possibile.

**Conclusione.** Ogni intervallo espansivo in questo sottosistema chiuso torna a incontrare contrazione. La prova non implica collasso finale, non esclude altri cicli e non copre il sistema disomogeneo a quattro campi. Un rimbalzo transitorio non basta a fondare una cosmologia figlia.
