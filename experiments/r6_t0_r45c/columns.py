"""Stratified full-column pilot. Matched quadrature, component, face and temporal predictors."""
from migrate import *
from codec import encode,decode,xor
from bench import csvout,planes,entropy
from pack import split,merge

def main():
    send=csvout('column_coupon')
    a=Pack(W/'msrs_v2')
    for i in SELECT:
        row=R['checkpoints'][i];nominal={}
        for mode in MODES:
            anchor=a.domain_query(R['history_id'],R['branch_id'],mode,'geodynamics','SOURCE_global',0,row['clock_s'])
            f=a.manifest(anchor['manifest'])['stress']
            if f['dtype']!='<f16':continue
            for k in (0,len(f['chunks'])//2,len(f['chunks'])-2):
                block=f['chunks'][k]
                raw=a.read_block(block['sha256'])
                x=np.frombuffer(raw,'u1').reshape(-1,64,3,16)
                if mode=='nominal':nominal[k]=x
                prior=np.zeros_like(x);prior[:,1:]=x[:,:-1]
                face=np.zeros_like(x);face[1:]=x[:-1]
                predictors={'direct':None,'depth':prior,'face':face}
                if mode!='nominal':predictors['nominal']=nominal[k]
                for kind,ref in predictors.items():
                    y=x if ref is None else x^ref
                    hist=entropy(planes(y.reshape(-1,16)))
                    for algo in ['shuffle','split','bitshuffle']:
                        t=time.monotonic()
                        if algo=='split':
                            parts=split(y.tobytes());n=sum(map(len,parts))
                        else:
                            blob=encode(y.tobytes(),16,algo,3);n=len(blob)
                        mid=time.monotonic()
                        z=merge(parts,len(raw)) if algo=='split' else decode(blob,len(raw),16,algo)
                        back=np.frombuffer(z,'u1').reshape(x.shape)
                        if kind in ('depth','face'):back=np.bitwise_xor.accumulate(back,axis=int(kind=='depth'))
                        elif kind=='nominal':back=back^ref
                        assert back.tobytes()==raw
                        send(dict(index=i,mode=mode,block=k,method=kind,codec=algo,bytes=n,raw=len(raw),
                                  numeric_only=len(parts[0]) if algo=='split' else None,pad_bits=sum(hist[10:]),
                                  value_bits=sum(hist[:10]),encode_s=mid-t,decode_s=time.monotonic()-mid))
        print(i,flush=True)
    send.file.close();a.close()
if __name__=='__main__':main()
