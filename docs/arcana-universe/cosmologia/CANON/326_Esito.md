# 326 — Verdetto e risultati

**CANDIDATE. Redistribuzione geometrica osservata. Stabilizzazione persistente non dimostrata.** Nessuna modifica alle leggi SEALED o a WorldSim. Il 324 esclude un rimbalzo delle tre direzioni ordinarie nel ramo omogeneo considerato. Il 325 misura la risposta di una parete in un'altra simmetria rispetto al 323. Il cerchio periodico e il taglio dei modi sono ipotesi candidate.

## 96 evoluzioni omogenee

Griglia γ=1,8, H iniziale −1, −0,1, −0,001, 0, F iniziale 0,1,3,4 e norma del momento trasverso 0, 0,1, 0,25. K₀ è ricavato dal vincolo per ciascun dato. hom.py verifica monotonia di ȧ/b, vincolo e controllo esatto. Stop a τ=3 o per |ln a|,|ln b| a 5, |H|,|F| a 50 o velocità quadratica a 100. Con γ=1, H=−1, F=4, A=0,1, K₀=5,02, l'energia scende da 0,505 a 0,50470 e risale a 0,93028 con a=0,214 e b=10,163 all'arresto. L'attenuazione iniziale non dura.

## 144 evoluzioni radiali

80 casi wall iniziali, 4 controlli piatto e de Sitter, 36 affinamenti e coni supplementari, 24 casi shell esplorativi. Non sono 144 modelli indipendenti. Il centro concorda con il calcolo omogeneo indipendente entro 6,2×10⁻¹¹ su b, Θ, x e cinetica centrale nella finestra comune. Il bilancio di C ha errore relativo normalizzato massimo inferiore a 2,8×10⁻⁵. Nell'intervallo osservato i segnali della parete non hanno ancora raggiunto il centro.

Tutti i 140 dati con parete partono con sfere avvolte intrappolate. Non si verifica formazione spontanea. In 81 serie si misura la prima perdita operativa, 59 restano inconclusive. Le 40 con Z=1,30 superano il limite di energia numerica prima della misura. I coni più piccoli verificano la regione interna, non ricostruiscono quella esterna. Nessuna serie con parete perde la soglia del solo profilo senza limite cinetico entro la finestra utile. I tempi indicati non sono durate fisiche definitive. In robust.csv la riga flat non rappresenta una perdita, il nucleo manca già all'inizio.

Con γ=1, A=0,10, Z=1,24 e griglia 960, F uniforme −1, 0, +1 dà τ=0,13804, 0,10525, 0,05920. F positivo iniziale accelera la contrazione ordinaria tramite il vincolo. I valori ±1 hanno la stessa energia iniziale del modo geometrico. Il riferimento 0 ha energia inferiore.

## Moto localizzato sulla parete

Medesime condizioni ma centro inizialmente a F=0 per tutti i casi. Tempi propri del primo campione sotto soglia in unità L. La colonna r usa il raggio equivalente di area del 325.

| F₀ | R a 640 | R a 960 | r a 960 | R a 960 con limiti 0,025 / 0,075 |
|---:|---:|---:|---:|---:|
|−2|0,14171|0,14146|0,10605|0,12685 / 0,14788|
|−1|0,12391|0,12378|0,11132|0,11132 / 0,13016|
|0|0,10552|0,10525|0,11132|0,09238 / 0,11132|
|+1|0,06944|0,06944|0,10711|0,05751 / 0,07756|
|+2|0,04491|0,04476|0,09751|0,03711 / 0,05117|

A F₀=−2 rispetto a 0 il vantaggio su R è 34,4% e il tempo misurato con r è inferiore di circa 4,7%. A pari energia iniziale, −2 contro +2, il rapporto dei tempi è 3,16 su R ma 1,09 su r. Per γ=8 a 960 la coppia dà 0,13822 e 0,04476 su R. La variazione di b cambia il legame R=r/√b. Il segno del moto conta, ma il guadagno osservato dipende dall'oggetto misurato. Il confronto non dimostra sostegno globale.

## Questione successiva

La sorgente positiva del 325 richiede un flusso di bordo compensativo per mantenere limitato l'impulso integrato di ln b a lungo tempo. Verificare su più tempi di attraversamento se un profilo di localizzazione compatibile con il capitolo 20 produce tale flusso. Misurare su superfici mobili il volume proprio, gli invarianti e la risposta dei modi dipendenti da χ. Non imporre una condizione al bordo che sottragga esattamente il termine sorgente. Nessuna conclusione sulla nascita di un universo discendente.
