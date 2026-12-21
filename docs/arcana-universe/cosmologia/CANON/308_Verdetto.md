# 308 — Esito della verifica | 21 dicembre 2026

**CANDIDATE. Nucleo locale derivato sotto ipotesi esplicite. Soluzione completa ancora aperta.**

Il capitolo 304 conserva valore di riferimento geometrico. La sua sorgente non si ottiene dal solo settore scalare canonico sfericamente simmetrico. Il ramo da sviluppare è una fase noetica a energia positiva con transizione dinamica di spessore finito. I capitoli 306–308 non autorizzano nuovi operatori, nuovi campi o modifiche di Level 0/1, Tier-C, H3, Reservoir o WorldSim. Nessun aggiornamento dello stato ratificato v0.3.73.

## Riproduzione

Dalla radice del pacchetto eseguire con Python 3, NumPy 2.3.5 e SciPy 1.17.0:

    python EVIDENCE/BHC75/test_core.py

Il JSON di riferimento contiene vettori iniziali e risultati. Generatore NumPy con seme 75, controllo esatto e 16 direzioni per ciascuna norma 0,001, 0,03 e 0,075 nello spazio di campi e velocità. Le 49 condizioni iniziali sono integrate in due direzioni fino a |t|=8 con DOP853 a due tolleranze relative (1e−10, 1e−12), assolute cento volte minori. In totale 196 integrazioni. Campionamento in 321 punti per ramo. I test verificano il vincolo di Friedmann, il segno di H, la barriera, la monotonia energetica e il fondo analitico. Il confronto delle tolleranze usa distanza finale dai campi di fondo, E iniziale e logaritmo finale di B.

| Risultato | Valore |
|---|---:|
| Rami completati | 98/98 |
| Massimo residuo assoluto del vincolo alla tolleranza più stretta | 5,53 × 10⁻¹² o meno |
| Massimo scarto sui riepiloghi fra tolleranze | 3,35 × 10⁻¹⁰ o meno |
| Massima energia iniziale | 0,507891 o meno |
| Energia della barriera | 0,518519 circa |
| Distanza finale massima dei campi dal minimo | 0,007875 o meno |

I risultati dimostrano coerenza numerica nella classe descritta. Nessuna statistica di probabilità di formazione. Il controllo della parete è una differenza finita indipendente sulla funzione ridotta. Non è stato eseguito un collasso 5D completo né un audit di tutti gli spell.

## Che cosa blocca la promozione

1. **Scala fisica.** Nel benchmark L M₅=12⁻¹ᐟ³. Se M₅ è il cutoff, il benchmark non è semiclassico affidabile. Per separare le scale nel sistema classico si può porre Q fisico = q₀ Q, U fisico = q₀² U/ℓ² con κ₅² q₀²=12 e scegliere ℓ M₅ grande. Le equazioni adimensionali restano identiche. Le escursioni di campo e le correzioni EFT devono ancora essere controllate.
2. **Formazione e durata.** Occorre determinare il profilo di transizione con Einstein e campi dinamici, verificare se si forma da dati regolari nel dominio progenitore e calcolare il decadimento per tunneling. Il test omogeneo non include gradienti del bordo.
3. **Orizzonte interno.** Nel profilo 304 il benchmark ha κ₋L≈0,6963. Il nucleo omogeneo isolato non simula l'orizzonte interno di quel profilo. La crescita di perturbazioni sotto flussi entranti e uscenti resta un rischio, indipendente dalle masse positive al centro. I lavori citati motivano il controllo, senza dimostrare l'esito specifico in 5D.
4. **Passo successivo.** Usare inizialmente una sola direzione x con y=p=a=0, troncamento consistente del potenziale scelto. Imporre centro regolare, dati di transizione al vuoto esterno e vincoli gravitazionali risolti. Evolvere in coordinate doppio-nulle, variando spessore, ampiezza e risoluzione. Monitorare espansioni nulle, massa sferica, curvatura, flussi e vincoli. Confrontare l'estensione del nucleo con il minimo della brana prima di aggiungere la sua retroazione. Arrestare l'interpretazione fisica fuori dal dominio EFT. Verificare poi orientazioni, localizzazione del modo zero e causalità globale secondo 273.

## Confronti scientifici

- [Aguirre e Johnson, Dynamics and instability of false vacuum bubbles](https://arxiv.org/abs/gr-qc/0508093). Confronto con la dinamica di pareti sottili. Il calcolo radiale 5D del capitolo 307 è indipendente.
- [Carballo-Rubio e collaboratori, Inner horizon instability and the unstable cores of regular black holes](https://arxiv.org/abs/2101.05006).
- [Carballo-Rubio e collaboratori, Mass inflation without Cauchy horizons](https://arxiv.org/abs/2402.14913).
