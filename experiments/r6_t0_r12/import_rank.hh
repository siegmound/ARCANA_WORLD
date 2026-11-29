static void import_rank_atlas(MPI_Comm comm,unsigned base,std::vector<Cell> &cells,Layout &l)
{
  const unsigned rank=Utilities::MPI::this_mpi_process(comm),ranks=Utilities::MPI::n_mpi_processes(comm);
  std::ifstream in("/atlas/atlas_rank_"+std::to_string(rank)+".txt");
  unsigned n=0;
  const unsigned total=base==2?62:496;
  if(!(in>>l.nv>>l.np>>l.nl>>n) || n!=total*(rank+1)/ranks-total*rank/ranks
     || l.nv!=(base==2?1701:12681) || l.np!=(base==2?83:566))
    throw std::runtime_error("rank-local canonical atlas");
  cells.resize(n);
  for(auto &c:cells)
  {
    in>>c.patch;
    for(unsigned a=0;a<3;++a) in>>c.lo[a]>>c.hi[a];
    for(auto &row:c.u) read_row(in,row);
    for(auto &row:c.p) read_row(in,row);
    for(unsigned side=0;side<2;++side)
      for(auto &row:c.l[side])
      {
        if((side?c.hi[2]:c.lo[2])==side)
          read_row(in,row);
        else
        {
          unsigned empty=1;
          if(!(in>>empty) || empty!=0) throw std::runtime_error("nonempty interior trace row");
        }
      }
  }
  if(!in) throw std::runtime_error("invalid rank-local atlas");
  in>>std::ws;
  if(!in.eof()) throw std::runtime_error("trailing rank-local atlas bytes");
  if(rank==0) std::cout<<"rank-local atlas, no rank zero topology bootstrap"<<std::endl;
}
