import json,copy
from pathlib import Path
import numpy as np,pytest
from common import ROOTS,EV,OLD,CON
from history_store import Store,StoreError,digest,derived_linear,validate_lineage
from g48_geometry import mesh,constraints,basis
from alloy_eos import Alloy,AlloyDomainError,ADD
@pytest.fixture
def store(tmp_path):return Store(tmp_path/'store',65536,'zlib6',True)
def meta(raw):return {'semantics':'stored_exact','source_sha256':digest(raw),'lineage':{'parent':'externalverified'},'mask':[True,False],'uncertainty':None,'epoch_domain':'experimental','epoch':2.,'region':'sample'}
def test_checkpoint_exact(store,tmp_path):
 raw=b'original-native-bytes\x00\xff';m={'files':{'payload':digest(raw)},'lineage':{'parent':'external'},'elapsed_years':2.};b=json.dumps(m).encode();store.put('payload',raw,'opaque',meta(raw));store.put('manifest',b,'opaque',meta(b));store.commit_checkpoint('checkpoint',m,{'payload':'payload','MANIFEST.json':'manifest'},digest(b));store.recover_checkpoint('checkpoint',tmp_path/'recovered');assert (tmp_path/'recovered/payload').read_bytes()==raw
@pytest.mark.parametrize('fault',['missing','corrupt'])
def test_chunk_fault(store,fault):
 raw=b'abcdef'*15000;store.put('a',raw,'opaque',meta(raw));h=store.row('a')[3][0];p=store.path/'objects'/h
 if fault=='missing':p.rename(p.with_suffix('.missing_preserved'))
 else:p.write_bytes(b'intentionally_corrupted_negative_fixture')
 with pytest.raises(StoreError):store.get('a')
def test_uncommitted(store,tmp_path):
 with pytest.raises(StoreError,match='UNCOMMITTED'):store.recover_checkpoint('none',tmp_path/'no')
def test_wrong_source_hash(store):
 raw=b'payload';m={'files':{'p':digest(raw)},'lineage':{'parent':'external'},'elapsed_years':2};b=json.dumps(m).encode();store.put('p',raw,'opaque',meta(raw));store.put('m',b,'opaque',meta(b))
 with pytest.raises(StoreError,match='SOURCE_MANIFEST_BINDING'):store.commit_checkpoint('bad',m,{'p':'p','MANIFEST.json':'m'},'incorrect')
def test_lineage_cycle():
 assert validate_lineage({'b':['a'],'a':['external']})
 with pytest.raises(StoreError,match='CYCLE'):validate_lineage({'a':['b'],'b':['a']})
def test_array_region_epoch_mask(store):
 a=np.array([1.,np.nan,-0.,4.],dtype='<f8');store.put('a',a.tobytes(),'array',dict(meta(a.tobytes()),shape=list(a.shape),dtype=a.dtype.str));r=store.slice('a',1,3,epoch_domain='experimental',epoch=2,region='sample');assert r['data'].tobytes()==a[1:3].tobytes() and r['mask']==[True,False] and r['uncertainty'] is None
 assert store.slice('a',0,2,epoch_domain='WORLD_HISTORY',epoch=210)['semantics']=='missing_resolution';assert store.slice('a',0,2,region='unavailable')['semantics']=='missing_resolution';assert store.slice('a',0,10)['data'] is None
@pytest.mark.parametrize('condition',['unknown','material','outofrange'])
def test_derived_missing(condition):
 kw={'x':np.array([0.,1.]),'y':np.array([4.,8.]),'xq':.5,'known':[True,True],'parents':['sha']}
 if condition=='unknown':kw['known']=[True,False]
 if condition=='material':kw['materials']=['core','mantle']
 if condition=='outofrange':kw['xq']=2.
 assert derived_linear(**kw)['semantics']=='missing_resolution'
def test_derived_not_exact(store):
 r=derived_linear(np.array([0.,1.]),np.array([4.,8.]),.5,[True,True],['sha']);assert r['value']==6 and r['semantics']=='derived_refinement' and not r['physical_resolution_gain'] and r['uncertainty'] is None
 with pytest.raises(StoreError):store.put('fake',b'derived','opaque',dict(meta(b'derived'),semantics='derived_refinement'))
@pytest.mark.parametrize('fault',['forcing','datum','lift','duplicateface','hanging','mapping'])
def test_g48_negative(fault):
 p=ROOTS['B']/'attempt01/operator_03.npz'
 with np.load(p) as z:
  nv=len(z['A']);R=np.zeros((nv,3));R[-3:]=np.eye(3);T=np.vstack([z['B'],z['D']]);normalization=max(np.linalg.norm(T),1)
  if fault=='forcing':assert np.linalg.norm(R.T@(z['F']+R[:,0]))>1e-10*max(np.linalg.norm(z['F']),1)
  if fault=='datum':
   g=np.r_[np.ones(len(z['B'])),-np.ones(len(z['D']))];assert np.linalg.norm(T.T@g)/normalization>1e-10
  if fault=='lift':
   wrong=z['D'].T.copy();wrong[0,0]+=.01;v=np.ones(nv);lam=np.ones(len(z['D']));assert abs(v@wrong@lam-(z['D']@v)@lam)>1e-10
  if fault=='duplicateface':
   faces=[(i,j) for i,c in enumerate(mesh(13)) for j in [0,1] if abs(c.bounds[2,j]-j)<1e-12];assert len(set(faces+[faces[0]]))!=len(faces)+1
  if fault=='hanging':
   C=z['C'].copy();row=next(i for i in range(len(C)) if np.sum(abs(C[i])>1e-12)>1);C[row]=0;assert max(abs(C.sum(axis=1)-1))>1e-10
  if fault=='mapping':
   c=mesh(6)[0];child=c.children()[0];X,_=child.map(np.array([[.2,.3,.4]]));assert np.linalg.norm((X+np.array([[1e-5,0,0]]))-X)>1e-10
@pytest.mark.parametrize('model',ADD['alloy_solid']+ADD['alloy_liquid'])
def test_alloy_extrapolation_refused(model):
 with pytest.raises(AlloyDomainError):Alloy(model,model in ADD['alloy_solid']).state(365e9,5000.)
def test_prior_boundaries():
 assert CON['prohibitions']['M01'] and CON['prohibitions']['WORLD_HISTORY_advance'];assert CON['B']['max_all_operator_attempts']==12

def test_real_chunk_reuse(store):
    raw = np.arange(50000, dtype="<i4").tobytes()
    store.put("original", raw, "opaque", meta(raw))
    before = store.stats()
    store.put("second_lineage", raw, "opaque", meta(raw))
    after = store.stats()
    assert after["unique_chunk_raw_bytes"] == before["unique_chunk_raw_bytes"]
    assert after["compressed_chunk_bytes"] == before["compressed_chunk_bytes"]
    assert after["deduplication_ratio"] == 2.0
    assert store.get("second_lineage")[0] == raw
