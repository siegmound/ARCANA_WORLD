# P1-R3, G48-S2, HistoryStore-R2 — FAIR, 29 novembre 2026

Baseline `63b9f0c90fdbf1b6509874920bbb1213f2300ebd`, contratto congelato in `078ea876`. Il canone v0.3.73 è stato riverificato tramite SHA256. Il controllo finale ha verificato ogni file dei cinque bundle parent, inclusi G15-R e G46, e lo stato pulito di SOURCE. I risultati rimangono candidati e sintetici. Codice, soglie e limiti sono nel [contratto](../../experiments/r6_r3/contract.json).

## P1-R3 — equilibrio locale recuperato, T0 ancora aperto

Il nuovo minimizzatore costruisce pseudocomposti a partire dai vertici e da due griglie indipendenti. La LP conserva gli elementi e fornisce i potenziali duali. Il pricing continuo cerca composizioni che violano il piano tangente e aggiunge colonne. Il raffinamento KKT verifica le equazioni sui membri attivi, seguito da un nuovo controllo di tutte le fasi accessibili alla composizione ferrosa. La verifica del piano tangente usa partenze multiple finite e non fornisce una prova globale sul simplesso intero.

| Provider | 25 GPa, 2000 K | 125 GPa, 2000 K |
|---|---|---|
| SLB2011 | PASS locale, due partenze | PASS locale, due partenze |
| SLB2024 | PASS locale, due partenze | STOP, radice volumetrica non disponibile |

Nei tre punti ammessi, bilancio massimo 2,23e-16, residuo di stazionarietà massimo 5,69e-14 in unità RT, minimo piano tangente −5,69e-14 RT, differenza composizionale L1 fra partenze ≤3,69e-15. Entrambe le partenze SLB2024 a 25 GPa raggiungono il limite di 20 iterazioni LP, poi passano il controllo KKT. L'audit distingue sei fallimenti di interpolazione (quarzo/stishovite) da sei errori di radice (albite/coesite SLB2024). Conserva anche le precedenti cause di arresto chimico. Le 12 tabelle e le precedenti chiusure radiali non sono state ripetute. Il recupero locale non certifica il dominio globale del mantello, le transizioni o la fusione.

Per il nucleo, il supplemento di Wei et al. è stato recuperato dal mirror PMC OA. La sezione S2 dà coefficienti espliciti di miscelazione per hcp, bcc, fcc e liquido. Il codice valuta il modello ideale più eccesso di miscelazione a 323 GPa e 6000 K, solo sul lato ricco di Fe, prima della correzione elettronica. A Fe95–Ni5 in massa (xNi ≈ 0,04769) restituisce entalpie di miscelazione di circa +525, −1124, +289, +1353 J/mol di atomi rispettivamente. I termini di miscelazione non decidono la fase stabile. La fonte mostra i riferimenti relativi e le correzioni in figure. La campagna non ha ricostruito riferimenti numerici comuni con incertezza qualificata fra solido e liquido e non ha usato offset aggiustati. Il provider restituisce Gibbs assoluto nullo nel senso di campo non disponibile e respinge la richiesta di equilibrio solido–liquido. [Wei et al.](https://doi.org/10.1126/sciadv.adu1998)

Per Liu–Asimow sono stati acquisiti il testo di tesi e i file CaltechDATA CC0 Ni_Fe11 e Table S1, con checksum pubblicati verificati. Il primo foglio esportato di Ni_Fe11 contiene sette stati nominali a 4000 K, 101,42–214,02 GPa. Il confronto con la colonna di pressione del modello dà scarto massimo 1,342 GPa. Un primo audit aveva selezionato per errore la colonna dell'energia. L'output iniziale è conservato e quello corretto usa il nome della colonna. Le misure liquide non fissano il riferimento Gibbs dei solidi. Per Satyal–Wang è stato valutato il testo accessibile, con isoterme liquide a 4050 e 5530 K. Il supplemento ha risposto HTTP 403, quindi la griglia numerica completa resta da acquisire. Fonti e limitazioni di ridistribuzione sono tracciate. [Liu–Asimow](https://doi.org/10.1029/2024JB030419) · [Dataset CC0](https://doi.org/10.22002/dxgqf-tw269) · [Satyal–Wang](https://doi.org/10.1029/2024JB029436)

A inventario globale fissato al benchmark, le frazioni di nucleo 0,20 e 0,30 chiudono aritmeticamente, mentre 0,40 produce un residuo negativo. Questo è un controllo di fattibilità, con ripartizione chimica fra serbatoi ancora irrisolta. P1-B e REFERENCE_METAL_CONTROL restano famiglia e benchmark. P2 adiabatico con strati limite e P2 stratificato richiedono EOS reattiva, budget termico e condizioni alle interfacce. P3 resta aperto tra controllo newtoniano e creep composito con dati di fase, dimensione del grano e volatili. Nessun raggio CMB o valore termico promosso. Zero nuove integrazioni radiali.

## G48-S2 — la metrica spiega parte della caduta, la stabilità uniforme resta aperta

Riusati sei operatori a 6, 13 e 20 celle. Sono stati aggiunti un raffinamento uniforme a 48 celle e una variante della traccia a 20 celle. La norma alternativa proietta i moltiplicatori sugli armonici sferici sulle due sfere, con peso spettrale della norma H^(-1/2) e maggiorazione della coda tramite il primo peso omesso. I gradi 8 e 16 rendono esplicita la sensibilità. La metrica è una approssimazione discreta con coda maggiorata, verificata sulle quadrature disponibili. La L2 originale è conservata.

| Mesh | Inf-sup L2 | Inf-sup spettrale L16 | Errore relativo u manufactured | Norma L2 della reazione, esatta zero |
|---|---:|---:|---:|---:|
| 6 celle | 0,09489 | 0,27160 | 0,25818 | 10,562 |
| 13 AMR | 0,01835 | 0,06675 | 0,23040 | 10,067 |
| 20 AMR | 0,00657 | 0,02732 | 0,23087 | 22,793 |
| 48 uniformi | 0,02697 | 0,10241 | 0,03596 | 4,855 |
| 20 AMR, Q1 continuo | 0,24461 | 0,34656 | 0,21765 | 0,572 |

Un unico gauge congiunto resta presente. Nei sei operatori originali e nel raffinamento uniforme, i vettori singolari più deboli sono quasi interamente nel blocco moltiplicatore. Nella metrica L2 la quota di pressione è ≤4,78e-5. Sulla mesh da 20 celle entrambi i calcoli concentrano le componenti maggiori sulle facce 13, 17, 18, 19 e 20, indicizzate da zero. I vettori completi e gli spettri sono nelle evidenze. L'aumento della costante nella norma naturale non elimina la caduta sulle mesh AMR. Il raffinamento uniforme migliora velocità e reazione su due livelli, senza stabilire un ordine asintotico.

La variante Q1 continua supera lo screen sul singolo operatore. Il residuo delle proprie equazioni è 1,17e-14. Il residuo dei momenti normali dello spazio DG precedente è 0,01308: la variante funziona con uno spazio di test più piccolo e va ancora qualificata la consistenza della reazione su famiglie di mesh. La prima analisi ha fallito nel formatter dei modi, che assumeva quattro DOF per faccia anche nella variante continua. Il log e la correzione sono conservati. Nessuna campagna ASPECT G48 o espansione MPI.

## HistoryStore-R2 — restart nativo e recupero dopo interruzione

Il checkpoint G46, sei file, è stato verificato contro il manifest e ripristinato byte per byte da entrambi i codec. La copia zlib è stata usata per l'unico restart ASPECT, a un rank, da 0,001 a 0,002 s, con tetto di due passi accettati complessivi. Differenze relative massime di campi e integrali **0** rispetto al riferimento G46. Il runtime, i plugin e il deck provengono dallo scope G46. I due archivi usano lo stesso hash dei byte grezzi con indirizzi distinti per codec.

Il test di interruzione forza l'uscita del processo a metà di una transazione SQLite dopo la pubblicazione durevole del chunk. Al riavvio, la riga incompleta è invisibile, il chunk è riusabile e la ripubblicazione si recupera esattamente. Sono respinti i parent mancanti e i cicli. I tre checkpoint G15-R consecutivi corrispondono a 0,5, 1,0 e 1,5 anni regionali. Quattro nodi di lineage fino al root sono stati verificati contro il manifest. 81 riferimenti puntano a 51 chunk unici. Per 13.147.777 byte logici, gli oggetti compressi occupano 1.239.634 byte con zlib e 917.312 con lzma. Questi valori escludono il catalogo e le copie ripristinate. Le query usano tempo sperimentale e bounding box nodali nel frame ShellSet dichiarato. Per WORLD_HISTORY la risposta è `missing_resolution`. Le maschere e l'incertezza rimangono nei file/metadata originali. Un'interpolazione conserva la semantica `derived_refinement`, il restart è replay alla risoluzione esistente. La generazione di nuova risoluzione fisica con replay non è stata qualificata.

## T0 completo e consegna

I gate che separano questi risultati dal primo T0 completo sono il riferimento Gibbs comune e la copertura EOS/phase del nucleo caldo, i domini e le transizioni dell'equilibrio mantellare, il partizionamento con inventario globale fissato e la chiusura termica condizionale. G48 richiede una qualifica della reazione e stabilità sulle famiglie AMR. L'archiviazione del checkpoint sintetico è qualificata nel suo scope. Restano A_FULL_MANTLE_ADAPTIVE, canon v0.3.73, G15-R sigillato, D024 e D025. Zero M01, spin-up, nuove traiettorie regionali, assegnazioni, solve fisici globali o avanzamenti WORLD_HISTORY.

Il [receipt](../../experiments/r6_r3/receipt.json) collega commit, manifest, download verificato e istruzioni di ripristino.
