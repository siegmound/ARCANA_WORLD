# 366 · Confronto a pari tempo proprio

Per la geodetica centrale τ = ∫α dt. In ogni serie escludiamo il primo campione con massimo fra H, M normalizzati e residuo di gauge superiore a 0,01 e tutti i successivi. La regione ampia ha raggio coordinato 0,30, quella interna 0,10. Sono finestre diverse. Per le griglie locali il confronto usa solo quella interna, con la serie grossolana fino all'attivazione. I raggi coordinati non identificano necessariamente la stessa superficie fisica in gauge diverse. Il confronto fisico si svolge lungo la linea centrale di simmetria.

Ricalcoliamo le maree dai coefficienti della metrica del 362 usando solo tempi inclusi nella finestra. Per integrare lapse e maree usiamo spline cubiche e DOP853. In matched.csv K è interpolato in scala logaritmica e KlinearScale direttamente sul valore. Le differenze fra interpolazioni e fra reticoli non sono intervalli di confidenza.

## La stessa curvatura compare a tempi coordinati diversi

A τ = 0,54 e N = 192, nella regione ampia, si ottiene

| b | t | K | V₃ relativo |
|---:|---:|---:|---:|
| −0,5 | 0,681776 | 1 052,404 | 0,429212 |
| 0 | 0,788796 | 1 052,395 | 0,429217 |
| +0,5 | 0,895818 | 1 052,401 | 0,429219 |

A 256 lo scarto relativo massimo su K per le due gauge confrontate è 2,14×10⁻⁵ sui nove tempi comuni della tabella ampia fra 0,30 e 0,595. Il confronto armonico con la griglia globale adattiva dà invece uno scarto fino a 0,00086 circa. La dipendenza dai dati grossolani è maggiore di quella osservata cambiando gauge.

## Finestre raggiunte

| Esperimento | Ultimo τ ampio | Ultimo τ interno |
|---|---:|---:|
| Armonico 128 | 0,543631 | 0,558879 |
| Armonico 256 | 0,596545 | 0,639267 |
| Armonico 320 | 0,606827 | 0,639267 |
| Alternativo 256 | 0,596794 | 0,631078 |
| Globale adattivo armonico | 0,596549 | 0,616158 |
| Globale adattivo alternativo | 0,596799 | 0,621021 |
| Locale 192 → 384 | — | 0,645601 |
| Locale 256 → 512 | — | 0,651352 |

Il migliore tempo ampio rimane quello della v0.3.94. La griglia locale porta l'ultimo tempo interno da 0,639267 a 0,651352, circa +1,89%. A t = 1,30 i due livelli locali danno K ≈ 41 533 e 41 540. A t = 1,35 il livello 384 supera la soglia e il 512 ha residuo circa 0,0070 per entrambe le larghezze. Per quest'ultimo K ≈ 60 628,5, mentre il calcolo diretto dalle derivate dà circa 60 630,3. L'ultimo punto coincide con il limite di tempo programmato del dominio fine. Non è stato osservato un estremo fisico.

Il lapse centrale è ancora positivo, circa 0,10963. La crescita di un invariante a pari τ è robusta nella finestra comune. Non si può dedurre una divergenza dall'ultimo valore, né una continuazione regolare dal fatto che sia finito.
