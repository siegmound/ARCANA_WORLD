#include <bits/stdc++.h>
using namespace std;
// g_rr,g_ru,g_uu,log(R/r),x,y,phi,a, then P_ab=dot(g_ab)/2,H and field momenta
using V=array<double,16>;
using Grid=vector<V>;
const double k=.01;
double sq(double x){return x*x;}
int main(int argc,char**argv){
 if(argc!=5)return 1;
 int n=atoi(argv[1]),m=n/2,N=n*m,ns=atoi(argv[3]),count=atoi(argv[4]);double h=atof(argv[2]),dt=.1/ns;
 Grid y(N),a(N),d(N),c(N);
 ifstream input("input.bin",ios::binary);if(!input.read((char*)y.data(),sizeof(V)*N))return 2;
 ofstream out("states.bin",ios::binary);
 const int shifts[4]={-2,-1,1,2};const double weights[4]={1.,-8.,8.,-1.};
 for(int step=0;step<ns*count;step++){
  a=y;c=y;
  for(int stage=0;stage<4;stage++){
   // smooth polar axis: extrapolate the r^2 anisotropy from four adjacent cells
   for(int j=0;j<n;j++){
    double d0=0,d1=0;
    for(int i=1;i<=4;i++){
     double w=.25/sq(i+.5);
     for(int l=1;l<=4;l++)if(l!=i)w*=(.25-sq(l+.5))/(sq(i+.5)-sq(l+.5));
     auto &v=a[i*n+j];d0+=w*(v[0]-exp(2*v[3]));d1+=w*(v[8]-v[11]*exp(2*v[3]));
    }
    a[j][0]=exp(2*a[j][3])+d0;a[j][8]=a[j][11]*exp(2*a[j][3])+d1;
    if(stage==0){c[j][0]=y[j][0]=a[j][0];c[j][8]=y[j][8]=a[j][8];}
   }
   for(int i=0;i<m-2;i++){
    double r=h*(i+.5);
    for(int j=0;j<n;j++){
     int ij=i*n+j;auto &v=a[ij];auto &f=d[ij];
     auto at=[&](int di,int dj,int l){
      int row=i+di,col=j+dj;col=col<0?col+n:col>=n?col-n:col;
      return row<0? (l==1?-1.:1.)*a[(-1-row)*n+col][l]:a[row*n+col][l];};
     double z[2][8],zz[2][2][8];
     for(int l=0;l<8;l++){
      for(int p=0;p<2;p++){
       double aa=at(-2*(1-p),-2*p,l),b=at(p-1,-p,l),cc=at(1-p,p,l),dd=at(2*(1-p),2*p,l);
       z[p][l]=(aa-8*b+8*cc-dd)/(12*h);
       zz[p][p][l]=(-aa+16*b-30*v[l]+16*cc-dd)/(12*h*h);
      }
      double sum=0;
      for(int p=0;p<4;p++)for(int q=0;q<4;q++)sum+=weights[p]*weights[q]*at(shifts[p],shifts[q],l);
      zz[0][1][l]=zz[1][0][l]=sum/(144*h*h);
      f[l]=v[8+l]*(l<3?2:1);
     }
     double det=v[0]*v[2]-sq(v[1]),inv[2][2]={{v[2]/det,-v[1]/det},{-v[1]/det,v[0]/det}},G[2][2][2]={};
     if(!(det>0&&v[0]>0&&isfinite(det)))return 3;
     for(int l=0;l<2;l++)for(int p=0;p<2;p++)for(int q=0;q<2;q++)for(int s=0;s<2;s++)
      G[l][p][q]+=.5*inv[l][s]*(z[p][q+s]+z[q][p+s]-z[s][p+q]);
     double R=zz[0][1][1]-.5*(zz[0][0][2]+zz[1][1][0]),H=v[11],theta=2*H;
     for(int p=0;p<2;p++)for(int q=0;q<2;q++){
      R+=v[p+q]*(G[p][0][1]*G[q][0][1]-G[p][0][0]*G[q][1][1]);
      theta+=inv[p][q]*v[8+p+q];
     }
     R/=det;
     double X=sq(v[4])+sq(v[5]),M=sq(v[6])+sq(v[7]);
     double W=2*k/3*(X*(9+X*(8*X-16.5))+.5*sq(v[5])+(1+.25*X)*M+.5*sq(v[7])-2);
     double F=18-66*X+48*X*X+.5*M,grad[4]={F*v[4],(1+F)*v[5],(2+.5*X)*v[6],(3+.5*X)*v[7]};
     z[0][3]+=1/r;zz[0][0][3]-=1/(r*r);
     f[11]=W-theta*H-exp(-2*v[3])/(r*r);
     for(int l=4;l<8;l++)f[l+8]=-theta*v[l+8]-grad[l-4];
     for(int p=0;p<2;p++)for(int q=0;q<2;q++){
      auto Hess=[&](int l){return zz[p][q][l]-G[0][p][q]*z[0][l]-G[1][p][q]*z[1][l];};
      double uv=z[p][3]*z[q][3],fac=inv[p][q];
      f[11]+=fac*(Hess(3)+2*uv);
      for(int l=4;l<8;l++)f[l+8]+=fac*(Hess(l)+2*z[p][3]*z[q][l]);
      if(q<p)continue;
      double x=(W-R)*v[p+q]+2*(Hess(3)+uv)-theta*v[8+p+q];
      for(int l=4;l<8;l++)x+=k*z[p][l]*z[q][l];
      for(int l=0;l<2;l++)for(int s=0;s<2;s++)x+=2*v[8+p+l]*inv[l][s]*v[8+q+s];
      f[8+p+q]=x;
     }
    }
   }
   for(int i=0;i<(m-2)*n;i++)for(int l=0;l<16;l++){
    c[i][l]+=dt*(stage==0||stage==3?1:2)/6*d[i][l];
    a[i][l]=y[i][l]+dt*(stage==2?1:.5)*d[i][l];
   }
  }
  // Sixth derivative grid filter, even/odd regularity at the origin
  for(int i=0;i<m-3;i++)for(int j=0;j<n;j++){
   int ii=i*n+j;
   for(int l=0;l<16;l++){
    double q=-40*c[ii][l];
    for(int t=1;t<=3;t++){
     double f=t==1?15:t==2?-6:1;
     int a=i-t;
     q+=f*((a<0?(l==1||l==9?-1:1)*c[(-1-a)*n+j][l]:c[a*n+j][l])+c[ii+t*n][l]+c[i*n+(j+t)%n][l]+c[i*n+(j+n-t)%n][l]);
    }
    y[ii][l]=c[ii][l]+.65*dt/(64*h)*q;
   }
  }
  for(int i=(m-3)*n;i<N;i++)y[i]=c[i];
  if((step+1)%ns==0)out.write((char*)y.data(),sizeof(V)*N);
 }
}
