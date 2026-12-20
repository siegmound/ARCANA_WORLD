"""Generate R46-I views from the immutable transaction and receipts."""
import hashlib
import json
import sys
from pathlib import Path

L = Path('PROJECT_LEDGER')
HERE = Path('experiments/r6_t0_r46i')
PARENT = '277ea4fc0f919f2313a84ab12a77eb5f29dafe7d'
URL = 'https://github.com/siegmound/ARCANA_WORLD/blob/'


def put(path, text):
    if '--check' in sys.argv:
        if path.read_bytes() != text.encode():
            raise ValueError(path)
    else:
        path.write_text(text)


def read(path):
    return json.loads(path.read_bytes())


def generate():
    ledger = (L / 'STATUS.md').read_text()
    event = json.loads(ledger.split('<!-- R46I:ADMIN:1\n')[1].split('\n-->')[0])
    receipt = read(HERE / 'receipt.json')
    parent = read(HERE.parent / 'r6_t0_r46h/receipt.json')
    if event['parent'] != PARENT or event['checkpoint'] != parent['checkpoint'] or event['delta_s'] != 0:
        raise ValueError('baseline')
    if event['manifest'] != receipt['manifest_sha256'] or receipt['physical_advances'] != 0:
        raise ValueError('custody')
    publication = None
    if '<!-- R46I:PUBLISH:1\n' in ledger:
        publication = json.loads(ledger.split('<!-- R46I:PUBLISH:1\n')[1].split('\n-->')[0])
    status = 'REMOTE_VERIFIED' if publication else 'LOCAL_VERIFIED'
    gates = ['writer online', 'controller e 8 rifiuti', 'P03/P09 e irreversibilità',
             'solver', 'replica indipendente', 'forcing a 33738.945771 anni, margine al limite 0.001']
    roadmap = 'R47-P proposta, previa autorizzazione distinta. R48 verso 100 ka solo dopo qualifica e nuovo mandato.'
    physical = parent['checkpoint']
    custody = (publication or receipt)['custody']
    branch = 'r6/g36r2-fair-repair-20261127'
    state = dict(schema='ARCANA.continuation/1', as_of=event['date'], repo='siegmound/ARCANA_WORLD',
                 branch=branch, parent_closure=PARENT, latest_verified_phase='R46-I',
                 latest_physical_phase='R44', latest_scientific_phase='R46-H',
                 physical_advances=0, checkpoint_id=physical, clock_s=parent['clock_s'],
                 julian_years=parent['clock_s']/31557600, production_authorization='NOT_AUTHORIZED',
                 canonical_scope_state={'CANON_R_G_SCOPE':'PASS', 'T0-R-D':'CLOSED_1_OF_8',
                                        'WORLD_HISTORY_advances':0,'M01':False},
                 transaction=event, publication=publication, status=status, open_gates=gates,
                 next_action=roadmap, evidence_refs=dict(R46H=parent['evidence_commit'],
                 science='ed640442dd16f03a19cdafbcc11a413f378b1496',
                 R44='2e5e6344290a4f048a3c0719a9e2766695ad4fa8',
                 R46I=receipt), custody=custody, R46H_gates=parent['gates'],
                 history=dict(checkpoints=149, inherited=44, R44_states=132, branches=3,
                              eligibility=163, rejected=8), status_by_lineage={
                 'R3':'R3.26 bridge', 'R4':'R4.34 selector', 'R5':'R5.7 seal, R5.14 historical, R5.17 design',
                 'R6':'R44 conditional, stopped', 'authorial':'independent, unchanged'})
    data = json.dumps(state, sort_keys=True, indent=2, ensure_ascii=False)+'\n'
    put(L / 'CURRENT_STATE.json', data)
    put(Path('CONTINUATION_STATE.json'), data)
    sha = hashlib.sha256(data.encode()).hexdigest()
    put(L / 'OPEN_GATES.md', '# R47-P · gate aperti\n\n' +
        ''.join('- '+g+'\n' for g in gates) + '\nNessun evento irreversibile autorizzato. [Decisioni](DECISIONS.md)\n')
    put(L / 'ROADMAP.md', '# Roadmap proposta · nessun permesso operativo\n\nR46-I conclusa. '+roadmap+
        '\n\n[Gate](OPEN_GATES.md) · [Roadmap storica]('+URL+PARENT+'/PROJECT_LEDGER/ROADMAP.md)\n')
    campaign, tree = custody['campaign'], custody['tree']
    overview = f"""# ARCANA WorldSim · R46-I · {event['date']}

**Fermo a R44. Produzione NOT_AUTHORIZED.** R46-I è amministrativa ({status}). Ultima qualifica scientifica R46-H. Avanzamenti in questa fase 0. Un solo run operativo, inattivo.

- Repository siegmound/ARCANA_WORLD, ramo `{branch}`. Parent R46-H `{PARENT}`.
- Checkpoint `{physical}`
- Clock fisico {parent['clock_s']} s, 33.191,195442765 anni giuliani da T0. L'età canonica è indipendente.
- 149 checkpoint, 44 storie ereditate, tre modalità reologiche, 132 stati R44, 163 crossing di eleggibilità SOURCE e 8 rifiuti. Nessuna rottura dedotta.
- CANON_R_G_SCOPE PASS, T0-R-D CLOSED_1_OF_8, WORLD_HISTORY invariata, M01 inattivo.
- Campagna {campaign:,} B, residuo {500000000000-campaign:,} B. Albero complessivo {tree:,} B. Cleanup PARTIAL per dipendenze condivise.
- {roadmap}

SHA256 della vista JSON `{sha}`.
"""
    put(L / 'CURRENT_STATE.md', overview+'\n[Stato JSON](CURRENT_STATE.json) · [Handoff](../ARCANA_WORLD_CURRENT_STATE_R46I.md) · [Cronologia](STATUS.md)\n')
    refs = URL + PARENT + '/'
    links = ''.join(f'- [{tag}]({refs}docs/arcana/R6_R46H_{tag}_20261220.md)\n'
                    for tag in ('CAUSAL_HISTORY','CLEANUP','REPLAY_PERFORMANCE','HORIZON_BUDGET'))
    pin = publication['commit'] if publication else branch
    put(Path('ARCANA_WORLD_CURRENT_STATE_R46I.md'), overview+f"""
## Continuazione in una nuova chat

Aprire [START HERE]({URL}{branch}/PROJECT_LEDGER/README.md), verificare il ramo remoto e leggere la prima transazione di STATUS. Riferimento amministrativo [R46-I]({URL}{pin}/experiments/r6_t0_r46i/receipt.json). Verificare esternamente il commit che contiene questa vista. Main e il ramo scientifico hanno cronologie diverse. Il vecchio ARCANA_WORLD_CURRENT_STATE(1).md riguarda R5.14 su main 15ef285e554658125744056ec9266d9b0ed4c0ba. I riferimenti PRE-B0 e R15 sono storici.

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
python scripts/arcana_index.py restore-plan {physical}
```

Confrontare sempre inventario, SHA e ABI prima di usare una copia. [Restore R46-I]({URL}{pin}/experiments/r6_t0_r46i/RESTORE.md) · [Ricevuta R46-H]({refs}experiments/r6_t0_r46h/receipt.json) · [Cold restore]({refs}experiments/r6_t0_r46h/RESTORE.md).

{links}
Scienza R46-H `{state['evidence_refs']['science']}`. Evidenza `{parent['evidence_commit']}`. La verifica amministrativa R46-I conserva 156 regressioni e 16 prove writer, formato e HCH. Nessun replay produttivo.

## Blocco di esecuzione

Prima di qualsiasi avanzamento servono {', '.join(gates)}. Nessun nuovo passo, nemmeno verso 100 ka. Chiedere prima un mandato specifico per R47-P e successivamente uno distinto per l'evoluzione.
""")


if __name__ == '__main__':
    generate()
