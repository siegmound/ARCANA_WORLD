#include <cmath>
#include <algorithm>
#include <cstddef>

// R44 extended precision associated return; same 48 bisections.
// Each quadrature point is independent. No reduction is parallelized.
extern "C" void arcana_return_extended(std::size_t n, const long double* trial,
 const long double* compliance, const long double* cap, long double* stress,
 long double* lambda, long double* jac, int tangent, int workers) {
    constexpr long double Q[3] = {0.5, 1.5, 3.0};
    #pragma omp parallel for schedule(static) num_threads(workers) if(workers > 1)
    for (std::size_t i = 0; i < n; ++i) {
        long double t[3], m[3], y[3], a[3];
        for (int j=0;j<3;++j) {
            t[j]=trial[3*i+j]; m[j]=1.0/compliance[3*i+j];
            y[j]=t[j]; a[j]=m[j]*Q[j];
        }
        auto vm = [&](const long double* s) {
            return std::sqrt((Q[0]*s[0]*s[0]+Q[1]*s[1]*s[1])+Q[2]*s[2]*s[2]);
        };
        long double x=0.0, scale=1.0, coeff[3]={0,0,0};
        const bool active=vm(t)>cap[i];
        if (active) {
            scale=std::max({a[0],a[1],a[2]});
            for(int j=0;j<3;++j) coeff[j]=a[j]/scale;
            long double lo=0.0, hi=(vm(t)/cap[i]-1.0)/std::min({coeff[0],coeff[1],coeff[2]});
            for(int iter=0;iter<48;++iter) {
                x=(lo+hi)/2.0;
                for(int j=0;j<3;++j) y[j]=t[j]/(1.0+x*coeff[j]);
                if(vm(y)>cap[i])lo=x;else hi=x;
            }
            x=hi;
            for(int j=0;j<3;++j)y[j]=t[j]/(1.0+x*coeff[j]);
        }
        for(int j=0;j<3;++j)stress[3*i+j]=y[j];
        lambda[i]=x/scale;
        if(tangent) {
            long double* J=jac+9*i;
            if(active) {
                long double d[3],q[3],v[3];
                for(int j=0;j<3;++j) {
                    d[j]=m[j]/(1.0+x*coeff[j]);q[j]=Q[j]*y[j];v[j]=d[j]*q[j];
                }
                long double den=(v[0]*q[0]+v[1]*q[1])+v[2]*q[2];
                for(int j=0;j<3;++j)for(int k=0;k<3;++k)J[3*j+k]=-v[j]*v[k]/den;
                for(int j=0;j<3;++j)J[3*j+j]+=d[j];
            } else {
                for(int j=0;j<9;++j)J[j]=0.0;
                for(int j=0;j<3;++j)J[3*j+j]=m[j];
            }
        }
    }
}
