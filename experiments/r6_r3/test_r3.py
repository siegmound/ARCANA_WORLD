import json
import pytest
from base import ROOT
from core import mixing,equilibrium,inventory
from history_r2 import Archive

def test_core_domain_and_reference():
    assert mixing('liquid',323e9,6000,0)['Gmix_J_mol']==0.
    assert mixing('hcp',323e9,6000,.05)['G_absolute'] is None
    with pytest.raises(ValueError,match='SOURCE_DOMAIN'):mixing('hcp',322e9,6000,.05)
    with pytest.raises(ValueError,match='GIBBS_REFERENCE'):equilibrium()
    assert [x['nonnegative'] for x in inventory()]==[True,True,False]

def test_chemistry_reference_gates():
    for version,want in [('SLB_2011',[True,True]),('SLB_2024',[True,False])]:
        states=json.loads((ROOT/(version+'.json')).read_text())
        assert [x['pass_gate'] for x in states]==want

def test_natural_and_L2_gauge():
    states=json.loads((ROOT/'B_reused.json').read_text())+[json.loads((ROOT/'B_uniform48.json').read_text())]
    assert len(states)==7
    for row in states:
        for norm in ('L2','Hminus_8','Hminus_16'):
            assert row[norm]['nullity']==1
            assert row[norm]['beta']>1e-8

def test_checkpoint_results():
    native=json.loads((ROOT/'C_native.json').read_text())
    assert native['native_restart_pass'] and native['steps']==2 and native['time']==.002
    assert json.loads((ROOT/'C_G15.json').read_text())['status']=='PASS'
    assert json.loads((ROOT/'C_durability.json').read_text())['uncommitted_hidden']

@pytest.mark.parametrize('codec',['zlib6','lzma3'])
def test_files_and_codec(tmp_path,codec):
    store=Archive(tmp_path/'a')
    data=b'payload'*100
    ref=store.chunk(data,codec)
    assert store.read(ref)==data
    (store.path/'chunks'/f'{ref[0]}.{codec}').unlink()
    with pytest.raises(FileNotFoundError):store.read(ref)

@pytest.mark.parametrize('graph,reason',[({'a':['b']},'PARENT_MISSING'),({'a':['a']},'LINEAGE_CYCLE')])
def test_lineage_failures(graph,reason):
    with pytest.raises(ValueError,match=reason):Archive.validate_graph(graph)

def test_mortar_screen_preserves_both_residuals():
    mortar=json.loads((ROOT/'B_mortar20.json').read_text())
    assert mortar['pass_screen']
    assert mortar['original_reduced_residual_relative']<=1e-10
    assert mortar['old_DG_normal_residual_relative']>1e-10
