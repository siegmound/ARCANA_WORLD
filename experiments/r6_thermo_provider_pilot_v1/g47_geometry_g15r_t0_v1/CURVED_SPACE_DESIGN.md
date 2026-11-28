# Seconda famiglia G47: formulazione candidata, soltanto progettuale

Stato: **DESIGN_ONLY / NATIVE_PROVIDER_NOT_IMPLEMENTED_OR_QUALIFIED**.
Rientra nella seconda famiglia già congelata; nessun nuovo solve, nuovo materiale,
valore T0 o contratto storico modificato. È una proposta matematica condizionale,
non la riparazione nativa dimostrata e non un terzo candidato eseguito.

## Costruzione da verificare

Una possibile strada è una geometria sferica razionale esatta a patch, con
raffinamento per restrizione/inserimento di nodi che preservi la stessa mappa
fisica. Il volume deve essere un guscio non degenere, le patch devono coincidere
fisicamente, e ogni faccia coarse/fine deve rappresentare la stessa superficie.
Mappe, pesi razionali e trasformazioni di traccia diventano dati numerici espliciti
con owner, ghost e trasferimento AMR/checkpoint; non basta aumentare il grado Q.
Nessuna mappa razionale concreta è stata costruita o certificata in questa fase.

Se una base razionale isoparametrica riproduce le coordinate F, il suo spazio
vettoriale contiene Z_i=e_i×F. Calcolando i gradienti con la stessa mappa, queste
funzioni hanno deformazione simmetrica e divergenza esattamente nulle. Sul bordo
sferico esatto x×n=0, quindi tutte e tre sono tangenti. È una proprietà attesa
*della costruzione*, da confermare nell'operatore nativo e nelle sue H/C, non una
proprietà del vecchio spazio Cartesian Q2 con MappingQ4 approssimato.

La scelta di spazio di pressione e traccia moltiplicatrice deve superare una
verifica inf-sup/rango. Una coppia razionale di nome analogo a Q2/Q1 non eredita
automaticamente la stabilità Taylor–Hood su AMR o fra patch. Non si ammette una
coppia FE finché i piccoli operatori non escludono modi spurii e non verificano
le reali interpolazioni coarse/fine e la lift affine.

## Variante debole no-normal e riferimento di pressione

Come alternativa alla vincolatura nodale si può formulare una reazione normale
incognita lambda, imponendo il flusso normale debolmente. Con la convenzione

    a(u,v) - integral(p div(v)) + integral_boundary(lambda v.n) = (f,v)
    integral(q div(u)) = 0
    integral_boundary(mu u.n) = 0

si ha un problema misto con blocchi viscosità, pressione e reazione normale.
Occorrono spazi compatibili, quadratura e trattamento delle facce interne
coerenti; questo è un nuovo metodo di bordo, non una semplice sostituzione delle
normali nei flussi. Lambda è determinata dalle equazioni e dal vincolo, mai un
correttore di torque o un termine scelto per annullare un residuo a posteriori.
Il segno della trazione normale di parete è -lambda con questa convenzione.

Se la divergenza volume/bordo si chiude e lo spazio lambda contiene la costante,
il cambio congiunto (p,lambda) -> (p+c,lambda+c) lascia invariata l'equazione di
quantità di moto: -c integral(div(v))+c integral(v.n)=0. Il possibile gauge è
quindi **congiunto**, non p costante con lambda congelata. La trazione CBF grezza
cambia di -c n; riferimento numerico, reazione di parete e pressione assoluta EOS
restano distinti. Il test datum originale non può essere sostituito da un test
costruito per eliminare questa distinzione. Sull'interfaccia accoppiata occorre
anche un'autorità per la reazione normale fisica e un frame comune (pacchettoP3).

Nel problema dichiarato di guscio libero concentrico, i tre Z_i sarebbero
candidati al kernel del blocco completo: a(Z_i,v)=0, div(Z_i)=0 e Z_i.n=0.
Non si assume che siano l'intero kernel discreto: servono spettro/rango del
saddle effettivo, compatibilità Z^T f, indipendenza/Gram e assenza di modi spurii
pressione/lambda. Solo dopo si può introdurre un gauge mass-weighted equivalente
con G=MZ e controllare i residui delle equazioni originali e il carico aggiunto.
Nessuna proiezione del forcing, rotazione sottratta o punto immobilizzato.

## Perché resta un blocker di implementazione e qualifica

L'audit del sorgente ASPECT30eb77ee verifica un'API pubblica Mapping<dim> e uno
storage unique_ptr<Mapping<dim>>: non esiste una barriera dovuta a un tipo pubblico
hard-coded MappingQCache. Tuttavia il factory curvo attuale costruisce proprio
MappingQCache(4), e il default velocità usa FE_Q. Il segnale
edit_finite_element_variables consente modifiche alle variabili FE, ma non
fornisce da solo la mappa razionale, i pesi per cella, un nuovo blocco lambda o
le loro proprietà di stabilità, proprietà/ghost e restart. Non è stato
implementato o qualificato in questa campagna alcun provider che li unisca.

Il lavoro nativo successivo richiede una copia privata ASPECT e un contratto
eseguibile specifico: factory/mappa, FE/evaluatori compatibili, H razionale e
constraint/lift, blocco lambda e Schur/precondizionatore, normalizzazione della
pressione, CBF completo H^T M H, trasferimenti MPI/AMR e serializzazione. Prima
qualsiasi prova estesa: supporti/J positivi, geometria coincidente, esatta
riproduzione rigida e H/C, azione del saddle <=1e-10, deformazione <=1e-12,
compatibilità del forcing, costante di pressione con riferimento congiunto e
flussi interni/volume-bordo <=1e-10. Restano le soglie originali datum0.005,
convergenza1e-6 e parità velocità grezza1e-4, oltre a forza/momento/lavoro e
convergenza su un controllo analitico. Un nuovo restart del candidato non è
autorizzato o qualificato dal vecchio PASS uniforme G46.

Le prove precedenti non forniscono tali garanzie. Si chiude quindi G47 con il
controesempio nativo e il prerequisito Q1 fallito, senza eseguire una matrice
rank su un provider inesistente. Una formulazione esplicitamente non nulla con
precondizionamento near-null rimane un'altra via futura; non sarebbe un gauge
esatto e non riscriverebbe il verdetto G46.
