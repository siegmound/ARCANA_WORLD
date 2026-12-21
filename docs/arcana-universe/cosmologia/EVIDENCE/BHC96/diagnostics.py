from coupled import *
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize_scalar
from scipy.integrate import cumulative_trapezoid
def causal(name):
 data=np.load(root/name/'metric.npz');r=data['r'];u=data['u'];v=data['v']
 X,Y=np.broadcast_arrays(r[:,None],u[None,:]);rho=np.hypot(X,Y);nx=X/rho;ny=Y/rho
 lines=[]
 for i,s in enumerate(v):
  T,b,c,g,k,l,A=s.transpose(2,0,1);det=g*l-k*k
  br=(l*b-k*c)/det;bu=(g*c-k*b)/det
  a=np.sqrt(-T+b*br+c*bu)
  shift=nx*br+ny*bu
  wave=a*np.sqrt((l*nx*nx+g*ny*ny-2*k*nx*ny)/det)
  m=rho<.15
  speed=(shift+wave)[m].max()
  lines.append([name,.7+i*.05,speed,(wave-shift)[m].max(),a[m].min()])
 return lines
def series(name):
 n=name[1:4];d=pd.read_csv(folder('94')/'core.csv');a=d[(d.eps==.6)&(d.N==int(n))&(d.ext==0)&(d.t<.69999)]
 b=pd.read_csv(name+'.csv');i=np.flatnonzero(b.res10>.01)
 if len(i):b=b.iloc[:i[0]]
 cols=['t','lapse','K','res10','Hx','Hu']
 c=pd.concat([a[cols],b[cols]],ignore_index=True);c['run']=name
 c['tau']=CubicSpline(c.t,c.lapse).antiderivative()(c.t)
 return c
def fits(d):
 out=[]
 for start in [.35,.45,.50,.55]:
  for end in [.50,.55,.60,.625,.64]:
   x=d.tau.values;y=np.log(d.K.values);mask=(x>=start)&(x<=end)
   if mask.sum()<5 or not (x>end).any():continue
   X=x[mask];Y=y[mask]
   def model(z):return np.array([np.ones_like(z),z]).T
   def proj(z):return np.linalg.lstsq(model(z),Y,rcond=None)[0]
   def sat(r):return np.exp(-r*(X-X[0]))
   def lossS(r):return np.mean((model(sat(r))@proj(sat(r))-Y)**2)
   r=minimize_scalar(lossS,bounds=(1e-5,100),method='bounded').x
   for delta in [0,.005,.02]:
    def basis(t,z):return .5*np.log((t-z)**2+delta**2)
    def score(t):
     U=basis(t,X)
     return np.mean((model(U)@proj(U)-Y)**2)
    crit=minimize_scalar(score,bounds=(max(X)+1e-6,max(X)+5),method='bounded',options={'xatol':1e-12}).x
    coef=proj(basis(crit,X))
    active=(x<crit) if delta==0 else np.ones(len(x),bool)
    pred=np.full_like(x,np.nan);pred[active]=model(basis(crit,x[active]))@coef
    test=x>end
    rmse=lambda idx:np.sqrt(np.mean((pred[idx]-y[idx])**2))
    out.append([d.run.iloc[0],start,end,'power' if delta==0 else 'smooth'+str(delta),mask.sum(),test.sum(),rmse(mask),rmse(test),crit,-coef[1],pred[-1]-y[-1],np.isnan(pred[test]).sum()])
   def corrected(t,z):return -4*np.log(t-z)
   def score4(t):
    Z=Y-corrected(t,X)
    return np.mean((model(X)@np.linalg.lstsq(model(X),Z,rcond=None)[0]-Z)**2)
   tc=minimize_scalar(score4,bounds=(max(X)+1e-6,max(X)+5),method='bounded',options={'xatol':1e-12}).x
   active=x<tc;pred=np.full_like(x,np.nan)
   pred[active]=model(x[active])@np.linalg.lstsq(model(X),Y-corrected(tc,X),rcond=None)[0]+corrected(tc,x[active])
   out.append([d.run.iloc[0],start,end,'power4corr',mask.sum(),test.sum(),rmse(mask),rmse(test),tc,4,pred[-1]-y[-1],np.isnan(pred[test]).sum()])
   for label in ('exponential','quadratic','saturating'):
    pred=np.full_like(x,np.nan)
    if label=='saturating':pred=model(np.exp(-r*(x-X[0])))@proj(sat(r))
    else:pred=np.polyval(np.polyfit(X,Y,1 if label=='exponential' else 2),x)
    test=x>end
    rmse=lambda idx:np.sqrt(np.mean((pred[idx]-y[idx])**2))
    out.append([d.run.iloc[0],start,end,label,mask.sum(),test.sum(),rmse(mask),rmse(test),crit if label=='power' else np.nan,-coef[1] if label=='power' else np.nan,pred[-1]-y[-1],np.isnan(pred[test]).sum()])
 return out
if __name__=='__main__':
 runs=['b%d_%d_%d_%d'%(n,round(100*w),p,f) for n,w,p,f in jobs]
 pd.DataFrame([q for n in runs for q in causal(n)],columns='run t maxInward maxOutward minLapse'.split()).to_csv('speeds.csv',index=False)
 data=[series(n) for n in runs];pd.concat(data).to_csv('central.csv',index=False)
 pd.DataFrame([q for d in data for q in fits(d)],columns='run start end model train test trainErr testErr tauStar exponent logBias failed'.split()).to_csv('models.csv',index=False)
