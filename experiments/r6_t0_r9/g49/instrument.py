"""Generate a private instrumented copy from the sealed R8 solver."""
from pathlib import Path
import sys

def replace_once(s,a,b):
    if s.count(a)!=1:
        raise ValueError(a)
    return s.replace(a,b)

def build(source,dest,header,wider=False):
    s=source.read_text()
    swap=lambda a,b: replace_once(s,a,b)
    s=swap("static int distributed",header.read_text()+"\nstatic int distributed")
    s=swap("  const auto assembled=std::chrono::steady_clock::now();",
           "  export_operator(A,b,output,comm);\n  const auto assembled=std::chrono::steady_clock::now();")
    s=swap("  const auto solved=std::chrono::steady_clock::now();",
           "  const auto solved=std::chrono::steady_clock::now();\n  const double pss=aggregate_pss(comm);")
    s=swap('<<" iterations "<<iterations<<" reason "<<reason<<std::endl;',
           '<<" iterations "<<iterations<<" reason "<<reason<<" aggregate_PSS_KiB "<<pss<<std::endl;')
    s=swap("  lu.vmult(state,b);","  lu.vmult(state,b);\n  common_matrix(A,b,state,argv[2]);")
    s=swap("  if(argc!=3 && argc!=4)", "  ck(PetscLogDefaultBegin());\n  if(argc!=3 && argc!=4)")
    s=swap("    return distributed(n,argv[2],MPI_COMM_WORLD,blocks,refine);",
           '''    const int result=distributed(n,argv[2],MPI_COMM_WORLD,blocks,refine);
    PetscViewer log;
    ck(PetscViewerASCIIOpen(MPI_COMM_WORLD,(std::string(argv[2])+".mpi").c_str(),&log));
    ck(PetscLogView(log));ck(PetscViewerDestroy(&log));
    return result;''')
    if wider:
        s=swap("  std::vector<double> strain(Q*N);","  std::vector<double> strain(Q*N);\n  std::array<long double,104> load_wide{};")
        s=swap("(*local_rhs)[3*i+a]+=w*b.u[i]*f[a];","load_wide[3*i+a]+=static_cast<long double>(w)*b.u[i]*f[a];")
        s=swap("(*local_rhs)[81+a]+=w*(cross(axis(a),m.x)*f);","load_wide[81+a]+=static_cast<long double>(w)*(cross(axis(a),m.x)*f);")
        s=swap("  return A;","  if(local_rhs) for(unsigned i=0;i<104;++i) (*local_rhs)[i]=load_wide[i];\n  return A;")
    dest.write_text(s)

if __name__=="__main__":
    build(*(Path(x) for x in sys.argv[1:4]),wider=len(sys.argv)>4 and sys.argv[4]=="wide")
