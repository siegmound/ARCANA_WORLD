static void export_atlas(const char *path,unsigned n)
{
  std::vector<Cell> cells;
  Layout l;
  initial_topology(n,cells,l);
  std::ofstream out(path);
  out<<std::setprecision(17);
  out<<l.nv<<' '<<l.np<<' '<<l.nl<<' '<<cells.size()<<'\n';
  const auto row=[&](const Row &entries)
  {
    out<<entries.size();
    for(const auto &v:entries) out<<' '<<v.first<<' '<<v.second;
    out<<'\n';
  };
  for(const auto &cell:cells)
  {
    out<<cell.patch;
    for(unsigned i=0;i<3;++i) out<<' '<<cell.lo[i]<<' '<<cell.hi[i];
    out<<'\n';
    for(const auto &r:cell.u) row(r);
    for(const auto &r:cell.p) row(r);
    for(const auto &face:cell.l) for(const auto &r:face) row(r);
  }
  if(!out) throw std::runtime_error("atlas export");
}
