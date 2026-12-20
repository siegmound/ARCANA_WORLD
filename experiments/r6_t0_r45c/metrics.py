"""Lossless and numerical tier cost, verification performance and consumption."""
from analyze import *
def main():
    rec=[json.loads(line) for line in (W/'migration.jsonl').read_text().splitlines()]
    controls=json.loads((W/'standalone.json').read_bytes())
    value=list(rows('value_tier'))
    assert len(value)==1008
    strat=defaultdict(list)
    for r in rows('column_coupon'):
        strat[r['method']+'_'+r['codec']].append(int(r['bytes'])/int(r['raw']))
    assert len(strat['direct_split'])==63
    costs=[x for r in rec for x in r['rows']]
    full=json.loads((W/'numerical.json').read_bytes())
    data={'sum_control':sum(r['control'] for r in controls),'standalone_sum':sum(r['packed'] for r in controls),
          'shared':sum(r['shared_saved'] for r in controls),'pack':rec[-1]['allocated'],
          'raw_last_two_incremental':rec[-1]['allocated']-rec[-3]['allocated'],
          'numeric_last_two':full['allocated'],'stratified':{k:stats(v) for k,v in strat.items()},
          'fp80_stress':{k:sum(int(r[k]) for r in value) for k in ('raw','values','padding')},
          'encode_s':stats([r['encode_s'] for r in costs]),'restore_s':stats([r['restore_s'] for r in costs]),
          'selective_s':{k:stats([r['selective_s'][k] for r in costs]) for k in costs[0]['selective_s']}}
    resources=[json.loads(s) for s in (W/'resources.jsonl').read_text().splitlines()]
    data['sampled_max']={k:max(r[k] for r in resources) for k in ('pss','rss','r45')}
    (W/'metrics.json').write_text(json.dumps(data,indent=2))
if __name__=='__main__':main()
