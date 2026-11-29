#include <cuda_runtime.h>
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

using Clock = std::chrono::steady_clock;
void check(cudaError_t status) {
    if (status != cudaSuccess) {
        std::cerr << cudaGetErrorString(status) << '\n';
        std::exit(2);
    }
}
double since(Clock::time_point mark) {
    return std::chrono::duration<double,std::milli>(Clock::now()-mark).count();
}

template<class T>
__host__ __device__ T power(T x,T y) { return pow(x,y); }
template<>
__host__ __device__ float power(float x,float y) { return powf(x,y); }

template<class T>
__host__ __device__ T homogeneous(T x, int kind) {
    if (kind==0) {
        T eta=power(T(1)/x,T(2)/T(3));
        return T(192e9)*eta*eta*sqrt(eta)*(eta-1)*(1+T(.15)*(eta-1));
    }
    if (x==0) return 0;
    T y=1-2*x;
    T enthalpy=x*(1-x)*(T(290.786)-T(69.952)*y*y-T(169.793)*y*y*y*y)*T(96.48533212);
    return enthalpy+T(8.31446261815324*6000)*(x*log(x)+(1-x)*log1p(-x));
}

template<class In,class Acc>
__host__ __device__ void row(const In* input, Acc* res, int kind) {
    if (kind<2) {
        res[0]=homogeneous(Acc(input[0]),kind);
        return;
    }
    Acc left=0,right=0;
    for (int q=0;q<64;++q) {
        Acc w=input[2*q], x=input[2*q+1];
        left+=w*(1-x);
        right+=w*x;
    }
    res[0]=left;
    res[1]=right;
}

template<class In,class Acc>
__global__ void evaluate(const In* input, Acc* output, int n, int kind) {
    int i=blockDim.x*blockIdx.x+threadIdx.x;
    if (i<n) row(input+i*(kind==2?128:1),output+i*(kind==2?2:1),kind);
}

template<class In,class Acc>
void bench(const char* mode,int n,int kind) {
    size_t width=kind==2?128:1, nw=kind==2?2:1;
    std::vector<double> raw(n*width), reference(n*nw);
    std::vector<In> input(n*width);
    std::vector<Acc> output(n*nw);
    for (int i=0;i<n;++i) {
        double x=double(i%1013)/1013;
        if (kind<2) raw[i]=kind==0?.72+.28*x:.49*x;
        else for (int j=0;j<64;++j) {
            raw[i*width+2*j]=(1+.1*x)/64.;
            raw[i*width+2*j+1]=double((i+j)%113)/113.;
        }
    }
    std::copy(raw.begin(),raw.end(),input.begin());
    double cpu=0;
    for (int rep=0;rep<5;++rep) {
        auto t=Clock::now();
        for (int i=0;i<n;++i) row(raw.data()+width*i,reference.data()+nw*i,kind);
        cpu+=since(t)/5;
    }
    In* device_input;
    Acc* device_output;
    size_t inbound=input.size()*sizeof(In), outbound=output.size()*sizeof(Acc);
    auto start=Clock::now();
    check(cudaMalloc(&device_input,inbound));
    check(cudaMalloc(&device_output,outbound));
    double allocation=since(start);
    cudaEvent_t begin,end;
    check(cudaEventCreate(&begin));
    check(cudaEventCreate(&end));
    double h2d=0,kernel=0,d2h=0,e2e=0,first=0;
    for (int rep=0;rep<6;++rep) {
        auto t=Clock::now(), transfer=t;
        check(cudaMemcpy(device_input,input.data(),inbound,cudaMemcpyHostToDevice));
        double h=since(transfer);
        check(cudaEventRecord(begin));
        evaluate<<<(n+127)/128,128>>>(device_input,device_output,n,kind);
        check(cudaGetLastError());
        check(cudaEventRecord(end));
        check(cudaEventSynchronize(end));
        float device_time;
        check(cudaEventElapsedTime(&device_time,begin,end));
        transfer=Clock::now();
        check(cudaMemcpy(output.data(),device_output,outbound,cudaMemcpyDeviceToHost));
        double d=since(transfer), total=since(t);
        if (!rep) first=total;
        else {
            h2d+=h/5;
            kernel+=device_time/5;
            d2h+=d/5;
            e2e+=total/5;
        }
    }
    double max_error=0,max_conservation=0,scale=1;
    for (double v:reference) scale=std::max(scale,std::abs(v));
    for (size_t i=0;i<output.size();++i) max_error=std::max(max_error,std::abs(output[i]-reference[i])/scale);
    if (kind==2) for (int i=0;i<n;++i)
        max_conservation=std::max(max_conservation,std::abs(double(output[2*i])+output[2*i+1]-(1+.1*double(i%1013)/1013)));
    std::cout<<mode<<','<<kind<<','<<n<<','<<cpu<<','<<allocation<<','<<first<<','<<h2d<<','<<kernel<<','<<d2h<<','<<e2e<<','<<inbound+outbound<<','<<max_error<<','<<max_conservation<<','<<cpu/e2e<<'\n';
    check(cudaEventDestroy(begin));
    check(cudaEventDestroy(end));
    check(cudaFree(device_input));
    check(cudaFree(device_output));
}

int main() {
    auto context=Clock::now();
    check(cudaSetDevice(0));
    check(cudaFree(nullptr));
    std::cerr << "context_ms=" << since(context) << '\n';
    std::cout << std::setprecision(12)
              << "precision,kernel,count,cpu_ms,allocation_ms,first_e2e_ms,h2d_ms,kernel_ms,d2h_ms,e2e_ms,vram_bytes,normalized_max_error,conservation_max,speedup\n";
    for (int kind=0;kind<3;++kind) for (int size:{4096,262144,1048576}) {
        if (kind==2 && size>65536) size=65536;
        bench<double,double>("FP64",size,kind);
        bench<float,float>("FP32",size,kind);
        bench<float,double>("mixed",size,kind);
        if (kind==2 && size==65536) break;
    }
}
