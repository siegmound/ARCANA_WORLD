import pandas as pd,numpy as np
a=pd.read_csv('jacobi.csv');r=pd.read_csv('rays.csv')
a['res30']=a[['H','M','GH']].max(axis=1)
a['err']=abs(a.Kdirect/a.K-1)
def take(df,n=320,e=0,f=.6):return df[(df.N==n)&(df.ext==e)&(df.eps==f)].reset_index(drop=True)
if __name__=='__main__':
 b=take(a)
 print(b.iloc[18:][['t','tau','K','Kdirect','lapse','res10','res30','volume3','theta3','theta4']].round(6).to_string(index=False))
 for key,d in a.groupby(['N','eps','ext']):
  print(tuple(map(float,key)),[round(d[d[v]<cut].t.max(),3) for cut in (.001,.01) for v in ('res30','res10')],d[d.t<=1.2].err.max())
 print(take(r).iloc[:6,:9].round(8))
 for j in ('tc','lc','slope'):
  print(j,[(take(r,n,e)[j]-take(r,m,f)[j]).abs().max() for n,e,m,f in [(256,0,320,0),(192,0,192,1),(192,0,192,2)]])
 print(b[b.t<=1.20001][['isotropy','ricErr','err']].max())
