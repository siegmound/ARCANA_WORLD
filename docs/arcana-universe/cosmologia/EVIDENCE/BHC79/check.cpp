#include <bits/stdc++.h>
using namespace std;
// Entries r,s,x,phi,a followed by their conformal time derivatives.
using Y=array<double,10>;using Grid=vector<Y>;
double sq(double x){return x*x;}
double gam;
double pot(Y y){double z=sq(y[2]);return z*((1+gam)+z*(gam*z-2*gam-.5))+(1+.25*z)*sq(y[3])+(1.5+.25*z)*sq(y[4]);}
double bump(double t){return abs(t)<1?pow(1-t*t,5):0;}
int main(int argc,char**argv){
 if(argc!=10)return 1;
 gam=stod(getenv("GAM")); int k=atoi(argv[1]),cap=atoi(argv[2]),n=6*k;
 string name=argv[3];double amp=atof(argv[4]),w=atof(argv[5]),med=atof(argv[6]),kick=atof(argv[7]),h=1./k;
 bool seed=name=="flow"||name=="seed"||name=="expand",ds=name=="ds";
 Grid y(n+1),d,a,c;
 ofstream o(argv[8]);o<<setprecision(11)<<"t,tau,k,x,P,phi,a,core,outer,energy,trap,anti,massResidual,axisError,Ricci,maxX,maxCore,mProbe,rProbe,plusProbe,minusProbe,peakGradient,maxS,maxMed2,nullResidual,native,wallAtRef,coreX\n";
 for(int i=0;i<=n;i++){
  double r=i*h,z=clamp(.5+(r-1.3)/w,0.,1.),p=bump((r-1.25)/w);
  y[i][0]=r;
  if(ds)y[i][2]=1;
  else if(seed){y[i][2]=1-z*z*z*(10+z*(-15+6*z));y[i][7]=kick*bump((r-1.3)/w);p=bump((r-1.3)/w);if(name=="flow")y[i][7]=kick*30*sq(z*(1-z))/w;}
  else y[i][7]=amp*p;
  y[i][8]=med*p;y[i][9]=-med*p;
 }
 double m=0;
 for(int i=1;i<=n;i++){
  double r=i*h,r0=r-h,rc=r-h*.5,E=0,J=0,W=2*(sq(r*r)-sq(r0*r0));Y mid{};
  for(int j=2;j<=4;j++){
   mid[j]=(y[i][j]+y[i-1][j])/2;
   double v=(y[i][j+5]+y[i-1][j+5])/2,f=(y[i][j]-y[i-1][j])/h;
   E+=.5*(v*v+f*f);J+=v*f;
  }
  E+=pot(mid);
  double B=.5*W*J/rc,C=m+.5*W*E,u=.5*(B+sqrt(B*B+4*C));
  m+=W*(E+u/rc*J);
  if(i==13*k/10)cerr<<setprecision(17)<<m;double b=sqrt(m)/r;
  y[i][5]=-b;
  double e=pot(y[i]);
  for(int j=2;j<=4;j++)e+=.5*(sq(y[i][j+5])+sq((y[min(n,i+1)][j]-y[i-1][j])/(2*h)));
  y[i][6]=b>1e-14?b/r-4*r*e/b:0;
 }
 y[0][6]=-sqrt(2*pot(y[0]));
 if(name=="expand")for(auto &v:y){v[5]*=-1;v[6]*=-1;}
 double t=0,tau=0,peak=0,largest=0,next=0;
 for(int step=0;;step++){
  n=int((atof(argv[9])-t)*k); if(n<50)return 0; a=y;c=y;d.resize(n+1);
  double dt=.30*h,inc=0;
  bool refine=false;
  for(int stage=0;stage<4;stage++){
   double mass=0,old=0,core=0,outer=0,energy=0,trap=0,anti=0,err=0,ric=0,probe=0,pr=0,pl=0,mi=0,grad=0,axis=0,mxs=0,ms=0,nr=0,wall=0;
   double native=0;bool live=true;bool inside=true,ix=true;double cx=0;
   for(int j=0;j<10;j++)a[n][j]=4*a[n-1][j]-6*a[n-2][j]+4*a[n-3][j]-a[n-4][j];
   for(int i=0;i<n;i++){
    auto &v=a[i];auto &f=d[i];Y z{},zz{};
    for(int j=0;j<5;j++){
     double left=i?a[i-1][j]:(j?a[1][j]:-a[1][0]);
     z[j]=(a[i+1][j]-left)*(.5/h);
     zz[j]=(a[i+1][j]-2*v[j]+left)/(h*h);f[j]=v[j+5];
    }
    double r=v[0],rt=v[5],rz=z[0],e=exp(2*v[1]),U=pot(v),G=0,J=0,T=0;
    for(int j=2;j<=4;j++){G+=sq(z[j]);T+=sq(v[j+5]);J+=z[j]*v[j+5];}
    double kin=.5*(T+G)/e,E=U+kin,src=8*(E*rz-rt*J/e);
    double M;
    if(i){
     // Integrate m_z with exact z^3 shell weight.
     double q=i*h;
     double val=src*pow(r/q,3);
     mass+=(old+val)*(sq(q*q)-sq(sq(q-h)))/8;old=val;
     M=mass/sq(r*r);
    }else{old=src*pow(rz,3);M=2*E;axis=abs(rz/sqrt(e)-1);}
    if(!(isfinite(M)&&e>0&&isfinite(e)) || (i&&r<=0))return 3;
    f[5]=zz[0]+r*e*(8*U-2*M);
    f[6]=zz[1]+e*(3*M-4*U)-6*(T-G);
    double x=v[2],p=v[3],g=v[4],X=x*x;
    double L[5]={0,0,x*(2*(1+gam)-(8*gam+2)*X+6*gam*X*X+.5*(p*p+g*g)),p*(2+.5*X),g*(3+.5*X)};
    for(int j=2;j<=4;j++)f[j+5]=zz[j]+3*(i?(rz*z[j]-rt*v[j+5])/r:zz[j]-v[6]*v[j+5])-e*L[j];
    if(stage==0 && i*h<5.2-t){
     mxs=max(mxs,abs(v[1]));ms=max(ms,p*p+g*g);
     if(i){
      double rtz=(a[i+1][5]-a[i-1][5])/(2*h);
      for(int sg:{-1,1}){
       double A=f[5]+zz[0]+2*sg*rtz,B=2*(v[6]+sg*z[1])*(rt+sg*rz),C=4*r*(T+G+2*sg*J);
       nr=max(nr,abs(A-B+C)/(1+abs(A)+abs(B)+abs(C)));
      }
     }
     if(abs(x)<sqrt((gam+1)/(3*gam))||kin>.05||rz<=0)live=false;if(live)native=r;if(!live||abs(x)<sqrt(2./3))inside=false;
     if(abs(x)<sqrt(2./3)||.5*(sq(z[2])+sq(v[7]))/e>.05||rz<=0)ix=false;if(ix)cx=r;if(inside)core=r;if(inside&&r>=.8944271909999)wall=1;
     if(i&&rt+rz<0&&rt-rz<0)trap=max(trap,r);
     if(i&&rt+rz>0&&rt-rz>0)anti=max(anti,r);
     if(i)err=max(err,abs(1+(rt*rt-rz*rz)/e-M*r*r)/(1+abs(M*r*r)));
     energy=max(energy,E);ric=max(ric,abs(12*(G-T)/e+40*U));
     grad=max(grad,sqrt(T+G));
     if(i==k){probe=mass;pr=r;pl=3*(rt+rz)/r;mi=3*(rt-rz)/r;}
     outer=r;
    }
   }
   for(int j=0;j<10;j++)d[n][j]=2*d[n-1][j]-d[n-2][j];
   if(stage==0){
    peak=max(peak,abs(y[0][2]));largest=max(largest,core);
    bool stop=t>=(ds?1.:seed?1.1:2.)-1e-10||mxs>2.5||energy>100||outer<.88||err>.03||((err>=.01||nr>=.01)&&t>=next-1e-10)||axis>.01;
    refine=k<cap && (grad*h>.012 || err>.001 || (abs(y[0][2])>.8&&!seed&&!ds&&core<16*h));
    if(stop||refine||t>=next-1e-10){
     o<<t<<','<<tau<<','<<k<<','<<y[0][2]<<','<<y[0][7]*exp(-y[0][1])<<','<<y[0][3]<<','<<y[0][4]<<','<<core<<','<<outer<<','<<energy<<','<<trap<<','<<anti<<','<<err<<','<<axis<<','<<ric<<','<<peak<<','<<largest<<','<<probe<<','<<pr<<','<<pl<<','<<mi<<','<<grad<<","<<mxs<<","<<ms<<","<<nr<<","<<native<<","<<wall<<","<<cx<<'\n';
     if(t>=next-1e-10)next+=.005;
    }
    if(stop)return 0;
    if(refine)break;
   }
   double weight=dt*(stage==0||stage==3?1.:2.)/6;
   inc+=weight*exp(a[0][1]);
   for(int i=0;i<=n;i++)for(int j=0;j<10;j++){
    c[i][j]+=weight*d[i][j];a[i][j]=y[i][j]+dt*(stage==2?1:.5)*d[i][j];
   }
  }
  if(refine){
   Grid b(2*n+1);
   for(int i=0;i<=n;i++){
    b[2*i]=y[i];if(i<n)for(int j=0;j<10;j++){
     double l=i?y[i-1][j]:((j==0||j==5)?-1:1)*y[1][j];
     double r=i+2<=n?y[i+2][j]:2*y[n][j]-y[n-1][j];
     b[2*i+1][j]=(9*(y[i][j]+y[i+1][j])-l-r)/16;
    }
   }
   y.swap(b);k*=2;n*=2;h*=.5;continue;
  }
  t+=dt;tau+=inc;y.swap(c);
 }
}
