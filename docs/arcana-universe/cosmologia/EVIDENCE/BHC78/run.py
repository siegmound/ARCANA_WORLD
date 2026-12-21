from pathlib import Path
import subprocess,os,zipfile,hashlib,concurrent.futures as cf
os.chdir(Path(__file__).resolve().parent)
def adapt(file):
 s=Path('../BHC77/'+file+'.cpp').read_text()
 def patch(a,b):
  nonlocal s
  assert s.count(a)==1
  s=s.replace(a,b)
 patch('double pot(', 'double gam;\ndouble pot(')
 patch('2+z*(z-2.5)','(1+gam)+z*(gam*z-2*gam-.5)')
 patch('4-10*X+6*X*X','2*(1+gam)-(8*gam+2)*X+6*gam*X*X')
 patch('||err>.03','||err>.03||((err>=.01||nr>=.01)&&t>=next-1e-10)')
 patch('int k=atoi','gam=stod(getenv("GAM")); int k=atoi')
 patch('bool inside=true','double native=0;bool live=true;bool inside=true')
 patch('if(abs(x)<sqrt(2./3)||kin>.05||rz<=0)inside=false;', 'if(abs(x)<sqrt((gam+1)/(3*gam))||kin>.05||rz<=0)live=false;if(live)native=r;if(!live||abs(x)<sqrt(2./3))inside=false;')
 patch('wallAtRef','native,wallAtRef')
 patch('<<wall<<','<<native<<","<<wall<<')
 Path(file+'.cpp').write_text(s)
 subprocess.run(['g++','-std=c++17','-O3',file+'.cpp','-o',file],check=True)
cases={'wide':['pulse',.3,.75,0,0],'b50':['pulse',.5,.75,0,0],'seed':['seed',1,.8,0,0],'flow':['flow',1,.8,0,.95]}
def go(task):
 name,k,g=task
 args=['./cone' if name=='flow' else './dn',k,k,*cases[name],f'{name}_{g}_{k}.csv']
 if name=='flow':args.append(1.30)
 r=subprocess.run(list(map(str,args)),env=dict(os.environ,GAM=str(g)))
 if r.returncode not in (0,3):r.check_returncode()
 return [name,k,g,r.returncode]
for f in ['dn','cone']:adapt(f)
with cf.ThreadPoolExecutor(5) as pool:rows=list(pool.map(go,[(n,k,g) for k in (160,320,640) for n in cases if k!=640 or n in ('wide','flow') for g in (.625,.75,1,1.5,2,4,8)]))
for f in ['dn','cone']:Path(f).unlink()
import csv
with open("exit.csv","w") as f:csv.writer(f).writerows([["case","resolution","gamma","status"]]+rows)
