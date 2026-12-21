# 344 — Estensione periferica e validità locale

Candidato B dei capitoli 333 e 336, c=8, con parametri e campi invariati. Nessun aggiornamento normativo. Si estendono le geodetiche del 342 mediante nuove evoluzioni armoniche da zero. Si modifica la discretizzazione con ε=0,20 per aumentare la risoluzione relativa esterna. Il decadimento della precisione al centro è più precoce che nel 340. I tempi indicati con t sono armonici. Le traiettorie hanno tempi propri τ diversi.

## Due campioni distinti

Il quadrato di etichette iniziali è 0,42<r₀,u₀<1,26 con 32×32 centri di cella. Passo 0,02625, allineato al reticolo del 342. Le 84 etichette con entrambe le coordinate sotto 0,84 e Ric(U,U)<0 a t=0,95 riproducono il campione periferico precedente. Le seguiamo tutte fino a t=1,25, con τ finali fra 1,097 e 1,156. Il limite è scelto prima che una parte attraversi ρ=0,60, con ρ=√(r²+u²) nella carta periodica centrata.

Per t=1,40 si tiene un secondo campione esplorativo di 639 traiettorie che rimangono a ρ>0,75 su entrambe le griglie principali. Solo tre appartengono anche alle 84 iniziali. La selezione dipende dalla permanenza nella regione numericamente utilizzabile. Non rappresenta una frequenza cosmologica. τ finali da 1,262 a 1,366.

## Audit dei domini

Cinque integrazioni dirette con N=192, 256 e 320. Il bordo radiale delle griglie 192 e 256 viene spostato aggiungendo N/8 celle senza cambiare il passo interno o il periodo extra. A 256 l'ultimo nodo passa da 3,359 a 4,355. Lo scarto in J₄ fra questi due bordi è inferiore a 2×10⁻¹⁴ sulle traiettorie comparate, un'indicazione di insensibilità nella finestra breve. Il bordo fisso resta privo di raccordo globale.

La soglia 0,01 su H, M e GH del 336 vale separatamente per il dominio centrale di controllo r<1,4 e per le regioni periferiche r,|u|<1,38 con ρ≥0,60 oppure 0,75. La finestra globale si arresta a t=0,75 per N=256 e 0,90 per N=320. Nessun risultato successivo è una validazione globale. Per le regioni periferiche si controllano anche le caratteristiche. Posto s_i=∂ᵢρ, la massima velocità radiale di un segnale è

    c₊ = −βⁱsᵢ + α√(γⁱʲsᵢsⱼ).

Al bordo 0,60 il massimo campionato in una banda di semilarghezza 0,018 resta negativo da t=0,75 a 1,25 sulle griglie principali. Al bordo 0,75 è negativo da t=0,95 a 1,40. Per coprire il tratto intermedio si usa la prima regione, che contiene la seconda. I vincoli locali restano sotto soglia in queste finestre. Il segno indica che il centro non invia caratteristiche fisiche uscenti attraverso il bordo interno nei tempi controllati. È un controllo numerico campionato e non una dimostrazione di isolamento del metodo discreto o dell'esistenza di un orizzonte degli eventi.

Il piano di calcolo mirava a t=2,40. Tutte le integrazioni dirette si sono fermate prima, fra 1,35 e 1,45, quando il codice ha rilevato una metrica non ammissibile in almeno una cella. Non si identifica questo arresto con una singolarità. Cinque tentativi aggiuntivi di escissione da t=0,90 con raggio 0,32 o 0,40 ed estrapolazione quadratica dei nodi interni hanno peggiorato i vincoli vicini al taglio. Nessuno è usato nel verdetto. Le prove geodetiche preliminari nelle code non valide hanno anche dato lapse interpolati non reali. Il replay limita questi tentativi alla verifica metrica. Il codice di uscita 3 è l'arresto della metrica, non un successo fisico.

## Precisione dei risultati dichiarati

Per N=256 e 320 la differenza massima assoluta su J₄ è inferiore a 1,8×10⁻⁶ in entrambi i campioni, quella sull'integrale di Ricci è inferiore a 3,3×10⁻⁷. Da 3 a 5 sottopassi per intervallo di 0,05, J₄ cambia di meno di 4×10⁻⁹. Queste differenze non stimano tutti gli errori sistematici. I valori esterni sono condizionati all'affidabilità del dominio locale. Le prove precedenti non sono state sostituite.
