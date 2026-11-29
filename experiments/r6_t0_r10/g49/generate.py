"""Create an isolated variant of the retained solver."""
from pathlib import Path
import sys

repo = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo / "experiments/r6_t0_r9/g49"))
from instrument import build, replace_once

source = repo / "experiments/r6_t0_r8/g49/solver.cc"
destination = Path(sys.argv[1])
build(source, destination, repo / "experiments/r6_t0_r9/g49/diagnostics.hh")
text = destination.read_text()
text = replace_once(text, "static int distributed", Path(__file__).with_name("reduce.hh").read_text() + "\nstatic int distributed")
text = replace_once(text, "  unsigned long long off=0;\n  for(const auto &c:cells)",
    """  unsigned long long off=0;
  const int ranks=Utilities::MPI::n_mpi_processes(comm);
  const PetscInt *boundaries;
  ck(VecGetOwnershipRanges(x,&boundaries));
  const auto owner=[&](PetscInt row){
    return std::upper_bound(boundaries,boundaries+ranks+1,row)-boundaries-1;
  };
  std::vector<std::vector<AssemblyTerm>> send(ranks);
  PetscInt cell=static_cast<PetscInt>(496)*rank/ranks;
  for(const auto &c:cells)""")
text = replace_once(text, "        ck(VecSetValue(b,a.first,a.second*rhs[j],ADD_VALUES));",
    "        send[owner(a.first)].push_back({static_cast<PetscInt>(a.first),-1,cell,static_cast<PetscInt>(j),a.second*rhs[j]});")
a = text.index("      const PetscInt i=row.first;")
z = text.index("  unsigned long long total_off", a)
text = text[:a] + """      const PetscInt i=row.first;
      for(const auto &entry:row.second)
      {
        send[owner(i)].push_back({i,entry.first,cell,0,entry.second});
        if(i<first || i>=last) ++off;
      }
    }
    ++cell;
  }
  reduce_terms(send,A,b,comm,first,last);
""" + text[z:]
a = text.index("  if(ranks!=1)\n")
z = text.index("  std::vector<Cell> cells;", a)
text = text[:a] + text[a:z].replace("  if(ranks!=1)","  if(argc==3)").replace("if(ranks!=2","if(ranks!=1 && ranks!=2") + text[z:]
destination.write_text(text)
