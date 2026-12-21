# 332 — Verdetto della v0.3.83

**CANDIDATE. La compattificazione del 329 resta un candidato locale. La sua sufficienza per regolarizzare il nucleo è confutata dall'inserimento esatto del 330.** Nei test non lineari del 331 non si osserva un rimbalzo. Nessun aggiornamento normativo di 00–329, di WorldSim o delle leggi SEALED.

## Come leggere i risultati

215 tentativi, 8 dati senza radice reale, 207 integrazioni, di cui 194 arrivano al raggio di controllo rispettando la soglia di audit e 13 perdono affidabilità prima. Le 194 serie coprono 50 configurazioni iniziali distinte. I conteggi comprendono ripetizioni per griglia e raggio finale. Usare validity.csv per identificare gli intervalli ammessi. Le righe di runs.csv, stress.csv e refine.csv sono riepiloghi grezzi. Un esito reached indica solo che il solutore è giunto al punto richiesto. Per una serie cut utilizzare solo i primi validSamples campioni del relativo caseNNN.csv. Non estrapolare a zero i casi perturbati.

138 integrazioni principali su tre coppie (k,r_h) e dieci famiglie di dati. Griglie periodiche dispari da 65 a 257, metodo spettrale in u e DOP853 in tempo, con tolleranze relativa 2×10⁻¹⁰ e assoluta 2×10⁻¹². Dopo le prove principali si è aggiunta la sfida con φ iniziale non nullo per mettere alla prova l'argomento basato sul segno di V. 48 tentativi, 29 verifiche supplementari fino a 1025 nodi. La soglia di audit 0,01 su entrambi i vincoli è un filtro numerico sui campioni accettati. Ogni residuo è normalizzato con 1 più la somma dei moduli dei gruppi di termini implementati in interior.py. Non è il cutoff della teoria.

Il controllo esatto a u=0 dà errore relativo massimo su K₅ inferiore a 2,2×10⁻⁸ e scarto assoluto sul tempo proprio finale sotto 3,4×10⁻¹¹. Per 18 confronti principali al raggio 0,01 fra 129 e 257 nodi la massima differenza relativa sul massimo finale di |K₅| è 7,52×10⁻⁵ circa. Per tre casi forti tra 513 e 1025 nodi è 1,11×10⁻⁵ circa. Nei casi validi i bilanci integrati I e J hanno scarto assoluto massimo inferiore a 3,5×10⁻⁵. Non sono stime dell'errore fisico oltre il cutoff.

## Dati principali

Estremi sui dieci profili di ciascun gruppo a 129 nodi, arresto quando il minimo raggio corretto raggiunge 0,01. La circonferenza è divisa per quella di equilibrio, l'area per quella iniziale e l'amplificazione è il rapporto dei massimi spaziali di |K₅| al termine e all'inizio.

| Gruppo | Circonferenza finale | Area finale | Amplificazione |
|---|---:|---:|---:|
| A, r_h=1 | 0,808–1,307 | 0,000156–0,002114 | 6,99×10¹⁰–2,73×10¹¹ |
| B, r_h=1 | 0,725–1,298 | 0,000134–0,000209 | 2,15×10¹¹–3,29×10¹¹ |
| B, r_h=10 | 0,846–1,181 | 0,000135–0,000226 | 1,88×10¹¹–3,16×10¹¹ |

Per tutte le serie valide la massima velocità logaritmica propria delle sfere e la massima espansione avvolta campionate restano negative. La prima sezione che raggiunge il criterio non coincide con l'intera superficie. Nelle sfide più anisotrope altre sezioni raggiungono ancora circa 0,36 al medesimo istante. Il tempo osservato non certifica la stabilità del radion per tempi arbitrari.

## Perdita della protezione del giro

Nel gruppo B con r_h=10, φ iniziale 1,25, amp=0 e speed=1, il numero di giri passa da +1 a −1. A u pari a un quarto del periodo x si annulla per parità e y attraversa lo zero. Lo stesso accade nel punto opposto. Il tempo secondo l'orologio a u=0 è 7,7098018, 7,7098021 e 7,7098023 rispettivamente a 65, 129 e 257 nodi, casi 320, 322, 324. Alla risoluzione più alta l'errore di parità massimo in x in quel punto è inferiore a 1,6×10⁻¹¹. L'inversione dell'orientamento implica il passaggio attraverso il modulo nullo nel limite simmetrico. Non equivale alla perdita permanente del giro in valore assoluto. Con φ=1,5 e speed=0 si trovano più attraversamenti, casi 321, 323, 325. Questi dati forti non costituiscono una misura di decadimento spontaneo del fondo.

## Decisione

Non selezionare un nuovo valore di γ o Λ₅ sulla base di queste prove. La soluzione esatta trasporta il termine di Weyl divergente per qualunque profilo regolare del tipo 327. L'identità J non dipende dal potenziale. La sopravvivenza della circonferenza non garantisce la regolarità gravitazionale. Non sono testati il collasso da un esterno non intrappolato, le instabilità con dipendenza da z, la formazione di un orizzonte localizzato S³, la materia di brana o una teoria ultravioletta. Un test successivo discriminante richiede rompere la traslazione in z, risolvere i vincoli con dati esterni e distinguere i due tipi di orizzonte. Non è stata dimostrata un'impossibilità universale in ARCANA.
