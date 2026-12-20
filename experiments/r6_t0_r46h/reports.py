"""Generate quantitative tables from completed measurements, never from targets."""
from inventory import read,W
import csv
from pathlib import Path
out=Path('docs/arcana')
def table(head,rows):
 return '\n'.join(['| '+' | '.join(head)+' |','|'+'---|'*len(head),*['| '+' | '.join(map(str,row))+' |' for row in rows]])
def render():
 perf=read(W/'performance.json');budget=read(W/'horizon_budget.json');pareto=read(W/'pareto.json');query=read(W/'query_stats.json')
 cfg=read(W/'budget_inputs.json');s=read(W/'compression.json');p=read(W/'pivot_summary.json')
 with (W/'windows.csv').open() as f:win=list(csv.DictReader(f))
 def windows():
  for n in (1,2,4,8,16,32,43):
   rows=[r for r in win if int(r['n'])==n]
   yield [n,len(rows),*[round(max(float(r[k]) for r in rows),3) for k in ('wall','cpu','rate')]]
 def queries():
  for k,v in query.items():
   yield [k,v['0']['n'],*[round(v[str(rep)][j],5) for rep in [0,1] for j in ('p50','p95','maximum')]]
 def scenarios():
  for r in budget:
   yield [r['years'],r['scenario'],r['anchors'],r['extra'],round(r['old']/1e9,2),round(r['total']/1e9,2),round(r['shortfall']/1e9,2),round(r['max_anchor']/1e6,3),round(r['rebuild_proxy_s']/86400,1)]
 def trade():
  for k,rows in pareto.items():
   for r in rows:
    yield [k,r['sla'],*[round(r[t]['bytes']/1e9,4) for t in ('uniform','greedy','dp','milp')],len(r['milp']['anchors']),round(r['milp']['max_s'],1),r['gap']]
 raw=perf['results']['raw'];num=perf['results']['numeric']
 (out/'R6_R46H_REPLAY_PERFORMANCE_20261220.md').write_text(f"""# R46-H · Ricostruzione e tempi

I due replay coprono ciascuno 43 transizioni interne per tre rami, {raw['year']:.6f} anni di storia R44. Lo starter originale ha richiesto {raw['wall']:.2f} s complessivi, quello numerico {num['wall']:.2f} s. Ogni esecuzione è rimasta sotto 14400 s. Il ponte dal trasferimento R42 al primo stato R44 è stato provato a parte in 126,61 s. Nessuna reiniezione di stati originali nei due percorsi. A ogni endpoint sono verificati clock, identificatori associati, campi e rapporti fisici senza le durate. Le 44 proposte del controller sono state controllate a partire dalle misure registrate. Gli otto rifiuti storici sono conservati con le cause. Non si dichiara riesecuzione delle prove rifiutate né ricostruzione dei byte di padding.

## Finestre sovrapposte

{table(['Passi','Finestre A+B','Wall max s','CPU max s','Max s/anno'],windows())}

Tutte le finestre contigue sono estratte dai timer delle due catene in memoria. Wall indica il massimo tra i tre tempi di ramo sommati nella finestra. CPU somma i tempi di processo dei rami. I massimi sono indipendenti. Avvio, ripristino e attesa del supervisore compaiono nel wall totale. Le finestre annidate non costituiscono lanci a freddo indipendenti.

{table(['Starter','Indice','Singolo freddo s','Riuso s','Rapporto'],[[x['kind'],x['start'],round(x['cold'],2),round(x['reused'],2),round(x['ratio'],3)] for x in perf['matches']])}

Ogni lancio usa tre gruppi di otto core, BLAS a un thread e kernel nativo a otto. Le due catene simultanee usano le CPU 0–23 e 24–47. Il riferimento singolo usa 0–23. Contesa di memoria, filesystem e allocazione dei core limitano l'interpretazione del confronto. Nessuna evidenza di un guadagno sistematico 2×. Il writer produttivo resta disabilitato. I tempi di costruzione offline includono lettura, codifica, commit e confronto. La costruzione HCH ha richiesto {s['hch_s']:.1f} s, il confronto Morton {s['morton_s']:.1f} s sommando le singole epoche. Questi tempi non misurano il costo aggiuntivo di un writer integrato nel solver.

## Interrogazioni esatte in secondi

{table(['Caso','N','Freddo p50','p95','Max','Ripetuto p50','p95','Max'],queries())}

Il freddo applicativo riapre indici e dipendenze senza svuotare la cache del sistema. Per campi e blocchi il secondo accesso beneficia della LRU. Le letture globali attraversano i tre rami e ricalcolano i digest. I percentili sono statistiche descrittive. Il controllo dei 149 clock è separato dai 18 frame HTTP. Il picco campionato ogni 20 s ha raggiunto {perf['pss']/1e9:.3f} GB PSS, {perf['rss']/1e9:.3f} GB RSS e {perf['scratch']/1e9:.3f} GB di area R46-H. Sono campioni dei processi con directory di lavoro ARCANA. RSS può contare pagine condivise più volte.
""")
 (out/'R6_R46H_HORIZON_BUDGET_20261220.md').write_text(f"""# R46-H · Capacità condizionale

{table(['Anni','Profilo','Regolari','Extra','R45-C GB','R46-H GB','Gap GB','A max MB','Replay giorni'],scenarios())}

Il saldo parte da {cfg['custody']/1e9:.3f} GB misurati dopo la pulizia, inclusi i pivot. Sono aggiunti {cfg['reserve']/1e9:.0f} GB di riserva e {cfg['scratch']/1e9:.0f} GB di lavoro temporaneo prudenziale. Il limite operativo resta 500 GB decimali. Il massimo per ancora vale zero se gli altri costi esauriscono il budget. Il modello conserva il raw storico. La simulazione futura richiederebbe una decisione sulla conservazione raw e sulla ridondanza. Le proiezioni numeriche sono condizionali alla rappresentazione futura e non autorizzano produzione.

Il costo prudenziale per ancora completa è {cfg['anchor']/1e6:.3f} MB, massimo della chiusura Morton osservata più l'intero overhead dell'indice. I flussi di log contano {cfg['log']:.3f} B/anno prima dei moltiplicatori. La capienza temporale divide 14400 s meno {cfg['setup']} s per i tassi {', '.join(f'{x:.5f}' for x in cfg['rates'])} s/anno. Il primo tasso prende il massimo fra due stime sul tratto raggruppato, il secondo usa il replay completo e il terzo il singolo passo più oneroso per anno. È incluso un margine del 25%. Un intervallo più esteso di quello osservato non ha verifica sperimentale. Il costo forward proxy usa separatamente 0,919359 s/anno. Nessun tasso dimostra validità fisica futura.

Per ogni scenario budget_inputs.json mantiene conteggi, cadenze, repliche e supporti R45-C. I domini comprendono materiali e chimica profonda, atmosfera, oceano, idrologia e suoli, vegetazione e fauna, popolazione e insediamenti, eventi, flussi ai confini, raffinamento e cache Viewer. I dati biologici, ecologici, demografici, culturali e tecnologici sono proxy di capacità. Restano da qualificare griglie native, interazioni, stagionalità, migrazioni, speciazione, semi casuali, trasferimenti e causalità. Nessuna deduplicazione tra domini è assunta. La variante lean a copia singola non modifica la politica di backup. Il file sensitivity.csv varia separatamente cadenza, costi, repliche, eventi, velocità e SLA. Il JSON include il confronto incrociato a perimetro costante.

## Ottimizzazione storica

{table(['Formato','SLA s','Uniforme GB','Greedy GB','DP GB','MILP GB','Ancore','Max stimato s','Gap'],trade())}

L'ottimizzazione minimizza i byte a SLA fissato sui 44 stati noti. La DP somma chiusure individuali, il MILP addebita una sola volta ciascun gruppo di blocchi con uguale raggiungibilità. I metadati fissi usano un limite prudenziale. Ogni arco controlla tutti i punti interni, con margine e costo di apertura. Gli SLA di 12 e 24 ore sono soltanto scenari. La futura politica online dovrebbe creare un'ancora prima del superamento del limite, agli eventi irreversibili e ai cambi di legge, mantenendo i passi fisici. Le scelte non sono attivate.
""")
if __name__=='__main__':render()
