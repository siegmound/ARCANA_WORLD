# Stato corrente — P1-R2, G48-S0/S1, HistoryStore — 2026-11-29

P1-B confermato. P1-R2 ha 270/282 tabelle accettate ai punti di prova, 29 controlli differenziali locali e 32 inversioni volumetriche di lega. Equilibrio stabile, copertura delle transizioni e nucleo caldo non qualificati. Zero nuove chiusure radiali. P2/P3 aperti.

G48-S0/S1 PASS su sei operatori seriali, mesh da 6/13/20 celle. Inf-sup decrescente e stabilità uniforme aperta. Zero ASPECT e MPI. HistoryStore PASS sperimentale su sei layout e recupero esatto del checkpoint dell’adapter G15-R. Nessuna qualifica di restart ASPECT o archivio storico produttivo. 27 test verificati anche da nuovo download LFS.

Canon v0.3.73 verificato, G15-R 162 anni regionali sigillato, A_FULL_MANTLE_ADAPTIVE e D024/D025 attivi. Zero M01, spin-up, assegnazioni, solve fisici globali, nuove traiettorie e avanzamenti WORLD_HISTORY.

Consultare STATUS, NEXT_ACTION, ROADMAP, PROCEDURE ed EVIDENCE_INDEX.

[Handoff](../docs/arcana/R6_P1R2_G48_S0S1_HISTORYSTORE_CLOSURE_20261129.md) · [Receipt e manifest](../experiments/p1r2_g48_history_v1/fair_delivery_receipt.json)

---

## Registro storico

<!-- P1B_CURRENT_START -->
# CURRENT — P1-B / G48, 29 novembre 2026

P1-B SOURCE_CALIBRATED_ORIGINAL_ARCANA confermato dall’autore. Prototipo radiale statico implementato; **12 tentativi di chiusura R/g falliti** nelle famiglie ridotte, nessun interno completo ammesso. **18 test PASS**; controlli EOS indipendenti, conservazione e raffinamento nei domini dichiarati. V1 non qualificata per la radice1e-10; variante privata SLB precision v2 PASS nei punti verificati, senza promuovere i profili v1. Budget EOS4024/4096. Tre alternative composizionali e nove inventari elementali chiusi sono prior da valutare, non materiali assegnati.

G48: formulazione concreta con geometria sferica annidata, arricchimento rigido e moltiplicatore normale; confronto Nitsche/near-null e prerequisiti nel progetto. DESIGN_ONLY, zero ASPECT. G15-R162anni/198solve resta PASS e sigillato; parent integralmente riverificati. P2/P3 aperti; A_FULL_MANTLE_ADAPTIVE e D024/D025 invariati. Nessun M01, nuova traiettoria, solve fisico globale, materiale canonico o avanzamento WORLD_HISTORY. Nessun solve in corso; pubblicazione e verifica remota completate; receipt e manifest collegati sotto.

[Handoff completo](../docs/arcana/R6_P1B_RADIAL_REFERENCE_G48_CLOSURE_20261129.md) · [Codice/contratti](../experiments/p1b_radial_reference_v1/README.md) · [G48 formulazione](../experiments/g48_amr_formulation_v1/FORMULATION.md).

Read STATUS→NEXT_ACTION→ROADMAP→PROCEDURE→EVIDENCE_INDEX; NEW_CHAT is the bootstrap. Primary manifests and exact source reports override older prose.

[Ricevuta finale](../experiments/p1b_radial_reference_v1/fair_delivery_receipt.json). Codice e archivio GitLFS pubblicati; nuovo clone/cache vuota e inventari estratti verificati.

<!-- P1B_CURRENT_END -->

## Registro storico — non stato corrente

# ARCANA WorldSim — PROJECT_LEDGER

CURRENT — 2026-11-29: G47 mathematical prerequisite BLOCKED; corrected G15-R162regional years/198native and restart PASS; T0 decision packs ready, all choices open. Scientific work sealed; full GitHub delivery and fresh-download verification complete.

Read [STATUS](STATUS.md)→[NEXT_ACTION](NEXT_ACTION.md)→[ROADMAP](ROADMAP.md)→[PROCEDURE](PROCEDURE.md)→[EVIDENCE_INDEX](EVIDENCE_INDEX.md), D024/D025 in [DECISIONS](DECISIONS.md). [NEW_CHAT](NEW_CHAT.md) is the bootstrap. Primary records and manifests override stale summaries.

[Full G47/G15-R/T0 handoff](../docs/arcana/R6_G47_GEOMETRY_G15R_T0_CLOSURE_20261128.md); [T0 decision packs](../docs/arcana/R6_G47_T0_DECISION_PACKS_20261128.md). Preserve A_FULL_MANTLE_ADAPTIVE and the ultimate causal WORLD_HISTORY objective. No physical or canonical promotion inferred from regional/synthetic qualification.

Consegna finale: evidence commit `d87e06f041e47441779678bf668c9a87f82a01cd`, archivio SHA256`d91c40a3e982dd643a1dbd14a5d05bdb8ce75f60885db04a26848595e62c3bdb`,18checksum e275422membri estratti verificati da clone nuova/cache LFS vuota. [Ricevuta](../experiments/r6_thermo_provider_pilot_v1/g47_fair_receipt_v1.json). Nessun solve in corso.
