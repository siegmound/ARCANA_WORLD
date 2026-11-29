from common import *
bounded()
import csv,numpy as np,time,shutil
from history_store import Store,digest,StoreError,derived_linear
root=ROOTS['C'];out=root/'benchmark01';out.mkdir(exist_ok=False);parent=EV/'R6_G15R_CORRECTED_REGIONAL_20261128_NEW01';checkpoint=parent/'REGIONAL_RESTART_NEW03_band/checkpoint_endpoint';inventory=json.loads((parent/'MANIFEST.json').read_text())['files'];files=sorted(checkpoint.iterdir());assert len(files)==15
source=OLD/'annotated_profiles01/MgSi.csv';files.append(source);assert sum(f.stat().st_size for f in files)<=268435456
for p in files:
 if p.parent==checkpoint:assert sha(p)==inventory[str(p.relative_to(parent))]
 else:assert sha(p)==json.loads((OLD/'MANIFEST.json').read_text())['files'][str(p.relative_to(OLD))]
cm=json.loads((checkpoint/'MANIFEST.json').read_text());assert all(sha(checkpoint/n)==h for n,h in cm['files'].items());parent_resolved=cm['lineage']['parent'] in set(inventory.values());assert parent_resolved
records=[];arrays=[]
meta={'semantics':'stored_exact','epoch_domain':'regional_experimental_elapsed_years','epoch':cm['elapsed_years'],'region':'source_G15_checkpoint_parent_mesh_mapping','source_geometry_sha256':sha(checkpoint/'geometry.json'),'WORLD_HISTORY_epoch':None,'anchor_refs':CON['C']['anchors_ka'],'anchor_assignment':None,'uncertainty':None,'mask':{'inherited_source':'opaque checkpoint metadata preserved; missing uncertainty not zero'},'lineage':{'parent':cm['lineage']['parent'],'parent_in_G15_manifest':parent_resolved}}
for p in files:
 m=dict(meta,source_sha256=sha(p),source_path=str(p))
 if p==source:m.update(epoch_domain='static_candidate_no_world_epoch',epoch=None,region='radial_profile_diagnostic',lineage={'parent':sha(OLD/'MANIFEST.json')},mask={'source_csv_validity_json_preserved':True,'full_T0_admitted':False})
 records.append((p.name,p.read_bytes(),m))
 if p.suffix=='.npz':
  with np.load(p,allow_pickle=False) as data:
   for key in data.files:
    a=np.array(data[key],copy=True,order='C');assert not a.dtype.hasobject;arrays.append((p.name+'/'+key,a,m))
rows=list(csv.DictReader(source.open()))
for key in ['r_m','rho','P_Pa','g_m_s2','m_kg','h_J_kg']:
 a=np.array([float(r[key]) for r in rows],dtype='<f8');arrays.append(('radial/'+key,a,records[-1][2]))
assert sum(a.nbytes for _,a,_ in arrays)<=268435456
write(root/'SOURCE_SELECTION.json',{'files':[{'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in files],'checkpoint_elapsed_years':cm['elapsed_years'],'checkpoint_lineage':cm['lineage'],'parent_in_outer_G15_manifest':parent_resolved,'old_evidence_modified':False,'array_count':len(arrays),'array_bytes':sum(a.nbytes for _,a,_ in arrays),'world_epoch':None,'native_ASPECT_checkpoint_present':False})
budget=Budget('C',{'layouts':6,'queries':192});summary=[];rng=np.random.default_rng(73273)
for size in CON['C']['layouts']['chunk_bytes']:
 for codec in CON['C']['layouts']['compression']:
  budget.reserve('layouts',detail={'chunk':size,'codec':codec});folder=out/(codec+'_'+str(size));store=Store(folder,size,codec,True);t=time.perf_counter();entries={}
  for name,b,m in records:store.put('opaque/'+name,b,'opaque',m);entries[name]='opaque/'+name
  for name,a,m in arrays:store.put('array/'+name,a.tobytes(),'array',dict(m,dtype=a.dtype.str,shape=list(a.shape)))
  ingestion=time.perf_counter()-t;store.commit_checkpoint('G15_checkpoint',cm,entries,sha(checkpoint/'MANIFEST.json'));stats=store.stats();assert stats['total_store_bytes']<=4294967296
  t=time.perf_counter();store.recover_checkpoint('G15_checkpoint',out/('recovered_'+codec+'_'+str(size)));recovery=time.perf_counter()-t
  for name,b,m in records:assert store.get('opaque/'+name)[0]==b
  times=[];readbytes=[]
  for q in range(32):
   budget.reserve('queries');name,a,m=arrays[q%len(arrays)];flat=a.reshape(-1);start=int(rng.integers(0,max(1,len(flat))));stop=min(len(flat),start+max(1,min(257,len(flat))));t=time.perf_counter();got=store.slice('array/'+name,start,stop,epoch_domain=m['epoch_domain'],epoch=m['epoch'],region=m['region']);times.append(time.perf_counter()-t);assert got['data'].tobytes()==flat[start:stop].tobytes();readbytes.append(got['bytes_decompressed'])
  row={'chunk_bytes':size,'codec':codec,'ingestion_s':ingestion,'recovery_s':recovery,'warm_query_median_s':float(np.median(times)),'warm_query_p95_s':float(np.percentile(times,95)),'queries':32,'mean_decompressed_bytes':float(np.mean(readbytes)),'opaque_files_byte_exact':True,'arrays_dtype_shape_payload_exact':True,'checkpoint_metadata_preserved':True,'OS_pagecache':'uncontrolled; these are warm process queries','stats':stats};summary.append(row);write(folder/'MEASUREMENTS.json',row);store.db.close();print(row,flush=True)
write(root/'BENCHMARK_RESULT.json',{'layouts':summary,'scope':'experimental archive; not productionHistoryStore or nativeengine restart','source_files':len(files),'WORLD_HISTORY_advance':0})
