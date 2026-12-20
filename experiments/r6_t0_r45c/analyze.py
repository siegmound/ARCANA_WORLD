"""Empirical summaries with no assumptions about a universal entropy floor."""
import numpy as np
from pathlib import Path
import os,json,csv
from collections import defaultdict, Counter
W=Path(os.environ['W'])
def rows(name):
    with (W/(name+'.csv')).open() as f:yield from csv.DictReader(f)

def stats(x):
    return dict(n=len(x),mean=float(np.mean(x)),p50=float(np.median(x)),p95=float(np.percentile(x,95)),worst=float(np.max(x)))
def run():
    data=list(rows('field_inventory'))
    assert len(data)==44*3*27
    assert sum(int(x['raw']) for x in data)==54543295251
    res=dict(raw=sum(int(x['raw']) for x in data),unique_packed=sum(int(x['first_packed']) for x in data),
             depth=max(int(x['depth']) for x in data),models=(W/'models.npz').stat().st_size)
    profiles=defaultdict(list)
    for x in rows('entropy'):
        if x['epoch']=='test' and x['field']=='stress':
            for k in ('entropy_bits','heldout_bits','byte_pair_MI_bits','pad_bits','zero_fraction'):
                if x[k]:profiles[x['predictor']+'/'+k].append(float(x[k]))
    res['stress']={k:stats(v) for k,v in profiles.items()}
    cost=defaultdict(list);counts=Counter()
    for x in rows('codec_benchmarks'):
        counts[x['epoch']]+=1
        if x['field']=='stress':
            name='/'.join(x[k] for k in ('epoch','predictor','codec','level'))
            cost[name].append(x)
    res['rows']=counts
    res['stress_codec']={k:{field:stats([float(x[field]) for x in v]) for field in ('encode_s','decode_s','cpu_s','packed','example_header')} for k,v in cost.items()}
    res['min_payload']={p:min((v['packed']['mean'],k) for k,v in res['stress_codec'].items() if k.startswith('test/'+p+'/')) for p in ('direct','previous','nominal','Morton_direct','Morton_previous_face')}
    (W/'summary.json').write_text(json.dumps(res,indent=2))
if __name__=='__main__':run()
