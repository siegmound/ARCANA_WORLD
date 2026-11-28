"""Scientific admission and lineage checks for the three independent G47 lanes."""
import copy,sys
from pathlib import Path
import pytest
P=Path(__file__).parents[1]/'experiments/r6_thermo_provider_pilot_v1'
sys.path[:0]=[str(P),str(P/'g47_geometry_g15r_t0_v1')]
import arcana_g47_program as program
import g15r_adapter as adapter
import t0_packs

@pytest.fixture
def seed(tmp_path,monkeypatch):
 (tmp_path/'controlled.bcs').write_bytes(b'preserved bounded regional boundary fixture\n')
 monkeypatch.setattr(adapter.c10,'OUT',tmp_path)
 return {'seed_elapsed_years':0,'seed_kind':'UNEVOLVED_GEOMETRY_THERMAL_CORRECTED_MECHANICS','metric':'FB2_slopey_divided_by_sinA','predictor_in_accepted_ledger':False,'mask_sha256':program.sha(adapter.c10.OUT/'controlled.bcs'),'complete_fields':adapter.CON['checkpoint_fields'],'clock_years':0,'expected_clock_years':0}

def test_initial_seed_and_existing_proposal_have_distinct_authorities(seed):
 assert adapter.source_and_seed_gate(seed)
 assert program.read(P/'g46_constrained_gauge_v1/g15_corrected_executable_contract.json')['execution_authorized'] is False
 assert adapter.CON['new_authorization']['regional_trajectory_after_T0_and_negative_gate'] is True

@pytest.mark.parametrize('changes,reason',[
 ({'seed_elapsed_years':112},'CONTAMINATED'),
 ({'metric':'legacy'},'WRONG_FB2'),
 ({'predictor_in_accepted_ledger':True},'DOUBLE_COUNT'),
 ({'mask_sha256':'missing'},'MASK_DROPPED'),
 ({'complete_fields':[]},'FIELDS_MISSING'),
 ({'clock_years':1},'CLOCK_MISMATCH')])
def test_seed_corruptions_rejected(seed,changes,reason):
 seed.update(changes)
 with pytest.raises(RuntimeError,match=reason):adapter.source_and_seed_gate(seed)

def test_matrix_and_field_parity_cannot_be_approved_by_stale_pass_flag():
 x={'screen_pass':True,'assembly':[{'A':0.,'b':0.}],'fields':{'u':0.}}
 assert adapter.enforce_parity(x)
 for bad in [{'screen_pass':True,'assembly':[{'A':1e-6,'b':0.}],'fields':{'u':0.}}, {'screen_pass':True,'assembly':[{'A':0.,'b':0.}],'fields':{'u':1e-6}}]:
  with pytest.raises(RuntimeError,match='MISMATCH'):adapter.enforce_parity(bad)

def transfer():
 x={k:'bound' for k in program.read(P/'g47_geometry_g15r_t0_v1/interface_transfer_schema_proposal.json')['required_fields']}
 x.update(source_engine='SHELLS',receiver_engine='ASPECT',partition='interface_exchange',canonical_authorized=False,work_W=0.,energy_J=0.,mass_kg=0.)
 return x

def test_transfer_structural_positive():assert t0_packs.validate_transfer(transfer())

@pytest.mark.parametrize('changes,reason',[({'canonical_authorized':True},'CANONICAL'),({'receiver_engine':'SHELLS'},'DOUBLE_COUNT'),({'parent_hash':None},'UNBOUND'),({'partition':'unknown'},'UNKNOWN')])
def test_transfer_rejects_unbound_or_double_counted_authority(changes,reason):
 x=transfer();x.update(changes)
 with pytest.raises(RuntimeError,match=reason):t0_packs.validate_transfer(x)

def test_history_refinement_requires_parent_and_uncertainty():
 assert t0_packs.validate_history_query({'view_kind':'derived_refinement','parent_checkpoint_sha256':'p','lineage':['p'],'convergence_uncertainty':'bounded'})
 with pytest.raises(RuntimeError,match='WITHOUT_PARENT'):t0_packs.validate_history_query({'view_kind':'derived_refinement'})
 assert t0_packs.validate_history_query({'view_kind':'missing_resolution','fabricated_high_resolution':False})
 with pytest.raises(RuntimeError,match='INVENTED'):t0_packs.validate_history_query({'view_kind':'missing_resolution','fabricated_high_resolution':True})

def test_ten_decisions_remain_unassigned():
 rows=program.read(P/'g46_constrained_gauge_v1/mantle_T0_decision_matrix.json')['rows']
 assert len(rows)==10 and all(r['author_choice'] is None and r['assigned_value'] is None for r in rows)
 assert program.SCOPE['WORLD_HISTORY_advance_years']==0


def test_small_velocity_difference_is_relative_not_unit_floor():
 import numpy as np
 reference=np.array([1e-12,2e-12])
 assert adapter.g30.rel(reference*1.01,reference)>1e-3
 assert adapter.g30.rel(reference,reference)==0.


def checkpoint_fixture(folder,velocity=1e-12,residual=1.):
 import numpy as np
 folder.mkdir()
 program.write(folder/'MANIFEST.json',{'elapsed_years':1.})
 program.write(folder/'geometry.json',adapter.g4.seal({'radius_m':1.,'canonical_unit_xyz':[[1.,0.,0.]]}))
 np.savez(folder/'thermal.npz',energy=np.array([100.]))
 np.savez(folder/'mechanical.npz',velocity=np.array([velocity]),free_residual=np.array([residual]),A_pre=np.array([1000.]),A_post=np.array([1000.]),b_pre=np.array([100.]),b_post=np.array([100.]))
 return folder


def test_independent_provider_residual_noise_is_not_physical_field(tmp_path):
 import g15r_trajectory as controller
 left=checkpoint_fixture(tmp_path/'left');right=checkpoint_fixture(tmp_path/'right',residual=1.1)
 r=controller.compare_checkpoints(left,right,1e-10)
 assert r['screen_pass'] and r['all_numeric_diagnostics_relative']['mechanical.npz:free_residual']>.01
 assert not controller.compare_checkpoints(left,right,1e-12,scope='same_provider_restart')['screen_pass']


def test_checkpoint_comparison_rejects_small_velocity_relative_error(tmp_path):
 import g15r_trajectory as controller
 left=checkpoint_fixture(tmp_path/'left');right=checkpoint_fixture(tmp_path/'right',velocity=1.01e-12)
 assert not controller.compare_checkpoints(left,right,1e-10)['screen_pass']
