"""Replay ONLY already admitted successors using R44's own transition implementation."""
from migrate import *
import run_r44 as native
from zero_increment_endpoint import ZeroIncrementProjectedCentennial
from arcana_g47_archive import sha
from codec import digest

def replay(dest, i, out):
    if i not in (0,3,24,42):raise ValueError('not a frozen replay pair')
    t=time.monotonic()
    p,q=R['checkpoints'][i:i+2]
    rep=R['accepted'][i+1]
    contract=json.loads((F/'launch_contract_v7.json').read_bytes())
    assert sha(F/'launch_contract_v7.json')=='29605203261f4a5e825e21f257ed0413e4e39ed7c91222a65bf7dab9d5fb0bde'
    assert sha(R42/'return_kernel.so')==contract['native_binary_sha256']
    assert p['checkpoint']==q['parent'] and q['checkpoint']==rep['checkpoint']
    half=rep['dt_s']/2
    assert p['clock_s']+half+half==q['clock_s']==rep['clock_s']<=R['clock_s']
    native.EXTENDED_LIBRARY=None
    if rep['operator_kind']=='STABLE_GPE_ZERO_INCREMENT_NATIVE_EXTENDED':
        native.EXTENDED_LIBRARY=F/'return_extended.so'
        assert sha(native.EXTENDED_LIBRARY)==rep['native_extended_binary_sha256']
    else:
        assert rep['operator_kind']=='STABLE_GPE_ZERO_INCREMENT_ENDPOINT'
    model=ZeroIncrementProjectedCentennial(R40/'phase_reference',R40/'prestress_volume16')
    a=Pack(dest);writer=CachedRestartWriter(ROOT/'archive')
    before={};want={}
    for mode in MODES:
        row=a.domain_query(R['history_id'],R['branch_id'],mode,'geodynamics','SOURCE_global',0,p['clock_s'])
        assert row['checkpoint']==p['checkpoint']
        before[mode]=load(a,row['manifest'],model.m.columns)
        assert a.read_field(row['manifest'],'restart_envelope').tobytes()==writer.query(p['checkpoint'],mode,'restart_envelope').tobytes()
        want[mode]=bits_state(unpack(writer,q['checkpoint'],mode))
    a.close();writer.close()
    start=time.monotonic()
    rows=native.execute_trials(model,before,R42/'return_kernel.so',rep['dt_s'],only_half=True)
    wall=time.monotonic()-start
    results={}
    for (mode,tag),state,report,error,elapsed in rows:
        assert error is None and bits_state(state)==want[mode],(mode,error)
        results[mode]=dict(numeric_bits_exact=True,wall_s=elapsed)
    assert set(results)==set(MODES)
    with out.open('x') as f:
        json.dump(dict(parent=p['checkpoint'],checkpoint=q['checkpoint'],operator=rep['operator_kind'],
                       dt_y=rep['dt_s']/31557600,setup_and_io_s=start-t,parallel_wall_s=wall,
                       branches=results,new_times=0),f,indent=2)

if __name__=='__main__':replay(Path(sys.argv[1]),int(sys.argv[2]),Path(sys.argv[3]))
