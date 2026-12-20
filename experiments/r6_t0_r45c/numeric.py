"""Experimental numerical-bit view. Never replace the original raw archive."""
from migrate import *
from msrs import numeric_bits
from pack import json_bytes
from causal_archive import durable_install

def main():
    fp80()
    dest=W/'numerical'
    dest.mkdir()
    src=Pack(W/'msrs_v2')
    dst=Pack(dest,False)
    columns=FiniteColumns(R40/'phase_reference')
    receipts=[]
    for i in (42,43):
        row=R['checkpoints'][i];cp=row['checkpoint']
        refs={};nominal={}
        with dst.db:
            dst.db.execute('begin immediate')
            for mode in MODES:
                k=src.domain_query(R['history_id'],R['branch_id'],mode,'geodynamics','SOURCE_global',0,row['clock_s'])['manifest']
                fields=src.manifest(k)
                raw_keys=[b['sha256'] for b in fields['stress']['chunks']]
                for name,meta in fields.items():
                    if name=='stress':
                        assert meta['dtype']=='<f16'
                        pk=meta['layout']['permutation_sha256']
                        assert dst.store(src.read_block(pk),8)[0]==pk
                        meta['fidelity']='numeric_x87_zero_pad'
                        meta['original_manifest']=k
                    for j,ref in enumerate(meta['chunks']):
                        raw=src.read_block(ref['sha256'])
                        if name=='stress':
                            slots=np.frombuffer(raw,'u1').reshape(-1,16).copy()
                            slots[:,10:]=0
                            raw=slots.tobytes()
                        base=nominal[name]['chunks'][j]['sha256'] if name in nominal and name!='restart_envelope' else None
                        ref['sha256']=dst.store(raw,np.dtype(meta['dtype']).itemsize,base)[0]
                if mode=='nominal':nominal=fields
                key=dst.publish((R['history_id'],R['branch_id'],mode,str(row['clock_s']),row['clock_s']),
                                fields,cp,row['parent'],'EXACT_RECONSTRUCTED_STATE')
                refs[mode]=key
                x=load(src,k,columns);y=load(dst,key,columns)
                assert bits_state(x)==bits_state(y)
                assert dst.read_field(key,'restart_envelope').tobytes()==src.read_field(k,'restart_envelope').tobytes()
                assert x['stress'].tobytes()!=y['stress'].tobytes()
                receipts.append(dict(index=i,mode=mode,original=k,numerical=key,checkpoint=cp,
                                     numeric_bits_exact=True,raw_stress_equal=False,original_stress_chunks=raw_keys))
            dst.mark(cp,refs)
        print(i,flush=True)
    dst.close()
    provider=Provider(dest,columns)
    for r in receipts:
        ids=(0,35,52122,24744959)
        got=provider.query(HistoricalRequest(R['history_id'],R['branch_id'],r['mode'],R['checkpoints'][r['index']]['clock_s'],'stress',ids))
        assert numeric_bits(got['values'])==numeric_bits(src.read_field(r['original'],'stress',ids))
    src.close();provider.archive.close()
    durable_install(dest/'FIDELITY.json',json_bytes(dict(schema='R45C_X87_NUMERICAL_ONLY',not_raw=True,branches=receipts)))
    (W/'numerical.json').write_text(json.dumps(dict(receipts=receipts,allocated=sum(p.stat().st_blocks*512 for p in (dest,*dest.rglob('*')))),indent=2))
if __name__=='__main__':main()
