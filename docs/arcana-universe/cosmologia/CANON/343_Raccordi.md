# 343 — Raccordi e separazione causale

## Raccordo regolare senza strato materiale

Su una superficie non nulla, senza sorgenti distribuzionali, si richiedono [h]=[K]=0 con orientazione coerente, [Q]=0 e [∇_s Q]=0 per gli scalari canonici e la normale unitaria s. Le derivate tangenziali coincidono per continuità del dato sulla superficie. Si confrontano i medesimi campi su entrambi i lati. Per il quadro delle condizioni di giunzione si veda Avilés, Maeda e Martínez, https://arxiv.org/abs/1910.07534 . Non si importa la tensione addizionale del 304.

Si può escludere un raccordo diretto in un punto senza conoscere in anticipo l'inclinazione del raccordo. Considerare la mappa Q=(x,y,φ) con il quarto scalare a nullo nel ramo provato. Se nella regione figlia Q=Q(T), allora dQ ha rango al massimo uno. Se Q=Q(T,U) dipende anche dalla coordinata extra, il rango è al massimo due. Continuità del primo differenziale implica il medesimo rango al bordo. Una trasformazione invertibile delle coordinate o dei campi non cambia il rango. Questo è un test necessario, non sufficiente. Una geometria omogenea sostenuta da campi non omogenei non è automaticamente soggetta alla prima ipotesi.

Si usa un riferimento ortonormale costruito con la normale alla fetta e la fattorizzazione di Cholesky del blocco spaziale. I rapporti fra valori singolari dipendono dal riferimento. Il rango esatto ne è indipendente. Per ogni rapporto sᵢ/s₁ il filtro esplorativo richiede il minimo fra griglie maggiore di 10⁻⁵ e maggiore di dieci volte lo scarto fra griglie. Non è una certificazione matematica dell'errore. Gli assi non sono inclusi.

Al tempo finale i 294 punti interni su entrambe le griglie superano sia il test di rango almeno due sia quello di rango tre. Il minimo s₂/s₁ sulla griglia 320 è circa 0,00140 e quello di s₃/s₁ circa 0,0000575. Il segnale è incompatibile, nei punti testati e alla precisione disponibile, con un raccordo diretto non nullo ai due profili appena descritti. Una fascia di transizione disomogenea con rango decrescente rimane possibile. Nessuna superficie completa con [h]=[K]=0 è stata costruita. Una brana materiale richiederebbe una derivazione distinta del suo stress.

Su una superficie nulla le condizioni sulla derivata trasversale non si deducono così. Resta però la continuità tangenziale per campi lisci sul bordo. Restringere un differenziale di rango tre a un iperpiano elimina al massimo una dimensione. Il rango tangenziale è allora almeno due e non permette il raccordo diretto a Q(T). Questa sola osservazione non esclude Q(T,U) sul bordo nullo.

## Causalità

Sulle orbite S² con raggio R, le derivate ammissibili lungo direzioni causali future normalizzate dalla normale n sono nell'intervallo n(R) ± |D R|. Se l'estremo superiore è negativo, nessuna di tali direzioni aumenta R localmente. A t=0,95 questo avviene in 158 dei 294 campioni interni. In nessuno l'estremo inferiore è positivo. Dove l'intervallo comprende zero il segno dipende dalla direzione. La contrazione delle orbite S² non è un test completo di intrappolamento di una superficie S³ in 5D. Si confronti il fronte nullo del 339.

Una regione collegata e causalmente schermata è distinta da una nuova componente spaziale disconnessa. Per uno spaziotempo liscio globalmente iperbolico con sezioni di Cauchy la decomposizione globale ℝ×Σ impedisce che una sezione connessa diventi due componenti di Cauchy separate durante la stessa evoluzione. Riferimento, Bernal e Sánchez, https://arxiv.org/abs/gr-qc/0401112 . Questo non impedisce un orizzonte o una regione interna in espansione connessa. Il dominio finito non permette di stabilire la struttura causale futura né di localizzare un orizzonte degli eventi globale. Il reticolo conserva la topologia per costruzione.

## Verdetto v0.3.87

CANDIDATE. Nessuna regione figlia dimostrata. Contrazione disomogenea persistente nel campione. Il segnale esterno ha segno interessante ma integrale ancora insufficiente. Nessun aggiornamento normativo di WorldSim o delle leggi SEALED.

Il test successivo più discriminante segue la zona periferica con due bordi esterni diversi e controlla F, taglio, J₃ e J₄ a tempo proprio comune. Anche un primo cambio di segno di F richiederebbe la verifica del taglio e dell'effettivo aumento dei volumi. Un'estensione cosmologica richiederebbe inoltre regolarità, persistenza e un'analisi globale dei segnali.
