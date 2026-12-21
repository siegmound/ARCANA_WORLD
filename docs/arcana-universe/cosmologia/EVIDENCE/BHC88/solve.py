from initial import *
import subprocess,tempfile,sys
base=Path.cwd()
def grid(n,e,extra=0):
 h=period/n;m=2*np.pi/period
 def coord(t):return t-e*np.sin(m*t)/m
 s=(np.arange(n//2+extra)[:,None]+.5)*h;z=np.arange(n)[None,:]*h
 return h,coord(s),coord(z),1-e*np.cos(m*s),1-e*np.cos(m*z)
def initial(n,e,c,extra=0):
 h,r,u,j,b=grid(n,e,extra)
 H,S,x,y,p,gr,gu=data(r,u,c)
 v=np.zeros((n//2+extra,n,22));v[:,:,0]=-1;v[:,:,3]=v[:,:,5]=H*H;v[:,:,6]=(H*S/r)**2;v[:,:,7]=x;v[:,:,8]=y;v[:,:,20]=p
 v[:,:,12]=-2*gr-2*(q/np.tanh(q*r)-1/r)+2*((r/S)**2-1)/r
 v[:,:,13]=-2*gu
 return v
