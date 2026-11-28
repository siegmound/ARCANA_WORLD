# CURRENT — roadmap dopo G46, 2026-11-28

[Handoff G46](../docs/arcana/R6_G46_GAUGE_DATUM_NATIVE_RESTART_CLOSURE_20261128.md); [decisioni T0 e contratto G15](../docs/arcana/R6_G46_T0_DECISIONS_G15_EXECUTABLE_CONTRACT_20261128.md).

1. HPC G44 qualificato nello scope sintetico, G45 uniforme MPI e traccia AMR nel ramo dichiarato conservati. G46 restart nativo same/rank-change1/2/4/8PASS nel caso bounded; nessuna qualifica fisica globale implicita.
2. Gauge/datum: nuova variante coerente di geometria AMR, moti rigidi, tangenzialità e divergenza. Modi vicini al kernel non nulli; residuo originale saddle1.138e-6 e parità grezza fine ancora fuori soglia. Nessuna proiezione/fitting; esaminare prima gli operatori piccoli conservati.
3. A interfaccia: G36-R2/G37/G37B→trasferimento su mesh SHELLS/ASPECT reali e non coincidenti, lavoro/risultanti/momenti e reazione normale fisica; evitare doppio conteggio della colonna OneBar irrisolta.
4. B mantello completo:10decisioni T0 concrete su geometria interna/EOS/P/termica/composizione/acqua/reologia/flussi/perturbazioni/interfaccia/maschere, con autorità e ammissione. G43 condizionale e B6K geometrico non sono inizializzatori3D; M01 non selezionato.
5. C G15 corretto162anni indipendente: proposta JSON e preflight eseguibili, sorgenti FB2 slopey/sinA band/CSR e input T0 non evoluti verificati. Nuova inizializzazione meccanica e adapter di traiettoria da qualificare, poi matched halving/restart/massa/energia/stress/dissipazione. Nessuna nuova traiettoria autorizzata.
6. D-024 minimo sottosistema fisicamente chiuso→Physical T1→WORLD_HISTORY210Ma→0ka, ultimi200ka inclusi. Risorse naturali/Deep, clima/acqua/erosione/suoli/biomi, flora/fauna e popolazioni/civiltà; HistoryStore causale con query e raffinamento regione-epoca-processo, lineage/convergenza/incertezza,12anchor/CHA-1/H0 e500000000000byte provvisori. Nessun gate universale di tutti gli engine.

A_FULL_MANTLE_ADAPTIVE; D_024=D_025=ACTIVE; physical_T1=null; scientific_promotion=false; physical_acceptance=false; mantle_initial_state_admitted=false; mantle_provider_qualified=false; global_solve_authorized=false; WORLD_HISTORY_PRODUCTION_AUTHORIZED=false; material_assignments=M01_engine_executions=ARCANA_solves=additional_time_advance_years=0.

G47/G15-R/T0 newly authorized2026-11-28: separate frozen contracts in g47_geometry_g15r_t0_v1. Geometry static only, conditional regional162yr/288solves after corrected T0 gate, T0 decision packs only. Disjoint A0..49, B60/61, offline62, compile63; previous G46 verdict unchanged. Fresh write-once roots per lane; preflight underway, no new solve result yet.


G47 gate update: nested Q1 mechanical boundary prerequisite FAIL; curved compatible FE formulation remains design-only, not old-Q2 qualification. Corrected regional T0 PASS permits independently authorized G15-R trajectory through162yr/288solves; T0 decision packs ready for author family selections. D-024 independent lanes preserved.


G15-R compute schedule amendment before NEW03: independent coarse/half chains on52/53 band,54/55 CSR; coordinators60/61;32GiB reserved maximum native PSS. Same-state CSR solve reused only when all7native input files match exact bytes, with full iteration/final parity still evaluated; otherwise fresh solve. No change to scientific method, native288 cap,162yr cap or tolerances.


G15-R corrected-region milestone2yr accepted; proceed independently through original macro schedule to162maximum under288calls, then true same-provider checkpoint restart gate. G47 remains math-prerequisite BLOCKED, pressure/raw-rank unchanged; T0 author packs ready independently. Full world history remains the target; synthetic/regional qualification is not physical global admission.
