"""Consistent current handoff views; append-only preserved historical content."""
from pathlib import Path
import argparse
p=argparse.ArgumentParser();p.add_argument('--published',action='store_true');args=p.parse_args()
state='pubblicazione e verifica remota completate; receipt e manifest collegati sotto' if args.published else 'verifiche scientifiche chiuse; confezionamento/pubblicazione delle evidenze in corso'
common=f'''# CURRENT — P1-B / G48, 29 novembre 2026

P1-B SOURCE_CALIBRATED_ORIGINAL_ARCANA confermato dall’autore. Prototipo radiale statico implementato; **12 tentativi di chiusura R/g falliti** nelle famiglie ridotte, nessun interno completo ammesso. **18 test PASS**; controlli EOS indipendenti, conservazione e raffinamento nei domini dichiarati. V1 non qualificata per la radice1e-10; variante privata SLB precision v2 PASS nei punti verificati, senza promuovere i profili v1. Budget EOS4024/4096. Tre alternative composizionali e nove inventari elementali chiusi sono prior da valutare, non materiali assegnati.

G48: formulazione concreta con geometria sferica annidata, arricchimento rigido e moltiplicatore normale; confronto Nitsche/near-null e prerequisiti nel progetto. DESIGN_ONLY, zero ASPECT. G15-R162anni/198solve resta PASS e sigillato; parent integralmente riverificati. P2/P3 aperti; A_FULL_MANTLE_ADAPTIVE e D024/D025 invariati. Nessun M01, nuova traiettoria, solve fisico globale, materiale canonico o avanzamento WORLD_HISTORY. Nessun solve in corso; {state}.

[Handoff completo](../docs/arcana/R6_P1B_RADIAL_REFERENCE_G48_CLOSURE_20261129.md) · [Codice/contratti](../experiments/p1b_radial_reference_v1/README.md) · [G48 formulazione](../experiments/g48_amr_formulation_v1/FORMULATION.md).
'''
extra={
'README':'Read STATUS→NEXT_ACTION→ROADMAP→PROCEDURE→EVIDENCE_INDEX; NEW_CHAT is the bootstrap. Primary manifests and exact source reports override older prose.\n',
'STATUS':'I risultati positivi qualificano solo gli ambiti numerici espliciti. La ricerca locale non dimostra inesistenza/unicità. Dati di lega, soluzione solida completa e copertura/calibrazione dei domini restano blocker del T0.\n',
'NEXT_ACTION':'''1. Completare fonti/domini/licenze per leghe Fe-Ni-leggeri e soluzioni mantellari a sei componenti; chiudere redox/partizionamento. Congelare il prossimo esperimento prima delle prove, ricostruendo tabelle coerenti con precision v2. Non ripetere i vecchi casi ridotti falliti né usare i valori limite come nominali fisici.
2. Portare all’autore alternative composizionali e termiche/rheologiche condizionate, distinguendo prior progettuali e dati calibrati. P2/P3 e valori materiali non selezionati; nessuna promozione fisica.
3. G48: implementazione futura privata e piccoli operatori soltanto sotto nuovo contratto/ambito autorizzato; prima stabilità, geometria/C/lift/kernel/datum e residuo originale. Questa richiesta autorizza progettazione, non nuovi solve nativi.
4. Preservare G15-R e tutti i parent. Proseguire verso il primo sottosistema fisico chiuso (D024), poi Physical T1 e WORLD_HISTORY completo; non usare il prototipo radiale come storia planetaria.
''',
'ROADMAP':'''P1-B: passare dal dimostratore ridotto respinto a un provider composizionale/termodinamico completo e verificato, senza copiare PREM/REM1D. P2 termica e P3 reologia restano alternative condizionate. G48 indipendente: formulazione ora concreta, implementazione/stabilità/MPI ancora da qualificare. Physical T1 richiede un fenomeno chiuso con autorità T0 e interfacce/reazioni reali.

Obiettivo ultimo WORLD_HISTORY210Ma→0ka: geologia/topografia/batimetria, risorse anche marine/acquatiche, Deep con leggi/budget propri, clima/acqua/suoli, flora/fauna, popolazioni e civiltà; query regione/epoca/processo e raffinamento derivato con lineage/incertezza/anchor consistency. Conservare12anchor[200,125,120,20,15,14,13,12,11,10,5,0]ka,CHA-1a66Ma,H0sigillato e500000000000byte provvisori; stored_exact/derived_refinement/missing_resolution espliciti. Nessun avanzamento autorizzato.
''',
'EVIDENCE_INDEX':'''Nuovi root FAIR: `ARCANA_WORLD_EVIDENCE/R6/R6_T0_P1B_RADIAL_REFERENCE_20261129_NEW01` e `R6_G48_AMR_DESIGN_20261129_NEW01`. Contratti iniziali b22e9e08/f447f8eb; differenziazione e804aa54; coordinata2f47ad69; Fe0fb127d8; precisionv2 620af75a. Source/canon/parent audit,18test,EOS,12fallimenti,CSV annotati,stock,figure e controlli indipendenti conservati integralmente. I manifest finali e la receipt collegano codice, archivio e nuova verifica remota. I precedenti bundle G47/G15-R/G43 e relativa receipt restano immutabili.
''',
'NEW_CHAT':'''Leggere prima questo CURRENT e i cinque documenti operativi del ledger, poi l’handoff P1-B/G48 e la receipt. Non riavviare vecchi runner: i root sono write-once/sigillati e le tabelle v1 non superano il gate radice1e-10. Verificare branch/HEAD/status, ricevuta e manifest prima di qualsiasi nuova attività. Il corpus autore v0.3.73 è ora presente su FAIR, ZIP58ce3cc…;303documenti numerati verificati. Non inferire autorizzazioni fisiche da una selezione di famiglia o da prove sintetiche.
'''}
for name in extra:
 path=Path('PROJECT_LEDGER')/(name+'.md');old=path.read_text();start='<!-- P1B_CURRENT_START -->';end='<!-- P1B_CURRENT_END -->'
 if start in old:old=old.split(end,1)[1].lstrip()
 else:old='## Registro storico — non stato corrente\n\n'+old
 block=start+'\n'+common+'\n'+extra[name]
 if args.published:block+='\n[Ricevuta finale](../experiments/p1b_radial_reference_v1/fair_delivery_receipt.json). Codice e archivio GitLFS pubblicati; nuovo clone/cache vuota e inventari estratti verificati.\n'
 path.write_text(block+'\n'+end+'\n\n'+old)
p=Path('PROJECT_LEDGER/LOG.md');p.write_text(p.read_text()+f'\n2026-11-29 — P1-B/G48: {state}. 18testPASS,12chiusure R/gFAIL, v1root1e-10nonqualificata e v2tighterPASS senza cambiofisica;4024EOSqualificationstates upperbound; G48DESIGN_ONLY, G15-Rsigillato, tutti i gate fisici/canonici/historychiusi. Handoff e receipt nel CURRENT.\n')
