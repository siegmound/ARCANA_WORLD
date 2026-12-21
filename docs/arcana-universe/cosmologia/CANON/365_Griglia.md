# 365 · Griglia adattiva e seconda scelta di tempo

v0.3.95 · CANDIDATE. Stesso ramo radiale B del cap. 362 con parete preesistente, κ = 0,01, c = 8 e w = 0,30. Questo esperimento non unisce il collasso radiale con la formazione della coppia del 357.

## Gauge armonica generalizzata

Indichiamo con Γᵃ la contrazione dei simboli di Christoffel e imponiamo Γᵃ = (F,0,0,0,0). Con ω = 2π/P e P periodo della quinta coordinata,

    F = b exp[−r² − 2(1−cos(ωu))/ω²],     b = 0, −0,5, +0,5.

La sorgente dipende dalle coordinate. All'inizio il lapse vale uno, lo shift è nullo e si impone ∂t g_tt = 2F, coerente con Γᵗ = F. Restano invariati la geometria spaziale, la curvatura estrinseca e i dati fisici dei campi. Un primo tentativo senza questa correzione ha dato un residuo iniziale di circa 0,5 ed è stato scartato. Tutti i dati distribuiti usano l'inizializzazione compatibile.

Nella forma ridotta di BHC88 la sorgente aggiunta al lato destro di g^cd ∂c∂d g_ab è F ∂t g_ab + g_at ∂b F + g_bt ∂a F. Per gli scalari si aggiunge F ∂t Q. Il controllo armonico usa −Γᵃ + F δᵃ_t. L'azione e le sorgenti materiali restano le stesse. Rimaniamo nella famiglia armonica generalizzata, senza un secondo formalismo gravitazionale indipendente. Per il contesto si veda [F. Pretorius, Numerical Relativity Using a Generalized Harmonic Decomposition](https://arxiv.org/abs/gr-qc/0407110).

Usiamo le griglie armoniche del 362 a N = 128, 192, 256, 320, una nuova terna a b = −0,5 e un controllo a b = +0,5 con N = 192. Il ramo alternativo non modifica il criterio di esclusione. La produzione delle serie grezze si ferma al primo residuo ampio oltre 2, al limite di 34 uscite o all'arresto del risolutore. I calcoli fisici usano il taglio molto più severo del 366.

## Due forme di raffinamento

1. **Griglia globale.** Per b = 0 e −0,5 si parte da 128. Ogni 0,05, se il massimo dei residui ampi supera 0,0005 oppure K centrale supera 100(N/128)⁴, si incrementa N di 64 fino a 256. Si trasferiscono i 22 campi e velocità con interpolazione spline di quinto grado, parità all'origine e periodicità. Non si azzerano i vincoli. Per entrambi gli esperimenti i passaggi avvengono a t = 0,30 e 0,35 per i residui. La griglia più fitta eredita parte dell'errore iniziale.
2. **Griglia locale.** Sulle soluzioni armoniche a 192 e 256 si attiva un dominio centrale quando K supera 500 per la prima volta, qui t = 0,70. Si dimezza il passo con N equivalente 384 o 512, limitato a r e |u| entro circa 0,20 oppure 0,26. Ogni livello fine evolve autonomamente con passo temporale ridotto, RK4 e quattro strati esterni forniti dal livello precedente a ogni stadio. Usiamo spline spaziali di grado cinque e polinomi temporali su sei campioni del livello grosso. Il bordo usa dati anche successivi al tempo interpolato. Il calcolo è una replica a posteriori con trasferimento dal grosso al fine, senza retroazione verso l'esterno. Il centro non viene sostituito dalle metriche grossolane dopo l'attivazione.

Queste soglie servono al controllo numerico. Non introducono un limite fisico di curvatura. Le quattro prove locali condividono a coppie dati iniziali e contorno grossolano. L'accordo fra larghezze non elimina un possibile errore comune. I campioni esterni oltre la finestra del cap. 364 possono influenzare i bordi fini. Tutte le conclusioni tardive restano esplorative.
