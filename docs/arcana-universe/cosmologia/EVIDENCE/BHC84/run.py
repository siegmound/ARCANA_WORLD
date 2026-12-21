from diag import *
import subprocess,sys,tempfile,csv,concurrent.futures as cf
root=Path.cwd()
jobs=[(n,c,4,1) for c in (8,6,0,4,10) for n in (128,256)]+[(384,8,6,1),(512,8,6,1),(384,6,4,1),(384,10,4,1),(256,8,3,2),(384,4,3,1),(320,8,6,1)]
def run(job):
 n,c,num,fine=job
 name=f'n{n}_c{c}_f{fine}'
 with tempfile.TemporaryDirectory() as temp:
  os.chdir(temp);h=make(n,c)
  steps=int(np.ceil(.1/(.21*h)))*fine
  process=subprocess.run([str(root/'adm'),str(n),str(h),str(steps),str(num)])
  size=8*n*(n//2)*16
  count=Path('states.bin').stat().st_size//size
  lines=[];radii=np.arange(12,136,1)/100
  with open(root/(name+'.csv'),'w') as stream:
   w=csv.writer(stream);w.writerow('t r outMax inMax bothMax outMin'.split())
   for j in range(count+1):
    v=np.fromfile('input.bin' if not j else 'states.bin',count=size//8,offset=max(0,j-1)*size).reshape(n//2,n,16)
    p=parts(v);s=surfaces(p,radii);wrap=surfaces(p,radii[::3],True)
    diag=diagnostic(p)
    w.writerows([[j/10,*line] for line in s])
    lines.append([n,c,fine,j/10,*diag,*s[s[:,3].argmin(),:4],*s[39,1:4],min(wrap[:,3]),min(s[:,4]),steps,process.returncode])
    if n in [256,384,512] and c==8 and fine==1:
     if j in [1,2,3,4,5]: np.save(root/(name+f'_full{j}.npy'),v[:int(1.7/h)])
     np.savez_compressed(root/(name+f'_t{j}.npz'),state=v[:int(1.6/h):3,::3].astype('f4'),h=h,step=3)
    del v,p
  os.chdir(root)
 return lines
if __name__=='__main__':
 subprocess.run(['g++','-std=c++17','-O3','-march=native','adm.cpp','-o','adm'],check=True)
 with cf.ProcessPoolExecutor(3) as pool,open('results.csv','w') as stream:
  w=csv.writer(stream);w.writerow('N c fine t ham mom WeylAbs Kabs RicAbs RicSqAbs Cnear Knear Rnear length detMin maxH minQ radius outMax inMax bothMax fixedOut fixedIn fixedBoth wrapBest minOut steps exit'.split())
  for lines in pool.map(run,jobs):w.writerows(lines);stream.flush();print(lines[-1][:6],flush=True)
 Path('adm').unlink()
