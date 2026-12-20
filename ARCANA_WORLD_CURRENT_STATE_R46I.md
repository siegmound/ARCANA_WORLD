> Fotografia storica del parent. [Usare il nuovo handoff di sospensione](ARCANA_SUSPENDED_CURRENT_STATE.md).

# ARCANA WorldSim · R46-I · 2026-12-20

**Fermo a R44. Produzione NOT_AUTHORIZED.** R46-I è amministrativa (REMOTE_VERIFIED). Ultima qualifica scientifica R46-H. Avanzamenti in questa fase 0. Un solo run operativo, inattivo.

- Repository siegmound/ARCANA_WORLD, ramo `r6/g36r2-fair-repair-20261127`. Parent R46-H `277ea4fc0f919f2313a84ab12a77eb5f29dafe7d`.
- Checkpoint `r6checkpoint_ad7337d039d61a10f3bf31901e5e0a091521454648da8a0d9a12d8d76eea80be`
- Clock fisico 1047434469304.6006 s, 33.191,195442765 anni giuliani da T0. L'età canonica è indipendente.
- 149 checkpoint, 44 storie ereditate, tre modalità reologiche, 132 stati R44, 163 crossing di eleggibilità SOURCE e 8 rifiuti. Nessuna rottura dedotta.
- CANON_R_G_SCOPE PASS, T0-R-D CLOSED_1_OF_8, WORLD_HISTORY invariata, M01 inattivo.
- Campagna 310,164,307,968 B, residuo 189,835,692,032 B. Albero complessivo 569,553,571,840 B. Cleanup PARTIAL per dipendenze condivise.
- R47-P proposta, previa autorizzazione distinta. R48 verso 100 ka solo dopo qualifica e nuovo mandato.

SHA256 della vista JSON `4e03ed79fbbedc2cc714709026316c45dbf52d79beeab45d2b9a1141bf236634`.

## Continuazione in una nuova chat

Aprire [START HERE](https://github.com/siegmound/ARCANA_WORLD/blob/r6/g36r2-fair-repair-20261127/PROJECT_LEDGER/README.md), verificare il ramo remoto e leggere la prima transazione di STATUS. Riferimento amministrativo [R46-I](https://github.com/siegmound/ARCANA_WORLD/blob/4bff386e1afb33befd67a86d966125c4d2486a20/experiments/r6_t0_r46i/receipt.json). Verificare esternamente il commit che contiene questa vista. Main e il ramo scientifico hanno cronologie diverse. Il vecchio ARCANA_WORLD_CURRENT_STATE(1).md riguarda R5.14 su main 15ef285e554658125744056ec9266d9b0ed4c0ba. I riferimenti PRE-B0 e R15 sono storici.

R3.26 conserva l'autorità del bridge, R4.34 quella del selector, R5.7 il seal nella sua linea. AnchorBridge del 21 settembre 2026 resta un requisito R5.17 per il raffinamento selettivo. Il canone autoriale, le decisioni D-024 e D-025 e i contratti P1-B, Init B, P2, P3 e A_FULL_MANTLE_ADAPTIVE mantengono i rispettivi ambiti. Non modificare ZIP, SOURCE, PRE o contratti upstream. La traiettoria R6 è sperimentale condizionata alla continuità del modello Maxwell-plastico e al rinnovo limitato del forcing. Nessuna qualifica generale della fisica planetaria.

## Capacità e limiti

Obiettivo a lungo termine di 210 Ma con Deep, risorse, clima, oceani, flora, fauna, società ed esplorazione multiscala. MOM6 Contract B PASS per tre coupon, ExoPlaSim PASS nella finestra breve e verifiche manufactured separate. Accoppiamento geografico completo UNKNOWN. ASPECT AMR seriale FAIL, MPI subordinato. Conservare tutte le prove negative.

R46-H ha confrontato due catene continue di 43 transizioni per ramo, 258 confronti in 7626,08 s raw e 7553,67 s numeric. Schedule registrato PASS, controller PARTIAL, rifiuti non rieseguiti. Writer produttivo da qualificare. Nove pivot Morton 3,285499904 GB con log di 601257 B. Morton completo 16,175067136 GB, delta nativo 25,105117184 GB (NO_GAIN), raw con ingresso 32,788045824 GB protetto. Custodia campagna finale R46-H 310,735396864 GB dopo 175,909875712 GB preesistenti recuperati nell'intero ambiente. Proiezioni centrali condizionali R46-H di 384,21 GB a 100 ka e 471,89 GB a 1 Ma. 21 e 210 Ma BLOCKED.

In R46-I restano 13 checkout di riferimento o sviluppo. Limiti cautelativi 500 GB decimali di campagna incluso scratch, 500 GB RAM aggregata, quattro ore per esecuzione. L'intero albero supera 500 GB. Replica su dispositivo indipendente UNKNOWN. Non cancellare hold, cache o archivi sulla base dei soli nomi.

## Custodia e ricerca

L'archivio FAIR R44 è autorità byte-exact. I pivot FAIR R46-H consentono ricostruzione numerica sullo stesso ABI. La catena replay segue lo schedule. GitHub ospita 22 derivati R46-H dei 283 file privati. Il ripristino remoto R46-H con cache LFS vuota è stato verificato in quella fase. R46-I pubblica solo codice e metadati. I 18 frame HTTP verificati su due Viewer coprono il catalogo di 105 ancore. Accesso grafico alle altre 44 UNKNOWN.

Da un clone pulito del ramo R6, con DB nuovo in una directory privata, usare

```bash
python scripts/arcana_index.py build
python scripts/arcana_index.py verify
python scripts/arcana_index.py checkpoint 1047434469304.6006
python scripts/arcana_index.py search P03/P09
python scripts/arcana_index.py restore-plan r6checkpoint_ad7337d039d61a10f3bf31901e5e0a091521454648da8a0d9a12d8d76eea80be
```

Confrontare sempre inventario, SHA e ABI prima di usare una copia. [Restore R46-I](https://github.com/siegmound/ARCANA_WORLD/blob/4bff386e1afb33befd67a86d966125c4d2486a20/experiments/r6_t0_r46i/RESTORE.md) · [Ricevuta R46-H](https://github.com/siegmound/ARCANA_WORLD/blob/277ea4fc0f919f2313a84ab12a77eb5f29dafe7d/experiments/r6_t0_r46h/receipt.json) · [Cold restore](https://github.com/siegmound/ARCANA_WORLD/blob/277ea4fc0f919f2313a84ab12a77eb5f29dafe7d/experiments/r6_t0_r46h/RESTORE.md).

- [CAUSAL_HISTORY](https://github.com/siegmound/ARCANA_WORLD/blob/277ea4fc0f919f2313a84ab12a77eb5f29dafe7d/docs/arcana/R6_R46H_CAUSAL_HISTORY_20261220.md)
- [CLEANUP](https://github.com/siegmound/ARCANA_WORLD/blob/277ea4fc0f919f2313a84ab12a77eb5f29dafe7d/docs/arcana/R6_R46H_CLEANUP_20261220.md)
- [REPLAY_PERFORMANCE](https://github.com/siegmound/ARCANA_WORLD/blob/277ea4fc0f919f2313a84ab12a77eb5f29dafe7d/docs/arcana/R6_R46H_REPLAY_PERFORMANCE_20261220.md)
- [HORIZON_BUDGET](https://github.com/siegmound/ARCANA_WORLD/blob/277ea4fc0f919f2313a84ab12a77eb5f29dafe7d/docs/arcana/R6_R46H_HORIZON_BUDGET_20261220.md)

Scienza R46-H `ed640442dd16f03a19cdafbcc11a413f378b1496`. Evidenza `d64138f99340baafb80f35ada63409494278009c`. La verifica amministrativa R46-I conserva 156 regressioni e 16 prove writer, formato e HCH. Nessun replay produttivo.

## Blocco di esecuzione

Prima di qualsiasi avanzamento servono writer online, controller e 8 rifiuti, P03/P09 e irreversibilità, solver, replica indipendente, forcing a 33738.945771 anni, margine al limite 0.001. Nessun nuovo passo, nemmeno verso 100 ka. Chiedere prima un mandato specifico per R47-P e successivamente uno distinto per l'evoluzione.
