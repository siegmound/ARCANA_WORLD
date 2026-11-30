# Strategia di selezione dei provider termodinamici

La qualifica SLB2011 R13 resta legata all'identità del provider, ai sei inventari ridotti con il loro sidecar, alla convenzione Fe(II) e ai 30 punti effettivamente misurati. Gli scarti tra assemblaggio congelato e riequilibrato misurano il costo del congelamento. L'errore chimico rispetto a composizioni complete e l'errore di fusione restano UNBOUNDED.

| Domanda | Azione candidata | Evidenza richiesta |
| --- | --- | --- |
| Stesso provider, stock, fase e punto già verificato | Riutilizzare il punto e conservare i suoi scarti per proprietà | SHA di formula, dataset, stock, pressione/temperatura, fasi e solver |
| Interpolazione in una futura cella tabulata | Usare polinomi o tabelle solo all'interno di una cella certificata | Campioni indipendenti interni e ai bordi, stima separata di interpolazione e congelamento, identità G/H/S, positività di V e risposta elastica, bilanci elementali |
| Richiesta vicina a bordo, cambio di fase o fase potenzialmente stabile | Richiedere riequilibrio da provider qualificato sul punto | Intervallo di incertezza interamente nel dominio del provider; KKT e tangenti controllati, repliche con seed distinti |
| Fase o fusione non coperta, o richiesta fuori dominio | Restituire UNKNOWN e mantenere UNBOUNDED sulle proprietà non confrontabili | Comparatore compatibile per chimica, acqua, redox, pressione e temperatura |

La richiesta tabulata deve stare a distanza dal bordo maggiore dell'intervallo di incertezza in P–T più un semipasso della griglia certificata. La fascia attorno a una transizione è almeno la somma dell'incertezza sulla posizione della transizione, dell'incertezza della query e del semipasso. In quella fascia si richiede il ramo di equilibrio con frazioni ed entalpia di transizione. Una riserva o un input volatile privo di autorità impedisce la selezione del ramo. Gli scarti dei 30 punti R13 non certificano celle di interpolazione. Invalidano una tabella cambi di dataset, composizione, redox, speciazione, acqua, proprietario, maschera o riferimento di Gibbs. Le proposte di gate R12 e R14 restano inattive.

## Fonti selezionate per i blocker

- Il modello Fe–C di Komabayashi e collaboratori collega attività di liquido Fe–C e endpoint di carburi a misure di fusione ad alta pressione su una referenza comune al ferro liquido. È un comparatore binario mirato per il ramo C. Manca il join di Gibbs con Ni, O, S, Si e H e il raccordo solido/liquido della lega ARCANA. [Studio primario Fe–C](https://doi.org/10.1029/2024JB029641) · [Dati associati Fe–C](https://data.mendeley.com/datasets/9r6nvb7hc4/1)
- Gli esperimenti di Song e collaboratori vincolano quantitativamente la fusione di una composizione KLB‑1 con 0,1–0,5% in massa di acqua, tra 3 e 9 GPa e 1573–2323 K. Sono un comparatore di litologia definita, distinto dallo screening idrato R12. [Studio primario KLB‑1](https://doi.org/10.1016/j.epsl.2025.119574)
- Chen e collaboratori misurano la frazione di fusione con peridotite e 1% in massa d'acqua a 13 GPa e 1800–2100 K. Il controllo è condizionale a quel bulk, utile per un ramo di transizione idrato. [Esperimenti a 13 GPa](https://doi.org/10.1029/2025GL121527) · [Dati EPMA e XRD](https://doi.org/10.5281/zenodo.21808928)

Questi confronti definiscono punti bersaglio, senza vincolare acqua locale, solidi e liquidi multicomponente lungo l'intero percorso ARCANA. R14 conserva gli stencil e gli esiti precedenti. Il bundle include riferimenti e giudizi di applicabilità.
