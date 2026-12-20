"""Scenario arithmetic only. Zero physical extrapolation authority."""
import json,os,math
from pathlib import Path
import numpy as np
W=Path(os.environ['W'])
def read(name):return json.loads((W/(name+'.json')).read_bytes())
C=read('post_cleanup')['total']
LIMIT=500_000_000_000
RESERVE=40_000_000_000 # 20 GB R45 products + 20 GB operating reserve
T=1047434469304.6006/31557600
horizons=[100000,1000000,21000000,210000000]
profiles=['lean','central','dense']
# (native elements, bytes per element per stored state, sample years, number of independent realizations)
domains={
 'Deep_material_and_chemistry':[(128880,24,1e6,1),(128880*4,48,1e5,3),(128880*64,64,1e4,3)],
 'atmosphere':[(2048*10,24,1e6,1),(8192*20,40,1e5,3),(32768*40,48,1e3,3)],
 'ocean':[(2048*10,24,1e6,1),(8192*32,48,1e5,3),(32768*60,64,1e3,3)],
 'hydrology_soils':[(64442,16,1e6,1),(64442,40,1e5,3),(257768,64,1e3,3)],
 'vegetation_fauna':[(10000,16,1e6,1),(100000,32,1e5,3),(1000000,40,1e3,3)],
 'settlement_population_events':[(100,64,1e4,1),(1000,96,1e3,3),(10000,128,100,3)],
 'boundary_flux_records':[(1024,24,1e5,1),(4096,48,1e4,3),(16384,64,100,3)],
 'refined_region_tiles':[(1024,64,1e6,1),(8192,128,1e5,3),(65536,256,1e3,3)],
 'viewer_LOD':[(1024,8,1e4,1),(16384,12,1e4,1),(64442,32,1e3,3)]}
def ceil(x):return int(math.ceil(x))
def main():
    measured=[read('successor-'+str(i)) for i in (0,3,24,42)]
    rates=[x['parallel_wall_s']/x['dt_y'] for x in measured]
    io=ceil(max(x['setup_and_io_s'] for x in measured))
    # Retain conservative upper overhead per query and account for all modes concurrently.
    sla=14400-io
    assert sla>0
    anchors=read('standalone')
    alloc=[json.loads(line) for line in (W/'migration.jsonl').read_text().splitlines()]
    packed=sum(r['shared']+sum(sum(m['bytes'].values()) for m in r['rows']) for r in alloc)
    overhead=alloc[-1]['allocated']-packed
    assert overhead>=0
    A=max(x['packed'] for x in anchors)+overhead
    log=read('schedule')
    metadata=(log['records']['accepted']['grouped_record_bytes']+log['records']['checkpoints']['grouped_record_bytes']+139*(56+log['records']['events']['record_zstd']/163)+19*112)/log['grouped_years']
    results=[]
    for h in horizons:
        span=h-T
        for j,profile in enumerate(profiles):
            speed=(min(rates[-2:]),max(rates[-2:]),max(rates))[j]
            copies=[1,2,3][j]
            event_pairs=ceil(span*[0.25,4,50][j]/1e6)
            # Distinct pre/post events, no credit for overlap with regular windows.
            extra=2*event_pairs
            n=ceil(span*speed/sla)
            stock={k:ceil(h/cadence)*count*width*branches for k,options in domains.items() for count,width,cadence,branches in [options[j]]}
            # Viewer products are a separate optional store.
            cache=stock.pop('viewer_LOD')
            logs=ceil(metadata*span*[1,1.5,4][j])
            base=C+RESERVE+copies*(logs+sum(stock.values()))+cache
            total=base+copies*(n+extra)*A
            avail=max(0,(LIMIT-base)//copies)
            cap=avail//(n+extra)
            max_intervals=avail//A-extra
            geo_only=C+RESERVE+copies*(logs+(n+extra)*A)
            results.append(dict(years=h,scenario=profile,copies=copies,rate=speed,regular=n,extra=extra,
                retrieval_window_y=sla/speed,per_domain=stock,cache=cache,logs=logs,geo_only=geo_only,
                total=total,shortfall=max(0,total-LIMIT),maximum_anchor=cap,required_factor=A/cap if cap else None,
                speedup=max(1,speed*span/(sla*max_intervals)) if max_intervals>0 else None,
                required_SLA_h=(io+speed*span/max_intervals)/3600 if max_intervals>0 else None,
                verdict='CONDITIONAL_CAPACITY_ONLY' if total<=LIMIT else 'BLOCKED'))
    proof=[]
    for h in horizons:
        span=h-T;n=ceil(span*rates[-1]/sla)
        proof.append(dict(horizon=h,regular=n,all_disk_ceiling=LIMIT//n,net_ceiling=(LIMIT-C-RESERVE)//n,
            geo_min_scenario=C+RESERVE+n*A,forward_proxy_h=span*.919359/3600))
    budget=dict(ledger='R44 clock frozen',physical_admission='UNKNOWN',currency='decimal bytes',
      custody=C,reserve=RESERVE,anchor=A,metadata_envelope=overhead,log_B_y=metadata,setup_s=io,
      replay_rates=rates,profiles=profiles,domain_units='elements, B/element, years/record, branches',
      scenarios=domains,anchor_only=proof,results=results)
    (W/'horizon_budget.json').write_text(json.dumps(budget,indent=2))
    plot(results)
def plot(results):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(1,2,figsize=(11,4.7),layout='constrained')
    for j,p in enumerate(profiles):
        rows=[x for x in results if x['scenario']==p]
        for a,k in zip(ax,['total','regular']):
            a.loglog(horizons,[x[k]/(1e9 if k=='total' else 1) for x in rows],'o-',label=p,color=['#05796a','#2363a5','#af5425'][j])
            a.grid(alpha=.21)
            a.set_xticks(horizons,['100 ka','1 Ma','21 Ma','210 Ma'])
    ax[0].axhline(500,color='black',linestyle='--',label='500 GB')
    ax[0].set_title('Custodia multidominio (GB)')
    ax[1].set_title('Intervalli per replay entro 4 h')
    ax[0].legend()
    fig.suptitle('R45-C · Scenari di capacità, senza avanzamento fisico')
    fig.savefig(W/'horizons.png',dpi=150)
if __name__=='__main__':main()
