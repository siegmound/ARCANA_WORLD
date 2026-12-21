# 361 · Decisione sul ramo cosmologico

**v0.3.93 completata come CANDIDATE. Esito negativo per il meccanismo omogeneo provato. Questione globale aperta.**

1. L'estensione da sezioni piane a sezioni omogenee di curvatura costante non permette di invertire entrambe le derivate inizialmente contraenti, per qualsiasi K e per tutto il dominio regolare descritto nel 359. La crescita del cerchio non determina un rimbalzo del volume tridimensionale.
2. Sulla parete radiale del 360 le sfere restano ordinarie. Nell'anello 5D la possibilità di una superficie anti-intrappolata non è supportata dai campioni, anche sotto la deformazione r=f(u). L'assenza di tale superficie in una finestra finita non basta a escludere una cosmologia in espansione. Una piccola sfera può avere espansioni di segno opposto anche in un universo in espansione.
3. Nessuna evidenza di un dominio figlio autonomo, di una separazione causale globale o di un'estensione regolare oltre il centro. Non viene promossa alcuna nuova legge. La localizzazione del Portal rimane aperta come nel 358.

## Criterio per proseguire

Il passo utile è ricostruire la regione centrale con risoluzione adattiva e coordinate regolari, partendo da dati radiali vincolati e senza coppia preesistente. Occorre controllare prima la convergenza di curvature e vincoli, poi propagare congruenze nulle da dati regolari e distinguere una caustica da un'estensione regolare. Per un candidato cosmologico servono un dominio tridimensionale in espansione persistente, una ricostruzione causale rispetto all'esterno e una storia coerente della materia. Non fissare per costruzione il segno futuro delle espansioni.

## Lettura dei dati

curved.csv riporta i massimi spaziali dei residui, il massimo dei due flussi nulli, maxRate = max 3e^(−B)(A_t+|A_z|), gli zeri, la loro natura temporale, il massimo Θ₃ sugli zeri temporali, la circonferenza e le distanze minime dai due stati. maxRate è un indicatore di segno senza il fattore di Lorentz. Un campo theta vuoto indica assenza di zeri temporali.

Nei tre CSV radiali, wallOut e wallIn riguardano la parete. Le colonne da minOut a nTrap riguardano il cerchio a r fissato. bestAnti è il massimo del minimo delle due espansioni, bestTrap il minimo del massimo. nAnti e nTrap contano nodi del cerchio. maxTest è M del 360 e annulusBest estende bestAnti a tutto l'anello discreto. Queste due colonne sono ripetute per ciascun raggio allo stesso tempo. minTest è il test speculare al minimo del raggio. maxT, barrier, axis0 e opposite usano l'autovalore massimo di P rispetto a g per stimare il contributo temporale con tangente arbitraria. Non sono usati come criterio conclusivo. Il grafico confronta bestAnti massimizzato sugli undici raggi con maxTest. I due tempi usati nel 359 e nel 360 non devono essere sincronizzati.
