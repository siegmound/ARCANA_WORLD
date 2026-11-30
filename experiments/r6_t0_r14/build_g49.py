"""Make a narrowly scoped derivative of the immutable R13 PETSc runner."""
from pathlib import Path
import sys


def replace(source, expected, replacement):
    if source.count(expected) != 1:
        raise ValueError(f"R13_SOURCE_LAYOUT:{expected}")
    return source.replace(expected, replacement)


def generate(source, out):
    text = source.read_text()
    text = replace(text, "struct Block", '#include "bounded_chebyshev.hh"\n\nstruct Block')
    text = replace(text, "  }\n  ck(KSPSetUp(x.solver));", "    qualify_hierarchy(pc,levels);\n  }\n  ck(KSPSetUp(x.solver));")
    text = replace(text, "if(argc!=3)", "if(argc!=4)")
    text = replace(text,
        '  if(kind!="exact" && kind!="amg" && kind!="pressure" && kind!="rational")',
        '  const std::string stage=argv[3];\n  if(stage!="probe" && stage!="solve") throw std::runtime_error("stage");\n  if(kind!="bounded_exact" && kind!="bounded_pressure" && kind!="bounded_rational")')
    text = replace(text, "  const double start=MPI_Wtime();",
                   '  if(stage=="probe") hierarchy_prefix=dest;\n  const double start=MPI_Wtime();')
    text = replace(text, 'if(kind=="amg")', 'if(kind.rfind("bounded_",0)==0)')
    text = replace(text, '(kind=="pressure" || kind=="rational")', '(kind!="bounded_exact")')
    text = replace(text, 'if(kind=="rational")', 'if(kind=="bounded_rational")')
    text = replace(text, "std::array<double,3> probe(PC pc, Vec model)", "std::array<double,3> probe(PC pc, Vec model, unsigned sample)")
    text = replace(text, "xx[i-lo]=std::sin(i+.42); yy[i-lo]=std::cos(1.21*i+.17);",
        "xx[i-lo]=std::sin((1.+.37*sample)*i+.42); yy[i-lo]=std::cos((1.21+.19*sample)*i+.17);")
    text = replace(text, "std::max(1.,f*g)", "std::max(1.,std::max({f*g,std::abs(p),std::abs(q)}))")
    text = replace(text, "  const auto check=probe(pc,b);", """  auto check=probe(pc,b,0);
  for(unsigned sample=1;sample<8;++sample)
  {
    const auto row=probe(pc,b,sample);
    check[0]=std::max(check[0],row[0]);
    check[1]=std::max(check[1],row[1]);
    check[2]=std::min(check[2],row[2]);
  }
  ck(KSPView(k,PETSC_VIEWER_STDOUT_WORLD));""")
    text = replace(text, "  if(valid)", '  if(valid && stage=="solve")')
    out.write_text(text)


if __name__ == "__main__":
    generate(*(Path(x) for x in sys.argv[1:]))
