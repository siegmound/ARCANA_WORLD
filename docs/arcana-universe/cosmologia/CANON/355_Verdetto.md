# 355 · Espansione indotta e decisione

## Vincolo statico

Per il fondo Einstein-scalari B con Ric₄ = 3h g₄, A″ = −k|Q′|²/3 − h e^(−2A). Su un cerchio liscio e periodico, integrando,

    h = −k ∮ |Q′|² dχ / (3 ∮ e^(−2A) dχ).

Con k positivo e profilo non costante h è negativo. Il risultato numerico è −0,002853091095 e sulla parete h e^(−2A) ≈ −0,002847596. Lo scarto fra calcolo diretto e integrale è sotto 10⁻¹⁰. È esclusa una sezione de Sitter in questa classe statica. Il segno di h da solo non determina l'espansione di un volume dinamico.

## Collasso

In collapse.py seguiamo lo zero di x già presente nel semicerchio positivo, con l'altro ottenuto per simmetria. Estendiamo la ricerca oltre la finestra u < 1,35 del cap. 348. La coordinata conforme u della parete varia fra 1,68281 e 1,68903 e non coincide con la distanza propria χ. Il selettore identifica un'inversione di x. Nel tempo non garantisce da solo un massimo di energia o una traiettoria di materia.

Usiamo 11 raggi da 0,8 a 1,30 e 29 tempi armonici da 0 a 1,40 a passo 0,05. Per ogni griglia troviamo una radice per campione nel semicerchio esaminato. La norma quadrata del gradiente di x supera 0,91, quindi la parete è di tipo tempo. Per la normale alle fette temporali proiettata sulla parete e normalizzata come nel cap. 348, θ₃ = Hℓ + 2HΩ misura il tasso di variazione del volume proprio locale. I primi 11 valori sono compatibili con zero. Tutti i 308 successivi sono negativi, con intervallo finale da −0,38547 a −0,19511. Nessuna espansione rilevata per questa famiglia di osservatori.

Il confronto fra N = 320 e 256 e la variante del bordo esterno a 256 dà differenze massime in θ₃ inferiori a 1,4×10⁻⁸. I residui locali H, M e GH nell'anello 0,75 ≤ r ≤ 1,38 sull'intero cerchio restano sotto 0,00026. Le difficoltà centrali del cap. 344 rimangono. Questi controlli locali non certificano la soluzione globale o l'estensione oltre la finestra simulata. I tre file *_wall.csv sono confronti dello stesso esperimento.

## Esito e prossimo test

Candidato mantenuto per la parete larga isolata. La stabilità del sistema compatto gravitante è aperta. Non elevare a legge la localizzazione materiale, la nascita spontanea della parete o la formazione di un universo figlio.

Per la v0.3.92 partire da dati periodici senza pareti e con avvolgimento nullo, risolvere i vincoli iniziali e confrontare con il controllo a un avvolgimento. Dove X > 0 misurare ∮(x dy − y dx)/(2πX). Un cambiamento netto richiede un passaggio per X = 0 o una perdita di regolarità. Una coppia di pareti può invece avere carica totale nulla. Tracciare quindi anche gli zeri di x, i picchi di energia, la loro separazione propria e la persistenza sotto raffinamento. Non inserire una coppia già formata nei dati di prova. Separare sempre la verifica gravitazionale da quella del Portal.

## Contesto scientifico

* [Gibbons, Kallosh e Linde, Brane World Sum Rules](https://arxiv.org/abs/hep-th/0011225) per i vincoli integrali su direzioni compatte.
* [Bazeia e Gomes, Bloch Brane](https://arxiv.org/abs/hep-th/0403141) per il contesto delle pareti a due campi.

I valori numerici sono esperimenti ARCANA e non risultati osservativi.
