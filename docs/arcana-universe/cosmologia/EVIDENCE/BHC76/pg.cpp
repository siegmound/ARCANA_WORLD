#include <bits/stdc++.h>
using namespace std;
using V=vector<double>;
double U(double x){double s=x*x;return s*(2+s*(s-2.5));}
double D(double x){double s=x*x;return x*(4+s*(6*s-10));}
double bump(double r){return abs(r)>=1?0:pow(1-r*r,5);}
int main(int argc,char**argv){
 if(argc!=8)return 1;
 int k=atoi(argv[1]),n=6*k;double h=1./k,A=atof(argv[2]),w=atof(argv[3]),R=atof(argv[4]),T=atof(argv[5]),kick=atof(argv[6]);
 ofstream out(argv[7]);out<<setprecision(12)<<"t,x0,p0,core,rtrap,bmax,mass,rhoMax,RicciAbs,fluxPlus,fluxMinus,lapseMax,thetaPlusMin,thetaMinusMax,balance,peakX,peakCore,outerActivity\n";
 V x(n+1),p(n+1),b(x),l(x),dx(x),dp(x),a(x),q(x),X(x),P(x),F(x),G(x),last(x);
 for(int i=0;i<=n;i++){
  double r=i*h;
  if(R>0){double z=clamp((r-R)/w+.5,0.,1.);x[i]=A*(1-z*z*z*(10+z*(-15+6*z)));p[i]=kick*bump((r-R)/w);}
  else p[i]=A*bump((r-1.25)/w);
 }
 double vmax,mm;
 auto rhs=[&](const V& y,const V& z){
  l[0]=1;mm=0;vmax=1;
  for(int i=1;i<=n;i++){
   double r=i*h,r0=r-h,c=(r+r0)/2,d=(y[i]-y[i-1])/h,j=(z[i]+z[i-1])/2;
   double W=2*((r*r*r*r)-(r0*r0*r0*r0)),e=.5*(j*j+d*d)+U(.5*(y[i]+y[i-1]));
   double B=.5*W*j*d/c,C=mm+.5*W*e;
   double u=.5*(B+sqrt(B*B+4*C)),s=u/c;
   mm+=W*(e+s*j*d);
   if(mm<0 || !isfinite(mm))throw runtime_error("mass");
   b[i]=sqrt(mm)/r;
   l[i]=l[i-1]*exp(s>1e-100?-4*h*c*j*d/s:0);
   vmax=max(vmax,l[i]*(1+b[i]));
   F[i]=c*c*c*.5*(l[i]+l[i-1])*(d+.5*(b[i]+b[i-1])*j);
  }
  for(int i=0;i<n;i++){
   double r=i*h,rp=r+h/2,rm=max(0.,r-h/2);
   dx[i]=l[i]*(z[i]+b[i]*(i?(y[i+1]-y[i-1])/(2*h):0));
   dp[i]=4*(F[i+1]-F[i])/((rp*rp*rp*rp)-(rm*rm*rm*rm))-l[i]*D(y[i]);
  }
 };
 double t=0,next=0,prev=0,peak=0,cmax=0,bt=0;
 for(int step=0;;step++){
  rhs(x,p);
  double core=0,rt=0,bm=0,rho=0,ric=0,fp=0,fm=0,tp=1e20,tm=-1e20,bal=0;
  bool inside=true;
  for(int i=0;i<n;i++){
   double r=i*h,d=i?(x[i+1]-x[i-1])/(2*h):0,u=U(x[i]),e=.5*(p[i]*p[i]+d*d)+u;
   if(abs(x[i])<sqrt(2./3)||.5*(d*d+p[i]*p[i])>.05)inside=false;
   if(inside)core=r;
   if(b[i]>=1)rt=r;
   bm=max(bm,b[i]);rho=max(e,rho);ric=max(ric,abs(12*(d*d-p[i]*p[i])+40*u));
   fp=max(fp,pow(p[i]+d,2));fm=max(fm,pow(p[i]-d,2));
   if(i){tp=min(tp,3*(1-b[i])/r);tm=max(tm,-3*(1+b[i])/r);}
   double m=r*r*b[i]*b[i],rate=8*r*r*r*l[i]*((p[i]+b[i]*d)*(d+b[i]*p[i]));
   if(step)bal=max(bal,abs((m-last[i])/prev-rate));
   last[i]=m;
  }
  peak=max(peak,abs(x[0]));cmax=max(cmax,core);bt=max(bt,abs(x[n-1]));bool stop=t>=T-1e-12||rho>100||vmax>100||step>50000;
  if(t>=next-1e-10||stop){
   out<<t<<','<<x[0]<<','<<p[0]<<','<<core<<','<<rt<<','<<bm<<','<<mm<<','<<rho<<','<<ric<<','<<fp<<','<<fm<<','<<*max_element(l.begin(),l.end())<<','<<tp<<','<<tm<<','<<bal<<","<<peak<<","<<cmax<<","<<bt<<'\n';next+=.01;
  }
  if(stop)break;
  double dt=min({.25*h/vmax,T-t,next-t});prev=dt;
  for(int j=0;j<4;j++){
   if(j)rhs(a,q);
   double wt=(j==0||j==3)?1./6:1./3;
   for(int i=0;i<n;i++){
    if(!j){X[i]=x[i];P[i]=p[i];}
    a[i]=x[i]+dt*(j==2?1:.5)*dx[i];q[i]=p[i]+dt*(j==2?1:.5)*dp[i];
    X[i]+=dt*wt*dx[i];P[i]+=dt*wt*dp[i];
   }
  }
  x.swap(X);p.swap(P);t+=dt;
 }
}
