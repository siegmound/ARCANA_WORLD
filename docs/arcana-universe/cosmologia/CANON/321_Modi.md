# 321 — Dinamica dei quattro campi

v0.3.80 CANDIDATE. L'autorità normativa resta v0.3.73, capitoli 16 §§2, 6, 16, 20 §2, 24 §§2–4 e 30. Nel bulk liscio del modello 307 si evolvono Q=(x,φ,a,y) con cinetica canonica positiva. x e y sono componenti noetiche, φ e a i mediatori. Trasverso indica qui una direzione interna nello spazio dei campi, con simmetria sferica spaziale conservata. Nessun campo aggiuntivo, Portal inattivo, nessuna aggiunta di S_stab o x²R. I coefficienti della famiglia 316 sono di prova.

Con X=x²+y² si usa
$$U=(1+γ)X−(1/2+2γ)X²+γX³+y²/2+(1+X/4)φ²+(3/2+X/4)a².$$
L'anisotropia y²/2 rimane esplicita. Per j=x∇y−y∇x si ha div j=xy. Non esiste una carica continua esatta di rotazione x,y su cui fondare il sostegno. L'energia tende a redistribuirsi tramite il potenziale comune. Il test non misura un tasso di trasferimento separato.

## Masse locali e parete

Al minimo x=1 gli autovalori nell'ordine Q sono 8γ−4, 2,5, 3,5, 1. Sulla parete del fondo con y=φ=a=0 la curvatura in y è
$$m_y²=1+2(1+γ)−(2+8γ)X+6γX².$$
Il minimo è a X=(1/2+2γ)/(3γ). Vale 5/6 per γ=1 e −3,6875 per γ=8. Un valore negativo indica una direzione locale di curvatura negativa. Durata, gradienti e geometria determinano se si sviluppa un modo instabile. Non è stato misurato un esponente di crescita asintotico.

## Vincolo dinamico nel centro omogeneo

Per un centro inizialmente uniforme, prima dell'arrivo di segnali dalla parete, si può confrontare con il ramo FLRW piatto contraente del sistema nelle unità di 322. Ponendo d=D−1, H=−√(2E), E=|Q̇|²/2+U, si ha
$$Q̈+dH Q̇+∇U=0,\qquad Ė=−dH|Q̇|².$$
Per H<0 l'energia cresce strettamente su qualsiasi intervallo con moto non banale. È esclusa un'orbita esattamente periodica di campi e velocità in questa regione finché durano le ipotesi. Senza forze apprezzabili |Q̇| cresce come il fattore di scala alla potenza −d. Il risultato non riguarda una parete che esporta energia, una fetta chiusa come in 307 o un passaggio all'espansione. Il confronto numerico indipendente usa le forze complete e si ferma a energia cinetica 0,05 o tempo 0,25. Per i casi flow primari lo scarto massimo assoluto sui campi centrali e sulla velocità propria di x nei campioni comuni è inferiore a 4,2×10⁻¹¹. Verifica locale, senza certificare la parete.

## Perché il centro omogeneo chiuso del 307 resta possibile

Con curvatura spaziale positiva e H iniziale nullo, B̈/B=2E−d|Q̇|². Nel bacino interno U≥1/2 si ottiene B̈/B≥d−2(d−1)E₀ durante l'espansione. Per X iniziale oltre la barriera e E₀ minore sia dell'altezza della barriera sia di d/[2(d−1)], il collo si apre e l'energia non cresce, chiudendo la stima per continuità. Un simile dato al collo non è prodotto automaticamente dal collasso della patch piatta. Non si impone tale dato nel solutore.
