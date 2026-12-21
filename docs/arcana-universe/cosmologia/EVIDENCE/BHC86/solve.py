from initial import *
import subprocess,tempfile,sys
base=Path.cwd()
def grid(n,e):
 h=period/n;m=2*np.pi/period
 def coord(t):return t-e*np.sin(m*t)/m
 s=(np.arange(n//2)[:,None]+.5)*h;z=np.arange(n)[None,:]*h
 return h,coord(s),coord(z),1-e*np.cos(m*s),1-e*np.cos(m*z)
def initial(n,e,c):
 h,r,u,j,b=grid(n,e)
 H,S,x,y,p,gr,gu=data(r,u,c)
 v=np.zeros((n//2,n,22));v[:,:,0]=-1;v[:,:,3]=v[:,:,5]=H*H;v[:,:,6]=(H*S/r)**2;v[:,:,7]=x;v[:,:,8]=y;v[:,:,20]=p
 v[:,:,12]=-2*gr-2*(q/np.tanh(q*r)-1/r)+2*((r/S)**2-1)/r
 v[:,:,13]=-2*gu
 return v
def run(n,e,c,count=24,fine=1):
 h=period/n;steps=int(np.ceil(.05/(.22*h*(1-e))))*fine
 name=f'g{n}_{e:g}_{c:g}_{fine}'
 with tempfile.TemporaryDirectory() as temp:
  os.chdir(temp);initial(n,e,c).tofile('input.bin')
  p=subprocess.run([str(base/'gh'),str(n),str(h),str(steps),str(count),str(e)])
  size=8*n*(n//2)*22
  num=Path('states.bin').stat().st_size//size
  print(name,p.returncode,num,flush=True)
  v=np.memmap('states.bin',dtype=float,mode='r',shape=(num,n//2,n,22))
  m=np.count_nonzero(grid(n,e)[1]<1.4)+6
  for i in range(num):np.save(base/f'{name}_{i+1:02}.npy',v[i,:m])
  del v;os.chdir(base)
if __name__=='__main__':run(int(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]))
