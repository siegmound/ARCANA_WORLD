from core import *
# One global adaptive regrid triggered by central curvature
def regrid(v,n,e,N,E):
 h,r,u,*_=grid(n,e);H,R,U,*_=grid(N,E)
 data=np.concatenate((v,v[:,:1]),axis=1)
 tmp=CubicSpline(np.r_[u[0],period],data,axis=1,bc_type='periodic')(U[0])
 sign=np.ones(22);sign[[1,4,12,15]]=-1
 tmp=np.concatenate([tmp[4::-1]*sign,tmp],axis=0)
 return CubicSpline(np.r_[-r[4::-1,0],r[:,0]],tmp,axis=0)(R[:,0])
def adapt():
 n,e,N,E=192,.35,256,.55
 exe=base/'gh'
 with tempfile.TemporaryDirectory() as temp:
  os.chdir(temp);s=initial(n,e,8);rows=[];tag='adaptive'
  for i in range(21):
   row=measure(s,n,e);rows.append(row)
   print(i,n,row[4],max(row[1:4]),flush=True)
   if max(row[1:4])>=.01 or i==20:break
   if n==192 and row[4]>100:
    s=regrid(s,n,e,N,E);n,e=N,E
    check=measure(s,n,e);print('after',check[:5],flush=True)
    np.savetxt(base/'restart.csv',[row,check],delimiter=',')
    assert max(check[1:4])<.01
   h=period/n;steps=int(np.ceil(.05/(.22*h*(1-e))))
   s.tofile('input.bin')
   subprocess.run([str(exe),str(n),str(h),str(steps),'1',str(e)],check=True)
   s=np.fromfile('states.bin').reshape(n//2,n,22)
  np.savetxt(base/'adaptive.csv',np.c_[np.arange(len(rows))*.05,rows],delimiter=',',comments='',header='t,lapse,H,M,GH,Kaxis,Er,Eu,Rnn,energy,Fu,shiftU,Fr,work,almin,x')
  os.chdir(base)
if __name__=='__main__':adapt()
