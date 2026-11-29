"""Classify prior table failures without repeating their EOS evaluations."""
from base import *
a=parent('P1R2_COMPLETE'); manifest=json.loads((a/'MANIFEST.json').read_text())['files']
def load(name):
    assert sha(a/name)==manifest[name]
    return json.loads((a/name).read_text())
old=load('TABLE_QUALIFICATION.json')
fails=[]
for row in old['tables']:
    if row['status']=='FINITE_TABLE_PASS':continue
    kind='native_root_bracket_or_domain' if row.get('error') else 'interpolation_holdout'
    metrics=[{'nodes':x['nodes'],'error':x['max_error'],'root':x['max_inverse_residual']} for x in row['attempts']]
    fails.append(dict(version=row['version'],endmember=row['endmember'],T=row['T_K'],
                      failure=kind,error=row.get('error'),metrics=metrics))
assert len(fails)==12
eq=load('EQUILIBRIUM_RESULT.json')
report('A_R2_failure_audit.json',dict(tables=fails,old_equilibria=[
    {k:v for k,v in row.items() if k in ('version','P_Pa','T_K','status','error','stationarity_over_RT','minimum_tangent_over_RT','balance_relative','multistart_G_relative')}
    for row in eq['states']]))
