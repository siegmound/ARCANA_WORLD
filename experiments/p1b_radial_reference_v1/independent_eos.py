"""Independent SI BM3+Debye and high-precision CALPHAD pressure derivatives."""
import json,math
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from provider import ROOT,SLB_2011,SE_2015
import mpmath as mp
mp.mp.dps=60
results=[]
for name in ['forsterite','periclase','mg_perovskite']:
 m=getattr(SLB_2011,name)();p=m.params
 def independent_pressure(x,T):
  f=(x**(-2/3)-1)/2;gam=p['grueneisen_0'];a1=6*gam;a2=-12*gam+36*gam**2-18*p['q_0']*gam;sq=1+a1*f+.5*a2*f*f;theta=p['Debye_0']*math.sqrt(sq);gamma=(2*f+1)*(a1+a2*f)/(6*sq)
  def energy(T):
   y=theta/T;D=3/y**3*quad(lambda z:z**3/np.expm1(z),0,y,epsabs=1e-12,epsrel=1e-12)[0];return 3*p['n']*8.31446261815324*T*D
  cold=1.5*p['K_0']*(x**(-7/3)-x**(-5/3))*(1+.75*(p['Kprime_0']-4)*(x**(-2/3)-1))
  return cold+gamma/(p['V_0']*x)*(energy(T)-energy(300.))
 for T in [300.,1000.]:
  for P in [30e9,100e9]:
   x=brentq(lambda x:independent_pressure(x,T)-P,.3,1.2,xtol=1e-14,rtol=1e-14);m.set_state(P,T);error=abs(p['V_0']*x/m.molar_volume-1);results.append({'phase':name,'P':P,'T':T,'volume_relative':error,'pass':bool(error<=1e-6)})
# Independent high-precision derivative of the unmodified published-potential implementation.
# Copy parameters, not the original finite-difference derivative values.
for T in [300.,1000.,1500.]:
 m=SE_2015.hcp_iron();m.set_state(200e9,T);p=m.params;P=mp.mpf('200e9');R=mp.mpf('8.31446261815324');K0=mp.mpf(p['K_0']);V0=mp.mpf(p['V_0'])
 def gamma(n,a,x):
  a=mp.mpf(a)
  return 3*a**(1-n)/n*sum(mp.binomial(n,k)*(a-1)**(n-k)*(-3*mp.log(x) if k==3 else x**(3-k)*mp.mpf(k)/(k-3)) for k in range(n+1))
 def theta(P):
  a=1/(3*mp.mpf(p['b'][0])-1);kb=K0/(1+mp.mpf(p['delta'][0]));x=1/(1-a+a*mp.sqrt(1+2*P/(3*a*kb)));return mp.mpf(p['theta_0'])*mp.exp(mp.mpf(p['grueneisen_0'])/(1+mp.mpf(p['delta'][0]))*(gamma(2,a,x)-gamma(2,a,1)))
 C=mp.mpf(m.method._C_T(T,p))
 def potential(P):
  gc=mp.mpf(0)
  for n in range(2,6):
   a=mp.mpf(p['a'][n-2]);x=1/(1-a+a*(1+n*P/(3*a*K0))**(mp.mpf(1)/n));gc+=mp.mpf(p['c'][n-2])*(gamma(n,a,x)-gamma(n,a,1))
  b=mp.mpf(p['b'][1]);delta=mp.mpf(p['delta'][1]);f=mp.sqrt(1+2*b*(1+delta)*P/K0);I=(b+f)/(1+b)*mp.exp((1-f)/b);gqh=3*p['n']*R*T*mp.log(1-mp.exp(-theta(P)/T))
  return K0*V0*gc+gqh+C*(1-I)
 V=mp.diff(potential,P);K=-V/mp.diff(potential,P,2);ev=float(abs(V/mp.mpf(m.molar_volume)-1));ek=float(abs(K/mp.mpf(m.isothermal_bulk_modulus_reuss)-1));results.append({'phase':'hcp_iron','P':float(P),'T':T,'volume_relative':ev,'K_relative':ek,'precision_decimal_digits':60,'pass':ev<=1e-6 and ek<=1e-4})
result={'status':'PASS' if all(x['pass'] for x in results) else 'FAILED','checks':results,'qualification_points_upper_bound_including_prior':2197+len(results),'independence':'separate BM3+Debye quadrature/root; mpmath60digit differentiation of CALPHAD potential; no PREM fitting'}
with (ROOT/'INDEPENDENT_EOS.json').open('x') as f:json.dump(result,f,indent=2)
print(json.dumps(result))
