# G48 — formulazione geometrica e meccanica proposta, 29 novembre 2026

**DESIGN_ONLY. Nessuna esecuzione ASPECT autorizzata da questo documento.** P1-B e G15-R sono indipendenti. A_FULL_MANTLE_ADAPTIVE, D-024/D-025 e tutte le tolleranze G45–G47 restano invariati. Il runtime storico e SOURCE non si modificano.

## Problema da risolvere e risultati che restano negativi

G47 ha misurato gap relativo fra facce AMR native MappingQ4 di1.126876e-6 e difetto di misura orientata1.778628e-5, contro1e-10. Il controllo conforme è al roundoff. La geometria alternativa rootQ1 è annidata ma la sua normale non ammette le tre rotazioni tangenti: difetto normalizzato0.6976364. G46 ha inoltre conservato il fallimento dell'equazione originale dopo il gauge (1.138e-6>1e-10), del datum (.006273>.005) e della parità grezza fine fra rank. Nessun risultato P1-B modifica questi verdetti. Evidenze e hash nei parent pins e nella receipt G47.

Una normale imposta debolmente **non chiude un gap geometrico**, non rende nulla una rotazione non tangente e non giustifica la proiezione del forcing. Le due scelte matematiche possibili restano distinte: sfera con kernel rotazionale esatto, oppure dominio approssimato con piccoli autovalori fisicamente non nulli. Si raccomanda la prima per la prima prova piccola; la seconda è un controllo esplicitamente diverso.

## Geometria concreta candidata G48-S

Per ciascuna delle sei patch cubed-sphere, con permutazioni/orientazioni coerenti:

F(ξ,η,s) = r(s) (ξ,η,1) / sqrt(1+ξ²+η²),

r(s)=ri+(ro-ri)s, ξ,η∈[-1,1], s∈[0,1]. Le patch coprono una corona sferica; la radice quadrata rende questa mappa **algebrica, non una MappingQ polinomiale né una parametrizzazione razionale**. Ogni figlio usa esattamente F_parent∘A_child, dove A_child è la restrizione affine. Non si reinterpolano nodi fisici indipendentemente. Le facce interpatch condividono parametrizzazioni tramite la trasformazione di coordinate nota; tangenti, normali e JxW derivano dalla stessa F e dalle sue derivate, con orientamento opposto sulle due celle. ri>0 e ro>ri danno una mappa regolare su ogni patch; si deve anche dimostrare/controllare il segno del Jacobiano nell'implementazione e la copertura senza sovrapposizioni.

Questa scelta cambia la discretizzazione geometrica in una futura copia privata; non cambia l'equazione fisica di Stokes. Il confronto con il CBF nativo su MappingQ4 resta un controllo separato, su una discretizzazione diversa.

## Spazi concreti e vincoli AMR

Base Vh: vettori Q2 continui in coordinate parametriche, pullback scalare tramite F; Qh: Q1 continuo (Taylor–Hood candidato) sullo stesso reticolo. La stabilità della coppia sulla mappa algebrica e sulla famiglia AMR deve essere dimostrata o qualificata, non deriva automaticamente dal nome Taylor–Hood.

Arricchire globalmente Vh con Rj(x)=ej×x, j=1,2,3. L'arricchimento è analitico globale, non l'interpolazione Q2 dei nodi della rotazione. È un progetto concreto per includere il kernel esatto anche quando Fi non appartiene al Q2 parametrico. Controllare dipendenza lineare con la base, rango e condizionamento; se la base già contiene un modo, eliminare soltanto la duplicazione algebrica tramite fattorizzazione a rango verificato. Per le componenti Q2, C contiene hanging nodes e identificazioni interpatch e deve soddisfare E_parent=C E_child sulla traccia parametrica. I tre coefficienti globali di R sono condivisi MPI, non vincolati con un'interpolazione nodale approssimata. È richiesta una nuova estensione dell'assemblaggio/operatore; non basta il signal `edit_finite_element_variables` del runtime storico.

Pesi, valori e derivate devono usare la stessa F. Per Rj valgono analiticamente ε(Rj)=0, divRj=0, Rj·n=0 sulle due sfere. L'implementazione deve riprodurre queste identità anche dopo C, quadratura e assemblaggio distribuito. Il piccolo controllo simbolico allegato prova identità del progetto, **non** queste proprietà di una futura implementazione ASPECT.

## Candidato raccomandato: moltiplicatore normale misto

Sia a(u,v)=∫Ω2η ε(u):ε(v), b(v,p)=−∫Ωp divv, d(v,λ)=〈λ,v·n〉Γ. λ=−n·σ(u,p)n è una pressione compressiva; la trazione materiale è −λn quando la trazione tangenziale è nulla. Cercare (u,p,λ) tali che:

    a(u,v)+b(v,p)+d(v,λ)=(f,v)
    b(u,q)=0
    d(u,μ)=0

per ogni v,q,μ. Nessuna condizione normale forte oltre alla continuità/hanging nodes. Mh è inizialmente una traccia normale mortaring di grado1, con proprietà e quadratura sulle facce fisiche/subfacce; è un candidato da provare, **non una coppia inf-sup già garantita**. Se compare un kernel spurio di Mh, il candidato fallisce: non si aggiunge una stabilizzazione adattata ai risultati. Una futura variante stabilizzata richiede un contratto autonomo coerente e consistente.

Serve una condizione inf-sup **congiunta** per (Qh,Mh) sul quoziente del gauge, non due controlli isolati. Con q,μ costanti comuni, b(v,c)+d(v,c)=0 soltanto se la quadratura realizza Green. Il gauge è (p,λ)→(p+c,λ+c). Fissare un solo datum comune, ad esempio ∫Ωp=0 nel problema sintetico, e poi convertire la reazione con la stessa costante verso l'eventuale pressione fisica di riferimento. Non normalizzare λ indipendentemente. Il datum planetario idrostatico P1-B non autorizza un valore di pressione meccanica AMR.

Per η>0, Korn vale sul quoziente delle tre rotazioni della sfera. Imporre nel sistema il gauge L(u)=∫Ωw Rᵀu=0 con w positivo dichiarato (per la prova sintetica w=1); non sottrarre una rotazione dall'output. Aggiungere i tre moltiplicatori del gauge solo dopo aver verificato KR=0 e la compatibilità Rᵀf=0 entro1e-10 con la normalizzazione originale. La loro reazione deve essere nulla entro il gate originale e il residuo dell'equazione **senza** termini di gauge deve superare il gate. Un quasi-kernel non soddisfa questo prerequisito.

## Alternativa Nitsche simmetrica, stessa geometria/spazi

Con un=u·n e σ(u,p)=2ηε(u)−pI, la forma candidata è:

    a(u,v)+b(v,p)+b(u,q)
    −〈n·σ(u,p)n,vn〉Γ
    −〈n·σ(v,q)n,un〉Γ
    +〈γ η/h un,vn〉Γ = (f,v).

Questa è una formulazione normale consistente e aggiunta consistente; la componente tangenziale della trazione resta naturale. Serve controllare il blocco misto completo, inclusa la riga di pressione che contiene la traccia di un. Non si può prendere una penalità scalare isolata e chiamarla Nitsche.

Determinare prima della campagna un bound Ctr per la disuguaglianza di traccia/inversa sulla famiglia di celle e sul contrasto η. La proposta è γ=2Ctr con p e scaling h inclusi nella definizione del bound. Non è un valore numerico già qualificato. Il bound richiede un argomento uniforme; autovalori locali campionati sono diagnostica, non prova globale. Se il bound o inf-sup non è disponibile, la variante resta bloccata. h è la scala fisica normale della subfaccia; pesi di viscosità e orientamento devono essere definiti su ogni interfaccia.

La reazione numerica deve essere il funzionale duale completo ottenuto dal residuo, inclusi termine aggiunto consistente e penalità. Per un≠0 il termine con ε(v) dipende dalla traccia delle derivate del test: non è automaticamente rappresentabile dalla sola −σnn+γη un/h. Lavoro virtuale e CBF richiedono quel funzionale completo e lo stesso lift C; ricostruire solo una pressione di faccia perderebbe parte del lavoro. La parità con CBF ASPECT non prova la correttezza di questa reazione.

Una penalità normale semplice ha un errore di consistenza a parametro finito e peggiora il condizionamento: utile solo come controllo dichiarato. Non viene proposta come soluzione per recuperare il kernel o il datum.

## Quasi-null preconditioning: variante G48-P separata

Sul dominio approssimato non sferico, risolvere l'operatore originale con i piccoli autovalori reali. I modi rotazionali approssimati entrano solo nel coarse space/precondizionatore: **nessuna proiezione del RHS, nessun gauge che li tratti come nulli, nessuna correzione della velocità**. Distinguere un'API near-null da un'API nullspace; PETSc è un riferimento concettuale, non è il backend dichiarato del runtime Trilinos qualificato. Una futura implementazione deve verificare il supporto equivalente di AMG/Trilinos o costruire un coarse block privato.

Per G48-S, precondizionare lo spazio velocità sul quoziente del vero kernel, il blocco pressione con massa pesata η⁻¹ e il moltiplicatore con un'approssimazione dello Schur complement D A† Dᵀ (norma di traccia fra H1/2 e H−1/2). La coppia pressione/moltiplicatore condivide un gauge: evitare una diagonale che ignora quel coupling. Misurare spettro, residuo originale e costo, non soltanto iterazioni.

## Prerequisiti prima di chiedere una campagna nativa

1. Specifica completa di mapping/F, C, V/Q/M, viscosità sintetica, quadratura e condizioni meccaniche; nessun UNKNOWN silenzioso. Stabilità/covarianza/interpatch e coercività sul quoziente documentate.
2. Operatori piccoli: geometria coincidente, misura orientata, Green, C/lift, rigidità e compatibilità del carico entro1e-10 secondo le normalizzazioni originali; Jacobiani positivi. Certificare ciò che è dimostrato e separarlo dai campioni.
3. Rango e inf-sup del blocco misto, gauge congiunto unico e assenza di moltiplicatori spuri. Gli spettri discreti finiti non sostituiscono una prova uniforme AMR; conservare il limite della qualifica.
4. Test positivi e negativi per vincoli/hanging nodes, facce/celle possedute, subfacce contate una sola volta, sincronizzazione ghost, riduzioni MPI riproducibili e trasposto del lift. Forza, momento e lavoro virtuale restano gate distinti.
5. Ripetere soltanto i casi G45/G46 effettivamente bloccati, con parità **grezza** u/p/reazione e residuo originale. I gate originali di datum e parità non si sostituiscono con1e-10 generico: importare i valori esatti dai contratti G45/G46.
6. Presentare all'autore formulazione e risultati dei prerequisiti; congelare un contratto nativo futuro con budget prima di eseguire. Questa consegna contiene zero chiamate ASPECT; non autorizza rank expansion o restart nuovi.

## Fonti e interpretazione

- [Juntunen e Stenberg, manoscritto istituzionale](https://math.aalto.fi/reports/a530.pdf): consistenza/stabilità della famiglia Nitsche per condizioni generali; la specializzazione mista normale qui sopra è una proposta ARCANA da qualificare, non un teorema trasferito automaticamente.
- [Weak imposition of the slip boundary condition on curved boundaries for Stokes flow](https://www.sciencedirect.com/science/article/abs/pii/S0021999113005895): confronto diretto Nitsche/moltiplicatori e problema della geometria curva. L'abstract non costituisce una qualifica della variante G48.
- [PETSc MatSetNearNullSpace](https://petsc.org/release/manualpages/Mat/MatSetNearNullSpace/): coarse-space near-null distinto dal nullspace esatto.
- Source audit e progetto precedente: `experiments/r6_thermo_provider_pilot_v1/g47_geometry_g15r_t0_v1/CURVED_SPACE_DESIGN.md`; pin delle evidenze G47/G46 nelle receipt esistenti. Nessun benchmark G44 ripetuto.

## Costo e piano d'implementazione futuro (non autorizzato a eseguire)

- Passo S0: implementare F e restrizioni nella copia privata, quadrature comuni e test di faccia su6celle root,13celle dopo un raffinamento locale e20dopo il successivo. Bound grezzo, prima delle identificazioni: su20celle Q2 vettoriale≤1620DOF locali; Q1 pressione≤160; tracce e arricchimenti portano l'operatore piccolo nell'ordine di poche migliaia di coefficienti. Misurare rango/memoria reali prima di materializzare matrici dense. Nessuna griglia mantellare fisica.
- Passo S1: implementare prima il moltiplicatore normale e il gauge congiunto; confrontare con una singola variante Nitsche solo se bound di traccia e stabilità sono disponibili. Proposta di budget da ratificare nel futuro contratto: al massimo12operatori piccoli (2formulazioni×3mesh×2quadrature),1processo,2GiB per processo,600s per operatore. Sono limiti progettuali, non benchmark misurati o nuove autorizzazioni.
- Passo S2: dopo tutti i gate piccoli, proporre solo i solve sintetici mancanti1/2/4/8rank. Nessun costo di scaling G44 da ripetere. Registrare compile time, RSS/PSS, costo per DOF e iterazioni della nuova geometria/spazio; non riusare le prestazioni MappingQ4 come misure della variante algebrica.
- Stop immediato del candidato al primo fallimento geometrico, del kernel, di Green, del rango o della compatibilità del carico. Conservare l'operatore fallito; non passare a una campagna estesa.
