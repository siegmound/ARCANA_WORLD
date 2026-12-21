from horizon import *
def velocity(name):
 os.chdir(folder('88'));n=int(name[1:4]);data=states(name)[:29];h,r,u,*_=grid(n,.2);r=r[:data.shape[1],0];u=u[0]
 idx=(u<1.38)|(u>period-1.38);uu=(u[idx]+period/2)%period-period/2;ix=np.argsort(uu)
 a=pd.read_csv(project97/(name+'_mots.csv'));a=a[a.modes==12]
 t=a.t.to_numpy();cc=a[['c'+str(i) for i in range(12)]].values
 dc=CubicSpline(t,cc)(t,1)
 out=[];chi=(np.arange(400)+.5)*np.pi/400;w=2*np.arange(12);co=np.cos(chi[:,None]*w)
 for j in range(2,len(a)-2):
  s=data[j+4];R=co@cc[j];D=-np.sin(chi[:,None]*w)@(w*cc[j]);sn,cs=np.sin(chi),np.cos(chi)
  x=R*sn;y=R*cs;g=[]
  for l in range(6):
   f=s[:,idx,l][:,ix];f=np.vstack([(-1 if l in (1,4) else 1)*f[:6][::-1],f])
   g.append(RectBivariateSpline(np.r_[-r[:6][::-1],r],uu[ix],f,kx=5,ky=5).ev(x,y))
  T,b,c,G,k,L=g;det=G*L-k*k;br=(L*b-k*c)/det;bu=(G*c-k*b)/det
  alpha=np.sqrt(-T+b*br+c*bu)
  nr=sn-D*cs/R;nu=cs+D*sn/R
  norm=np.sqrt((L*nr*nr+G*nu*nu-2*k*nu*nr)/det)
  vs=[]
  for dd in [dc[j],(cc[j+1]-cc[j-1])/.1,(cc[j-2]-8*cc[j-1]+8*cc[j+1]-cc[j+2])/.6]:
   v=(co@dd+nr*br+nu*bu)/norm/alpha
   vs.extend([min(v),max(v)])
  out.append([t[j],*vs])
 pd.DataFrame(out,columns='t splineMin splineMax fd2Min fd2Max fd4Min fd4Max'.split()).to_csv(project97/(name+'_velocity.csv'),index=False)
if __name__=='__main__':
 for name in names:velocity(name)
