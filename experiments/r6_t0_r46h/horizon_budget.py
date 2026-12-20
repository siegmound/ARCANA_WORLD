"""Recompute decimal bytes from measured inputs only, without ARCANA runtime."""
from pathlib import Path
import math,json,sys,csv
def calculate(data,k,x=1):
 t=data['T'];C=data['custody'];A=data['anchor'];pool=500_000_000_000
 profile=['lean','central','dense'];ceil=math.ceil
 rows=[]
 for old in data['baseline']['results']:
  h=old['years'];span=h-t;s=old['scenario'];j=profile.index(s)
  copies=old['copies'] if k!='copies' else x
  rate=data['rates'][j]/(x if k=='speed' else 1)
  sla=(14400 if k!='sla' else x)-data['setup']
  n=ceil(span*rate/sla)
  extra=2*ceil(span*[.25,4,50][j]/1e6*(x if k=='event' else 1))
  logs=ceil(span*data['log']*[1,1.5,4][j]*(x if k=='logs' else 1))
  unit=ceil(A/(x if k=='codec' else 1));history=(n+extra)*unit
  stock={name:ceil(h/(step*(x if k=='cadence' else 1)))*count*width*branches for name,spec in data['baseline']['scenarios'].items() for count,width,step,branches in [spec[j]]}
  cache=stock.pop('viewer_LOD');domains=ceil(sum(stock.values())*(x if k=='domains' else 1))
  base=C+data['reserve']+data['scratch']+cache+copies*(logs+domains)
  total=base+copies*history;avail=max(0,(pool-base)//copies)
  cap=avail//(n+extra);max_n=avail//unit-extra
  same=total-C+data['baseline']['custody']
  rows.append(dict(years=h,scenario=s,copies=copies,custody=C,reserve=data['reserve'],scratch=data['scratch'],history=history,anchors=n,extra=extra,unit=unit,log=logs,domains=domains,cache=cache,replication=(copies-1)*(history+domains+logs),total=total,old=old['total'],old_custody_new_policy=same,new_custody_old_policy=old['total']-data['baseline']['custody']+C,shortfall=max(0,total-pool),max_anchor=cap,compression_needed=unit/cap if cap else None,rate=rate,interval=sla/rate,speedup=max(1,span*rate/(sla*max_n)) if max_n>0 else None,required_sla_h=(data['setup']+span*rate/max_n)/3600 if max_n>0 else None,forward_proxy_s=span*.919359,rebuild_proxy_s=span*rate,observed_span_exceeded=sla/rate>data['observed_years'],capacity='CONDITIONAL' if total<=pool else 'BLOCKED',physical='UNKNOWN',per_domain=stock))
 return rows
def write_csv(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def run(src,dest):
 data=json.loads(src.read_bytes());rows=calculate(data,'base')
 (dest/'horizon_budget.json').write_text(json.dumps(rows,indent=2,sort_keys=True))
 write_csv(dest/'budget_breakdown.csv',[{k:v for k,v in r.items() if k!='per_domain'} for r in rows])
 out=[]
 for k,values in dict(speed=[.5,2,5,10,100],codec=[.5,2,5,10,100],event=[0,.5,2,10],domains=[.1,.5,2,10],logs=[.1,2,10],copies=[1,2,3],cadence=[.5,2,10],sla=[900,3600,14400,43200,86400]).items():
  for x in values:
   for r in calculate(data,k,x):out.append(dict(factor=k,value=x,years=r['years'],scenario=r['scenario'],bytes=r['total'],gap=r['shortfall']))
 write_csv(dest/'sensitivity.csv',out)
 write_csv(dest/'pareto_capacity.csv',[r for r in out if r['factor']=='sla'])
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
