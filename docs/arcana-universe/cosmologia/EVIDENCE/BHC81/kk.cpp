#include <bits/stdc++.h>
using namespace std;
// Einstein-frame radius, conformal log, x, phi, a, y, radion, then time derivatives.
using V=array<double,14>;using Grid=vector<V>;
const double l=sqrt(8.);
double gam;
double sq(double x){return x*x;}
double pot(const V& u,V* grad=nullptr){
 double x=u[2],p=u[3],a=u[4],y=u[5],X=x*x+y*y,c=exp(-l*u[6]);
 double W=c*(X*(1+gam+X*(gam*X-.5-2*gam))+.5*y*y+(1+.25*X)*p*p+(1.5+.25*X)*a*a);
 if(grad){
  double f=2*(1+gam)-(8*gam+2)*X+6*gam*X*X+.5*(p*p+a*a);
  *grad={0,0,c*f*x,c*(2+.5*X)*p,c*(3+.5*X)*a,c*(1+f)*y,-l*W};
 }
 return W;
}
int main(int argc,char** argv){
 if(argc!=8)return 1;
 int k=stoi(argv[1]);gam=stod(argv[2]);double F=stod(argv[3]),A=stod(argv[4]),Z=stod(argv[5]);string name=argv[6];
 ofstream o(argv[7]);o<<setprecision(13)<<"t,tau,b,F,x,Kcenter,core,fieldRadius,outer,energy,axis,massErr,nullErr,maxS,trap,bmin,bmax,wallFlux,edgeMass,ricci5,theta,integral,source,gradient,work,fluxQ,fluxB,coreAreaRadius,areaOuter,coreLoose,coreTight\n";
 double h=1./k,t=0,tau=0,next=0,m=0;
 int n=round(Z*k);Grid u(n+1),a,d(n+1),c;
 for(int i=0;i<=n;i++){
  V &v=u[i];double r=i*h,z=clamp(.5+(r-1.3)/.8,0.,1.);
  v[0]=r;v[13]=F/l;
  if(name=="shell")v[13]*=pow(max(0.,1-sq((r-.97)/.26)),4);
  if(name=="wall"||name=="shell"){
   v[2]=1-z*z*z*(10+z*(-15+6*z));v[9]=.95*30*sq(z*(1-z))/.8;
   v[10]=v[11]=v[12]=A/sqrt(3.);
  }else if(name=="ds")v[2]=1;
 }
 for(int i=0;i<=n;i++){
  V &v=u[i];double r=i*h,E=pot(v);
  for(int j=2;j<7;j++)E+=.5*(sq(v[j+7])+sq(i?(u[min(n,i+1)][j]-u[i-1][j])/(2*h):0.));
  if(!i){v[8]=-sqrt(4*E);continue;}
  double J=0,D=0,rc=r-h*.5;V mid{};
  for(int j=2;j<7;j++){
   mid[j]=(v[j]+u[i-1][j])/2;double p=(v[j+7]+u[i-1][j+7])/2,q=(v[j]-u[i-1][j])/h;
   J+=p*q;D+=.5*(p*p+q*q);
  }
  D+=pot(mid);double w=4*(r*r*r-(r-h)*(r-h)*(r-h)),B=.5*w*J/sqrt(rc);
  double q=.5*(B+sqrt(B*B+4*(m+.5*w*D)));m+=w*(D+q*J/sqrt(rc));
  v[7]=-sqrt(m/r);v[8]=v[7]<0?-.5*v[7]/r+6*r*E/v[7]:0;
 }
 for(;;){
  n=int((Z-t)*k);if(n<32)return 0;
  a=u;c=u;double dt=.3*h,inc=0;
  for(int stage=0;stage<4;stage++){
   double old=0,mass=0,core=0,field=0,out=0,energy=0,axis=0,err=0,nr=0,ms=0,trap=0,bmin=1e30,bmax=0,flux=0,K0=0,ric=0,I=0,S=0,Gb=0,work=0,qf=0,bf=0;
   bool inside=true,phase=true,loose=true,tight=true;double ar=0,ao=0,cl=0,ct=0;
   for(int j=0;j<14;j++)a[n][j]=4*a[n-1][j]-6*a[n-2][j]+4*a[n-3][j]-a[n-4][j];
   for(int i=0;i<n;i++){
    auto &v=a[i];auto &f=d[i];V z{},zz{},L{};
    double T=0,G=0,J=0;
    for(int j=0;j<7;j++){
     double left=i?a[i-1][j]:(j?a[1][j]:-a[1][0]);
     z[j]=(a[i+1][j]-left)*(.5/h);zz[j]=(a[i+1][j]-2*v[j]+left)/(h*h);f[j]=v[j+7];
     if(j>=2){T+=sq(f[j]);G+=sq(z[j]);J+=f[j]*z[j];}
    }
    double r=v[0],rt=v[7],rz=z[0],e=exp(2*v[1]),W=pot(v,&L);
    double E=W+.5*(T+G)/e,src=12*(E*rz-rt*J/e),M;
    if(i){
     double q=i*h,val=src*sq(r/q);
     mass+=(old+val)*(q*q*q-(q-h)*(q-h)*(q-h))/6;old=val;M=mass/(r*r*r);
    }else{old=src*sq(rz);M=4*E;axis=abs(rz/sqrt(e)-1);}
    if(!(isfinite(M)&&e>0&&isfinite(e))||(i&&r<=0))return 3;
    f[7]=zz[0]+r*e*(12*W-M);f[8]=zz[1]+e*M-6*(T-G);
    for(int j=2;j<7;j++)f[j+7]=zz[j]+2*(i?(rz*z[j]-rt*v[j+7])/r:zz[j]-v[8]*v[j+7])-e*L[j];
    if(stage==0){
     double b=exp(l*v[6]),R=r/sqrt(b),Rz=rz-.5*l*r*z[6],K=.5*b*(T+G-sq(f[6])-sq(z[6]))/e;
     if(!i)K0=K;
     bmin=min(bmin,b);bmax=max(bmax,b);
     if(abs(v[2])<sqrt(2./3)||Rz<=0)phase=false;
     if(!phase||K>.05)inside=false;
     if(!phase||K>.075)loose=false;if(!phase||K>.025)tight=false;
     if(loose)cl=R;if(tight)ct=R;if(inside){core=R;ar=r;}ao=r;if(phase)field=R;out=R;
     if(n>k+1 && i<=k){
      double weight=(i==k?.5:1)*h*r*r;
      I+=weight*l*f[6];S+=weight*8*e*W;work+=weight*e*W*l*f[6];
      if(i==k){Gb=r*r*l*z[6];flux=-sq(r)*J/e;bf=-sq(r)*z[6]*f[6]/e;qf=flux-bf;}
     }
     energy=max(energy,E);ms=max(ms,abs(v[1]));
     ric=max(ric,abs(b*(12*(G-T-sq(z[6])+sq(f[6]))/e+40*W)));
     if(i){
      if(rt+rz<0&&rt-rz<0)trap=max(trap,R);
      err=max(err,abs(1+(rt*rt-rz*rz)/e-M*r*r)/(1+abs(M*r*r)));
      double rtz=(a[i+1][7]-a[i-1][7])/(2*h);
      for(int sg:{-1,1}){
       double aa=f[7]+zz[0]+2*sg*rtz,bb=2*(v[8]+sg*z[1])*(rt+sg*rz),cc=6*r*(T+G+2*sg*J);
       nr=max(nr,abs(aa-bb+cc)/(1+abs(aa)+abs(bb)+abs(cc)));
      }
     }
    }
   }
   for(int j=0;j<14;j++)d[n][j]=2*d[n-1][j]-d[n-2][j];
   if(!stage){
    bool stop=energy>=100||axis>=.01||err>=.01||nr>=.01||ms>=2.5||t>=.5||out<.88;
    if(stop||t>=next-1e-10){
     double b=exp(l*u[0][6]),q=sqrt(b)*exp(-u[0][1]),F0=l*u[0][13]*q;
     o<<t<<','<<tau<<','<<b<<','<<F0<<','<<u[0][2]<<','<<K0<<','<<core<<','<<field<<','<<out<<','<<energy<<','<<axis<<','<<err<<','<<nr<<','<<ms<<','<<trap<<','<<bmin<<','<<bmax<<','<<flux<<','<<mass<<','<<ric<<','<<3*q*u[0][8]-.5*F0<<','<<I<<','<<S<<','<<Gb<<','<<work<<','<<qf<<','<<bf<<','<<ar<<','<<ao<<','<<cl<<','<<ct<<'\n';
     next+=.001;
    }
    if(stop)return 0;
   }
   double weight=dt*(stage==0||stage==3?1.:2.)/6;
   inc+=weight*exp(a[0][1]-.5*l*a[0][6]);
   for(int i=0;i<n;i++)for(int j=0;j<14;j++){
    c[i][j]+=weight*d[i][j];a[i][j]=u[i][j]+dt*(stage==2?1:.5)*d[i][j];
   }
  }
  t+=dt;tau+=inc;u.swap(c);
 }
}
