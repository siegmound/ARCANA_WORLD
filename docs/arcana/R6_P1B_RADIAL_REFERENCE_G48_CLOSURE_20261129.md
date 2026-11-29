# ARCANA P1-B — prototipo radiale statico e progetto G48

Data:29novembre2026,Europe/Rome. Branch `r6/g36r2-fair-repair-20261127`. Baseline recuperata e letta integralmente: `25c45af31088e5a152e92bcc5b815408455b8bf3`, handoff P1-B del29novembre. Questa consegna riguarda calcoli candidati isolati, non uno stato fisico canonico.

## Esito

**Prototipo1D implementato e verificato nei controlli numerici dichiarati; nessun interno ARCANA completo ammesso.** Le12 chiusure radiali provate nelle famiglie chimiche ridotte falliscono il vincolo simultaneo R/g entro i domini EOS congelati. I fallimenti restano integrali. Il risultato non dimostra che P1-B sia impossibile: limita le famiglie fredde/ridotte eseguite e indica quali dati/modelli servono prima di proporre un interno completo.

**G48: formulazione concreta e prerequisiti presentati, DESIGN_ONLY.** Nessun solve ASPECT. **G15-R resta PASS162anni/198solve regionali e sigillato**, senza nuove traiettorie. P1-B è la scelta dell'autore; P2/P3 e tutti i valori/materiali canonici restano aperti.

## Autorità, fonti e contratto

L'inventario completo dei cinque parent G47/G15-R/T0/G43 e validazione è stato verificato prima delle nuove prove e ricontrollato alla chiusura. SOURCE901cbb4a resta pulito; i precedenti runtime ASPECT non sono stati modificati. Le autorità R6 e le tre librerie geochimiche precedenti hanno gli stessi hash.

Trovato il corpus autorev0.3.73 nel percorso ARCANA su FAIR. ZIP SHA256`58ce3ccdef7a1e395877446948b5e4a06c1316bc1b5a79e9af679b66448778fd`: byte diversi dal vecchio ZIP7dda…, **303 documenti canonici numerati verificati** rispetto ai manifest correnti (307 verifiche,4ripetute). Revisionate le autorità pertinenti00/01/12/17/21/25 e Level0seal. Il modello materiale ordinario è un limite condizionale di coupling Portal trascurabile, non un'assegnazione di Deep nullo. Energia/accessibilità/heat sink/momentum/informazione restano grandezze distinte; nessuna mineralogia genera energia Deep e nessun tasso Deep viene inventato.

Contratto iniziale commitb22e9e08, SHA256`918e28d02957431fbfbe6f0d3bbb1c70781cd7643cbb34267e15acd8d55802a2`; addendum esatto dati/provider prima dell'EOS in f447f8eb, SHA256`05db7ed1e89ead81f6ed485ee1742758e33c3e5ebaadca2cb922f67cd48bfe42`. Variante di differenziazione e804aa54; coordinata radiale2f47ad69; variante mantellare con Fe0fb127d8. Le varianti sono documenti separati; nessun tentativo precedente riscritto.

Budget invariato:64 casi,1024 integrazioni ODE,2milioniRHS,4096 punti di qualificaEOS,80 iterazioni/caso; zero ASPECT/M01/traiettorie/avanzamenti. Due lavori scientifici al massimo, affinità56/57, controlli58/progetto59,BLAS/OMP1thread. Le campagne radiali principali hanno impiegato53.83s+27.14s, senza benchmark G44 ripetuti. Il massimo RSS misurato del test finale è riportato in `final_tests03.resources`; non si inventano misure PSS retroattive delle prime esecuzioni.

Fonti complete acquisite: BurnMan2.1 commit8175d647…, parametri SLB2011 e puroFe SE2015/Brosh, PREM+QL6senzaoceano dal pacchetto originale, REM1D750righe/cards/script/metadata CC-BY4, CI/Pyrolite1995 e conversione originale MIT.19 richieste,16 acquisizioni,3 errori HTTP conservati. Sorgenti/limiti/licenze e DOI nel [catalogo](../../experiments/p1b_radial_reference_v1/SCIENTIFIC_SOURCES.md). Non si dichiara letto il PDF SLB che ha restituito404. Il riferimento bibliografico BurnManSE2015 punta a un articolo Fe–S diverso: la libreria eseguita è **puroFe**, non una EOS di lega. I domini sperimentali dichiarati non sostituiscono la revisione completa delle incertezze originali, ancora incompleta.

## Implementazione e verifiche

Il prototipo risolve dm/dr=4πr²ρ e dP/dr=−Gmρ/r², con EOS e selezione del minimo Gibbs sui vertici stechiometrici non negativi della base dichiarata. Non usa densità PREM per ARCANA e non contiene un fattore di scala libero della densità. Coordinata P decrescente e variabili regolari u=(r/R)²,v=m/r³ evitano interrogazioni EOS a pressione negativa; espansione centrale100m, prova50m, pressione condivisa al CMB e superficieP=0/1bar solo candidata.

Le composizioni eseguite sono Mg–Si–O e Mg–Fe–Si–O, non una miscela mantellare completa. Assenti dal modello ridotto: soluzioni solide complete, basi mineralogiche complete, melt, partizionamento/redox e leghe del nucleo. Non vengono dichiarati assenti dal pianeta. Le proprietà K/Cp/α sono di ramo; non rappresentano derivate attraverso una transizione del primo ordine. h usa la convenzione energetica della sorgente, non chiude la storia di formazione o il bilancio termico evolutivo.

La prima differenziazione Brosh nativa falliva: a200GPa il K differenziale aveva errori0.00329–0.2649 e comparivano proprietà metastabili non positive. La causa numerica era la differenziazione annidata con incrementi1000Pa. Nella copia privata si usano dθ/dP analitica della **stessa** θ e dV/dP con complex-step. Potenziale Gibbs e parametri fisici invariati; sorgente originale e patch conservati. Nessuna modifica al runtime ASPECT.

- 18 test finali PASS: sfere uniformi e a due strati, nove negativi di base e due ulteriori limiti composizionali, per unità/source/layer/elementi/massa/K/pressione/EOS/budget, controlli geochimici/EOS e separazione fra identità simboliche G48 e qualifica nativa.
- 63 controlli differenziali di fase/temperatura con stencil esterni entro il dominio: errore massimo1.52010e-5 contro1e-4. Gli stencil endpoint unilaterali sostituiscono i primi probe centrati, conservati nei log.
- 15 riferimenti indipendenti PASS: BM3+Debye con quadratura e inversione proprie per tre minerali; derivazione CALPHAD60cifre perhcpFe. Errore V massimo1.22538e-8 contro1e-6; perFe V/K al roundoff. È un controllo di queste fasi/punti, non di ogni lega possibile.
- Holdout Gibbs567 punti PASS, massimo relativo5.99974e-8, massimo assoluto0.27259J/mol. Non è una certificazione uniforme delle pressioni di transizione. Conteggio EOS conservativo prima della variante SLB v2 ≤3094/4096.
- Massa e bilancio idrostatico indipendenti PASS per i profili respinti a rtol1e-8 e1e-9 e per centro50m. A1e-9: errori massa2.16258e-8 e3.92944e-8; idrostatica6.73390e-9 e1.32730e-8, sotto1e-6/1e-5. Pressione di interfaccia continua per costruzione.
- Le due prove più larghe a1e-7 **falliscono** la massa:1.71985e-6 e3.98614e-6>1e-6. Restano negative. Le variazioni dei valori integrati nella serie di raffinamento restano≤3.25758e-6<1e-5. Si raccomanda1e-9 per futuri controlli di fase; nessuna tolleranza di accettazione allentata.

L’audit finale distingue anche l’accuratezza EOS di riferimento (1e-6) dal requisito più stretto della radice volumetrica (1e-10). La v1 usata nei profili non qualificava quest’ultimo: residuo inverso massimo6.66286e-8. È stata congelata una variante privata **SLB precision v2**, che stringe soltanto `xtol=V0*1e-14,rtol=1e-13` della stessa equazione di Brent, senza cambiare fisica, parametri o bracket. Su459stati il residuo inverso massimo è8.86310e-14;12riferimenti indipendenti danno errore V≤2.15384e-14. PASS del gate1e-10 nei punti provati; budget EOS totale conservativo4024/4096. Nessun profilo v1 viene ricalcolato o promosso retroattivamente. Il codice blocca ulteriori chiusure planetarie con tabelle v1; l’adozione futura della v2 richiede ricostruzione/qualifica delle tabelle coerenti e il provider composizionale completo.

I log conservano anche il test iniziale con geometria fabbricata fuori dal dominio del suo harness, errori di serializzazione NumPy e ogni tentativo prima/dopo i gate. I profili preliminari sono diagnostici; non vengono retroattivamente descritti come ammessi prima dei controlli.

## Valori calcolati: diagnostici respinti, non nominali fisici

Riferimento condizionale: sfera Newtoniana non rotante, G=6.67430e-11SI,R=6371000m,g=9.82m/s². Questa ipotesi dà M=gR²/G≈5.97201698e24kg; non stabilisce che il parametro canonico g sia puramente gravitazionale. Il termine centrifugo massimo associato al periodo già presente86164.1s è0.033878m/s²; latitudine, forma, atmosfera e oceano non sono assegnati. Sono incertezze strutturali, non corrette con valori terrestri automatici.

Le ottimizzazioni si fermano ai limiti congelati Pc=365GPa,Pcmb=150GPa. **Non sono stime fisiche** di Pc/Pcmb e non giustificano estendere i domini.

| Modello sperimentale,1000K isotermo | R calcolato km | massa kg | g m/s² | frazione massa nucleo | Esito R/g |
|---|---:|---:|---:|---:|---|
| Mg/Si1.2,puroFe nel nucleo |6303.270|5.5699845e24|9.356812|0.250317|FAIL|
| Mg/Si1.2,Fe/(Mg+Fe)0.10nel mantello |6179.280|5.4201636e24|9.474197|0.257236|FAIL|
| Mg/Si1.2,Fe/(Mg+Fe)0.20nel mantello |6051.800|5.2693423e24|9.602693|0.264598|FAIL|
| Mg/Si1.2,Fe/(Mg+Fe)0.30nel mantello |5920.759|5.1176935e24|9.743729|0.272439|FAIL|

Le altre prove variano T300/1000/1500K,Mg/Si0.9/1.2/1.5,Psuperficie0/100000Pa e precisione/centro. Tutti i 12 tentativi di chiusura planetaria falliscono. La ricerca locale vincolata non certifica l’inesistenza di altre soluzioni né l’unicità di un eventuale interno. Non si sceglie la temperatura per ottenere PASS. Il raggio del nucleo circa2968km nei casi limite è un risultato del prototipo, non un CMB terrestre copiato né un valore proposto per il canone.

Le copie annotate contengono r,m,g,P assoluta,T,ρ,K,Cp,α,h,S,G, fasi e frazioni massiche per fase/elemento; maschere esplicite per mancata chiusura R/g, incompletezza della base e stato T0 non ammesso. Deep/storia termica/proprietà di lega restano null/masked. Figure autonome PNG/PDF e CSV completi nell'archivio.

## Alternative composizionali concrete da decidere

Nuovi stock maggiori chiusi, con controlli elementali/serbatoi≤1e-10, presentati come **prior progettuali calibrabili**, non abbondanze osservate di ARCANA o intervalli di confidenza. Frazione di nucleo illustrativa0.30, sensibilità0.20–0.40; nessun raggio CMB imposto. La tabella seguente mostra percentuali massiche del mantello, non fasi assegnate a celle.

| Alternativa | MgO | FeO | SiO₂ | Al₂O₃ | CaO | Na₂O | Nucleo,wt% |
|---|---:|---:|---:|---:|---:|---:|---|
| REFERENCE_METAL_CONTROL |35.8145|11.2661|44.4925|4.5301|3.5297|0.3672|Fe95,Ni5|
| SI_BEARING_REDUCED |40.2830|7.9785|44.4833|3.7743|3.1138|0.3671|Fe90,Ni5,Si5|
| MIXED_LIGHT_ELEMENTS |32.2997|14.3939|43.7738|5.1998|3.8812|0.4515|Fe88,Ni5,Si3,O3,S1|

Mg/Si candidato1.10–1.35,Fe/(Mg+Fe)0.10–0.20; controlli sorgente CI:Mg/Si1.04704 e Pyrolite:1.25459,Fe/(Mg+Fe)0.10674. Non si trasforma la crosta/DM in bulk silicate planet. Fe2+ è una convenzione degli stock, non un'equilibrazione redox dimostrata. Elementi minori e volatili rimangono decisioni aperte, non zeri fisici impliciti. Gli stock per tutte e tre le frazioni di nucleo sono nel JSON, con inventari globali per elemento.

**Raccomandazione motivata:** usare REFERENCE_METAL_CONTROL come prossimo controllo del provider, perché separa l'effettoNi dalla complessità delle leghe leggere; confrontarlo con le altre due famiglie senza adottarlo come composizione ARCANA. Prima di proporre un profilo ammesso servono EOS di lega con mixing/phase relations e domini/licenza verificati, soluzione mantellare a sei componenti, redox/partizionamento e copertura delle fasi. La qualifica del puroFe non si trasferisce alle leghe, e la chiusura aritmetica di uno stock non prova equilibrio chimico. Non esiste ancora un nominale fisico completo da ratificare.

## Confronto indipendente terrestre

| Controllo | massa integrata kg | g integrata m/s² | Pc integrata GPa | I/(MR²) |
|---|---:|---:|---:|---:|
| PREM+QL6senzaoceano |5.975469805e24|9.82567895|364.115887|0.33093714|
| REM1D |5.972504655e24|9.82080325|364.145943|0.33069740|

Integrazione indipendente diρ tabulata lineare per strato; massa/inertia polinomiali esatte per quell'interpolante, pressione conGauss16. Non sono risultati ARCANA. REM1D originale riporta Pc364.1343GPa e gsuperficie9.820512: le discrepanze dovute a tabella/interpolazione sono registrate, non eliminate con fitting. Interfacce duplicate conservate, nessuno smoothing di materiali. PREM94righe non ha la precisione della parametrizzazione originale continua. Nessun valore Earth è stato obiettivo delle ottimizzazioni ARCANA.

## G48 e seguito P2/P3

[Formulazione completa G48](../../experiments/g48_amr_formulation_v1/FORMULATION.md): sei patch sferiche algebriche, restrizione affine dei figli senza reinterpolazione, baseQ2/Q1 candidata arricchita con tre rotazioni analitiche globali e moltiplicatore normale. Gauge congiunto(p+c,λ+c), inf-sup congiunta e residuo dell'equazione originale. Nitsche normale mista consistente/aggiunta consistente come alternativa; bound di penalità da dimostrare. Sul dominio non sferico, precondizionare modi piccoli reali senza rimuoverli dal problema. Sono presentati costo e stop rule per operatori piccoli futuri; zero nuove chiamate native. Identità simboliche10/10PASS non equivalgono a stabilità/AMR/MPI qualificate.

| Decisione aperta | Alternative condizionate a P1 | Gate prima di valori fisici |
|---|---|---|
| P2termica | adiabatica coerenteEOS con lid/TBL; stratificazione termochimica; controlli isotermi solo diagnostici | dT/dP=αT/(ρCp),entropia/fasi,energia e sorgenti; niente Ts/Tcmb/flux simultanei arbitrari. La colonna Tp1638.8K resta valida soltanto nel suo dominio0–300km, non viene sovrascritta o extrapolata. |
| P3reologia | Newtoniana come controllo; diffusione/dislocazione composita; plasticità/damage solo con autorità specifica | leggi e dominiPT/fase, dissipazione≥0,feedback termomeccanico, origine fisica delle soglie. Nessuna viscosità scelta per ottenere il risultato desiderato. |
| Primo sottosistema chiuso | inizializzatore statico completo e poi problema meccanico sintetico compatibileG48; successivamente interfaccia SHELLS–ASPECT | OneBar e mantello risolto disgiunti, pressione di riferimento distinta da reazione normale, H/C/lift, forza/momento/lavoro, conservazione del trasferimento e proprietà MPI. Nuova autorità per assegnazioni e solve fisici. |

Nessuna selezione P2/P3 è avvenuta. Non si usa spin-up per mascherare un T0 incompleto. D024 richiede gli engine necessari al fenomeno chiuso, non tutti gli engine planetari indiscriminatamente.

## Consegna e obiettivo successivo

Codice, test, contratti, risultati e licenze: `experiments/p1b_radial_reference_v1/`; progettoG48: `experiments/g48_amr_formulation_v1/`. Due nuovi root di evidenza `R6_T0_P1B_RADIAL_REFERENCE_20261129_NEW01` e `R6_G48_AMR_DESIGN_20261129_NEW01`. Manifest separati, archivio completoGitLFS su branch evidence e receipt esterna con commit/SHA e verifica di un nuovo download; i bundle sigillati non vengono riscritti. Comandi nelREADME e nella receipt finale. Il successivo commit di consegna lega i riferimenti di pubblicazione senza introdurre nuove prove.

Restano da risolvere dati/autorità del provider composizionale completo, inferenza non univocaR/g e scelte autoreP2/P3; perG48 implementazione, stabilità uniforme, C/lift e qualifica nativa. Non ripetere le famiglie fredde fallite senza un nuovo prerequisito scientifico. G15-R e tutti i suoi fallimenti storici restano integri.

PhysicalT1 è una tappa. Il percorso conserva WORLD_HISTORY210Ma→0ka,12anchor[200,125,120,20,15,14,13,12,11,10,5,0]ka,CHA-1a66Ma,H0sigillato e budget storage provvisorio500000000000byte. HistoryStore deve distinguere stored_exact/derived_refinement/missing_resolution, lineage dei checkpoint, maschere degli unknown, query regione/epoca/processo e raffinamento con convergenza/incertezza/consistenza degli anchor. La storia completa include geologia, batimetria, risorse naturali anche marine/acquatiche, Deep con leggi e budget propri, clima/acqua/suoli, flora/fauna,popolazioni/insediamenti/civiltà. Nessun passaggio è sostituito dal solo mantello o dal prototipo1D.

`A_FULL_MANTLE_ADAPTIVE`;D024/D025ACTIVE;physical_T1=null;mantle_initial_state_admitted=false;mantle_provider_qualified=false;scientific_promotion=false;physical_acceptance=false;global_solve_authorized=false;WORLD_HISTORY_PRODUCTION_AUTHORIZED=false;M01_engine_executions=0;material_assignments=0;ARCANA_global_solves=0;WORLD_HISTORY_advance_years=0. Nessun nuovo solve regionale o avanzamento temporale.

## Pubblicazione verificata

Codice scientifico `5ba06d570572e46ea433035020891b1d8aff3674`; evidenze sul branch `evidence/p1b-g48-20261129-new01`, commit `08c5f1c8b8426f6bd187b230886594953b5a70e9`. Archivio GitLFS **81722864 byte**, SHA256`5f57f5da9fbd20902095ef11936693bd712ca82e619af3f8b67884ddbfbdf699`. Manifest P1-B`986030294e86e7617d8996fad186ad69b209b65a3565073786caacbdb4cf57c0`; G48`bab4b6cc9e9f9f07c1581856fe32cb8c5ee0e33d97504b3531a5426f42c30a14`. Nuovo clone, cache LFS inizialmente vuota,5298file/membri inventariati verificati,18test ripetuti PASS sulla copia remota e inventari immutati dopo i test.

[Ricevuta finale e comandi completi di ripristino](../../experiments/p1b_radial_reference_v1/fair_delivery_receipt.json), [verifica del download](../../experiments/p1b_radial_reference_v1/fresh_remote_verification.json). I manifest e i bundle scientifici sono rimasti immutati durante la pubblicazione. Il commit della receipt/ledger è successivo al commit scientifico e non modifica i risultati.
