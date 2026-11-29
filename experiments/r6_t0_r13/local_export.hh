static void local_export(const char *path)
{
  std::vector<Cell> cells; Layout layout;
  initial_topology(4,cells,layout);
  std::ofstream out(path);
  out<<std::setprecision(17);
  for(unsigned id:{0u,70u,215u,495u})
  {
    const auto &c=cells.at(id);
    Field rhs(104);
    const auto K=local_matrix(c,&rhs);
    out<<id<<' '<<c.patch;
    for(unsigned i=0;i<3;++i) out<<' '<<c.lo[i]<<' '<<c.hi[i];
    out<<'\n';
    for(unsigned i=0;i<104;++i)
    {
      for(unsigned j=0;j<104;++j) out<<K(i,j)<<' ';
      out<<rhs[i]<<'\n';
    }
    for(double v:{.125,.5,.875})
    {
      Vec z;z[0]=v;z[1]=.25;z[2]=.625;
      const auto m=geometry(c,z);
      out<<z[0]<<' '<<z[1]<<' '<<z[2]<<' '<<determinant(m.jac);
      for(unsigned i=0;i<3;++i) for(unsigned j=0;j<3;++j) out<<' '<<m.jac[i][j];
      out<<'\n';
    }
  }
  if(!out) throw std::runtime_error("local coefficient export");
}
