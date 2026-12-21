#include<bits/stdc++.h>
using namespace std;
// t,r,u and two tangential Cartesian axes. gtt,gtr,gtu,grr,gru,guu,gAA,x,y,phi,a
using V=array<double,22>;
using Grid=vector<V>;
constexpr int ix[7]={0,0,0,1,1,2,3},jx[7]={0,1,2,1,2,2,3};
double sq(double x){return x*x;}
int main(int argc,char**argv){
 int n=atoi(argv[1]),m=atoi(argv[6]),N=n*m,ns=atoi(argv[3]),count=atoi(argv[4]); double h=atof(argv[2]),dt=.05/ns,eps=atof(argv[5]),omega=2*M_PI/(atoi(argv[8])*h);
 double amp=atof(argv[7]);
 Grid y(N),a(N),d(N),c(N);
 ifstream input("input.bin",ios::binary);if(!input.read((char*)y.data(),sizeof(V)*N))return 2;
 ofstream out("states.bin",ios::binary);
 const int shifts[4]={-2,-1,1,2};const double weights[4]={1.,-8.,8.,-1.};
 auto odd=[](int l){l%=11;return l==1||l==4;};
 vector<double> J(n),B(n);
 for(int j=0;j<n;j++){J[j]=1-eps*cos(omega*h*(j-n/2));B[j]=eps*omega*sin(omega*h*(j-n/2));}
 vector<int> edge;
 for(int i=0;i<m;i++)for(int j=0;j<n;j++)
   if(i>=m-4||j<4||j>=n-4)edge.push_back(i*n+j);
 ifstream ghost("edge.bin",ios::binary);
 Grid poly(6*edge.size());
 vector<int> face;
 for(int i=0;i<m-4;i++)for(int j=4;j<n-4;j++)if(i==m-5||j==4||j==n-5)face.push_back(i*n+j);
 Grid target(6*face.size()*3);
 ifstream tgt("target.bin",ios::binary);
 double strength=atof(argv[9]);
 auto setedge=[&](Grid& v,double x){
   for(size_t j=0;j<edge.size();j++)for(int k=0;k<22;k++){
     double r=0;for(int l=5;l>=0;l--)r=r*x+poly[l*edge.size()+j][k];
     v[edge[j]][k]=r;
   }
 };
 for(int step=0;step<ns*count;step++){
  if(step%ns==0&&!ghost.read((char*)poly.data(),sizeof(V)*poly.size()))return 4;
  if(step%ns==0&&!tgt.read((char*)target.data(),sizeof(V)*target.size()))return 5;
  a=y;c=y;
  for(int stage=0;stage<4;stage++){
   setedge(a,(step%ns+(stage==0?0:stage==3?1:.5))/ns);
   for(int i=0;i<m-4;i++){
    double s=h*(i+.5),r=s-eps*sin(omega*s)/omega,jr=1-eps*cos(omega*s),br=eps*omega*sin(omega*s);
    for(int j=4;j<n-4;j++){
     int ij=i*n+j;auto &v=a[ij];auto &f=d[ij];
     auto at=[&](int di,int dj,int l){
      int row=i+di,col=j+dj;col=col<0?col+n:col>=n?col-n:col;
      return row<0? (odd(l)?-1.:1.)*a[(-1-row)*n+col][l]:a[row*n+col][l];};
     double det=v[3]*v[5]-sq(v[4]),brad=(v[5]*v[1]-v[4]*v[2])/det,bu=(v[3]*v[2]-v[4]*v[1])/det;
     double al2=-v[0]+v[1]*brad+v[2]*bu;
     if(!(al2>0&&det>0&&v[6]>0&&v[3]>0))return 3;
     double I[5][5]={};I[0][0]=-1/al2;I[0][1]=I[1][0]=brad/al2;I[0][2]=I[2][0]=bu/al2;
     I[1][1]=v[5]/det-sq(brad)/al2;I[2][2]=v[3]/det-sq(bu)/al2;I[1][2]=I[2][1]=-v[4]/det-brad*bu/al2;I[3][3]=I[4][4]=1/v[6];
     double z[3][11],D[5][5][5]={};
     for(int l=0;l<11;l++){
      z[0][l]=f[l]=v[l+11];double box=0;
      for(int p=0;p<2;p++){
       double jac=p?J[j]:jr,bias=p?B[j]:br;
       auto dx=[&](int t){return at(-2*(1-p),-2*p,t)-8*at(p-1,-p,t)+8*at(1-p,p,t)-at(2*(1-p),2*p,t);};
       z[p+1][l]=dx(l)/(12*h*jac);
       double dd=(-at(-2*(1-p),-2*p,l)+16*at(p-1,-p,l)-30*v[l]+16*at(1-p,p,l)-at(2*(1-p),2*p,l))/(12*h*h);
       box+=I[p+1][p+1]*(dd-bias*z[p+1][l])/sq(jac)+2*I[0][p+1]*dx(l+11)/(12*h*jac);
      }
      double sum=0;
      for(int p=0;p<4;p++)for(int q=0;q<4;q++)sum+=weights[p]*weights[q]*at(shifts[p],shifts[q],l);
      double angular=2*z[1][l]/r;
      if(odd(l))angular-=2*v[l]/sq(r);
      if(l==3)angular-=4*(v[3]-v[6])/sq(r);
      if(l==6)angular+=2*(v[3]-v[6])/sq(r);
      box+=2*I[1][2]*sum/(144*h*h*jr*J[j])+I[3][3]*angular;
      f[l+11]=box;
      if(l<7)for(int p=0;p<3;p++)D[p][ix[l]][jx[l]]=D[p][jx[l]][ix[l]]=z[p][l];
     }
     double G[5][5][5],U[5][5][5]={},T[5][5][5]={};
     for(int p=0;p<3;p++)D[p][4][4]=D[p][3][3];
     for(int b=3;b<5;b++)for(int p=0;p<3;p++)D[b][b][p]=D[b][p][b]=(p==0?v[1]:p==1?v[3]-v[6]:v[4])/r;
     for(int b=0;b<5;b++)for(int p=0;p<5;p++)for(int q=0;q<5;q++)
      G[b][p][q]=.5*(D[p][b][q]+D[q][b][p]-D[b][p][q]);
     for(int b=0;b<4;b++)for(int p=0;p<5;p++)for(int q=0;q<5;q++)
      for(int t=p<3?0:p;t<(p<3?3:p+1);t++){
       U[b][p][q]+=I[p][t]*G[t][b][q];T[b][p][q]+=I[p][t]*D[b][t][q];
      }
     double u=h*(j-n/2)-eps*sin(omega*h*(j-n/2))/omega;
     double F0=amp*exp(-sq(r)-2*(1-cos(omega*u))/sq(omega));
     double DF[5]={0.,-2*r*F0,-2*sin(omega*u)*F0/omega,0.,0.};
     double X=sq(v[7])+sq(v[8]),M=sq(v[9])+sq(v[10]);
     double W=.02/3*(X*(9+X*(8*X-16.5))+.5*sq(v[8])+(1+.25*X)*M+.5*sq(v[10])-2);
     double F=18-66*X+48*X*X+.5*M,grad[4]={F*v[7],(1+F)*v[8],(2+.5*X)*v[9],(3+.5*X)*v[10]};
     for(int l=0;l<7;l++){
      int b=ix[l],e=jx[l];double src=-2*W*v[l]+F0*v[l+11]+v[b]*DF[e]+v[e]*DF[b];
      if(b<3)for(int p=7;p<11;p++)src-=.02*z[b][p]*z[e][p];
      for(int p=0;p<5;p++)for(int q=0;q<5;q++){
       src+=T[b][p][q]*T[e][q][p]-2*U[b][p][q]*U[e][q][p];
       for(int t=q<3?0:q;t<(q<3?3:q+1);t++)
        src+=I[q][t]*(T[b][p][q]*G[e][p][t]+T[e][p][q]*G[b][p][t]);
      }
      f[l+11]=al2*(f[l+11]-src);
     }
     for(int l=7;l<11;l++)f[l+11]=al2*(f[l+11]-grad[l-7]-F0*v[l+11]);
    }
   }
   // Principal normal characteristic penalty relative to the coarse predictor
   double tau=(step%ns+(stage==0?0:stage==3?1:.5))/ns;
   for(size_t q=0;q<face.size();q++){
    int p=face[q],i=p/n,j=p%n;
    auto& w=a[p];double det=w[3]*w[5]-w[4]*w[4],brad=(w[5]*w[1]-w[4]*w[2])/det,bu=(w[3]*w[2]-w[4]*w[1])/det;
    double al=sqrt(-w[0]+brad*w[1]+bu*w[2]);
    for(int dir=0;dir<2;dir++){
     if(dir==0?i!=m-5:(j!=4&&j!=n-5))continue;
     int sg=dir&&j==4?-1:1,inc=dir?1:n;
     double dh=h*(dir?J[j]:1-eps*cos(omega*h*(i+.5)));
     double beta=sg*(dir?bu:brad),wave=al*sqrt((dir?w[3]:w[5])/det);
     double vp=-beta+wave,vm=-beta-wave;
     if(vm>=0||vp<=0)continue;
     auto pred=[&](int side,int k){double value=0;for(int l=5;l>=0;l--)value=value*tau+target[(l*face.size()+q)*3+side][k];return value;};
     for(int k=0;k<11;k++){
      double delta=w[k+11]-pred(0,k+11)+vp*sg*((a[p+inc][k]-a[p-inc][k])/(2*dh)-pred(dir+1,k));
      d[p][k+11]-=strength*(-vm)/dh*delta;
     }
    }
   }
   for(int i=0;i<(m-2)*n;i++)for(int l=0;l<22;l++){
    c[i][l]+=dt*(stage==0||stage==3?1:2)/6*d[i][l];
    a[i][l]=y[i][l]+dt*(stage==2?1:.5)*d[i][l];
   }
  }
  // Sixth derivative grid filter, even/odd regularity at the origin
  for(int i=0;i<m-4;i++)for(int j=4;j<n-4;j++){
   int ii=i*n+j;
   for(int l=0;l<22;l++){
    double q=-40*c[ii][l];
    for(int t=1;t<=3;t++){
     double f=t==1?15:t==2?-6:1;
     int a=i-t;
     q+=f*((a<0?(odd(l)?-1:1)*c[(-1-a)*n+j][l]:c[a*n+j][l])+c[ii+t*n][l]+c[i*n+(j+t)%n][l]+c[i*n+(j+n-t)%n][l]);
    }
    y[ii][l]=c[ii][l]+.65*dt/(64*h)*q;
   }
  }
  for(int i=(m-3)*n;i<N;i++)y[i]=c[i];
  setedge(y,(step%ns+1.)/ns);
  if((step+1)%ns==0){out.write((char*)y.data(),sizeof(V)*N);out.flush();}
 }
}
