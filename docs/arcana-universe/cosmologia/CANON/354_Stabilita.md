# 354 · Stabilità e localizzazione

## Quanto regge la parete isolata

In spectrum.py diagonalizziamo −I∂²z + Hess V nel settore (x,y) con bordi di Dirichlet su tutto [−L,L], senza imporre parità. Dimezziamo il passo da 0,08 a 0,01. La derivata della soluzione sulla retta è un modo nullo per invarianza traslazionale.

* Sul ramo largo a L = 16 l'autovalore minimo vale −0,00002463 al passo finale e il suo modulo cala circa di un fattore quattro a ogni dimezzamento. Il successivo vale 1,00619, vicino alla soglia 1. Nessun modo negativo persistente risolto.
* Sul ramo stretto permane m² ≈ −10,522. È il secondo autovalore a tendere a zero. La parete è linearmente instabile.

In pulse.py evolviamo i quattro campi a metrica piatta con bordi fissi a ±16 fino a t = 10. Usiamo leapfrog, Δt = Δz/4 e passi spaziali 0,04 / 0,02 / 0,01. A velocità iniziali nulle aggiungiamo sech z moltiplicata rispettivamente per 0, δ, |δ|(1+0,2 sin z)/2 e |δ|/4, con δ = −0,05 / 0 / 0,05. Le 18 prove sono in pulse.csv. Sul ramo largo lo scostamento massimo resta sotto 0,1 e alla griglia fine arriva a circa 0,081 con deriva energetica relativa inferiore a 3,5×10⁻⁶. Sul ramo stretto le perturbazioni di segno opposto producono scostamenti circa 1,007 e 0,540. Anche l'errore di discretizzazione innesca l'instabilità. Non inferiamo un tempo fisico di decadimento. Queste prove partono da pareti preparate e non includono perturbazioni gravitazionali o formazione spontanea.

## Dalla retta al cerchio

Le masse locali al quadrato dei mediatori sono 2 + X/2 e 3 + X/2. Estendendo il profilo col vuoto oltre |z| = 16 e aumentando la semilunghezza da 32 a 240, con passi 0,04 e 0,02, sul ramo largo troviamo m²φ = 2,498772 sotto la soglia 2,5 e m²a = 3,498772 sotto 3,5. La coda ha scala 1/√(2,5 − m²φ) ≈ 28,54. La lunghezza di partecipazione è circa 57,26 e solo il 5,65% del peso cade nella larghezza a metà altezza. Sul ramo instabile m²φ ≈ 2,48021. Un legame più forte su quel ramo non risolve l'instabilità. Dati in bound.csv.

Risolviamo separatamente il fondo periodico B dei capp. 327–329 con un avvolgimento iniziale, coordinata propria χ e metrica dχ² + e^(2A)ds₄². Il periodo è 6,752801. I due picchi di energia a χ ≈ L/4 e 3L/4 sono lontani dal riferimento materiale χ = 0. L'eccesso rispetto a V_f varia da 0,21564 a 1,23779. La larghezza a metà massimo è 1,56913, oppure 1,34883 sottraendo il minimo. L'integrale per semiperiodo vale 2,17650 e con peso e^(4A) vale 2,18217. Il fondo fra i picchi è significativo e impedisce di identificare questi numeri con la tensione isolata.

In compact.py risolviamo con periodicità, per N da 128 a 1024,

    −(e^(4A)u′)′ + e^(4A)μ²u = m² e^(2A)u.

Con pᵢ proporzionale a e^(2Aᵢ)|uᵢ|² e normalizzato a somma uno, la frazione efficace 1/(N Σpᵢ²) vale uno per un modo uniforme. Troviamo 0,9999395 per φ e 0,9999454 per a, con m² rispettivamente 2,477454 e 3,478385. Queste frazioni misurano l'estensione del modo, non la probabilità di cattura. La scala di coda sulla retta supera l'intera circonferenza. I dati sono in circle_checks.csv e circle.csv.

Il cap. 16 §2 della v0.3.73 assegna un peso materiale w_M non negativo e normalizzato nell'accoppiamento del Portal. I modi appena calcolati riguardano il settore profondo. Con φ = a = 0 sul fondo non si ricava da questi calcoli un potenziale statico materiale dal termine lineare in φ e nella traccia di T. Identificare w_M con un profilo scelto della parete introdurrebbe proprio il risultato cercato.
