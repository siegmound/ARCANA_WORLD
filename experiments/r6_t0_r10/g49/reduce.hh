// Owner-side assembly. Cell-local contraction is independent of MPI partitioning.
struct AssemblyTerm
{
  PetscInt row,column,cell,local;
  double value;
  auto key() const { return std::tie(row,column,cell,local); }
};

static void reduce_terms(std::vector<std::vector<AssemblyTerm>> &send,
                         PetscMatrix A,PetscVector b,MPI_Comm comm,PetscInt first,PetscInt last)
{
  const int ranks=send.size();
  std::vector<int> counts(ranks),received(ranks),starts(ranks),offsets(ranks);
  std::vector<AssemblyTerm> outgoing;
  unsigned long long remote_bytes=0;
  const int rank=Utilities::MPI::this_mpi_process(comm);
  for(int i=0;i<ranks;++i)
  {
    starts[i]=outgoing.size();
    counts[i]=send[i].size();
    if(i!=rank) remote_bytes+=counts[i]*sizeof(AssemblyTerm);
    outgoing.insert(outgoing.end(),send[i].begin(),send[i].end());
    std::vector<AssemblyTerm>().swap(send[i]);
  }
  MPI_Alltoall(counts.data(),1,MPI_INT,received.data(),1,MPI_INT,comm);
  std::partial_sum(received.begin(),received.end()-1,offsets.begin()+1);
  std::vector<AssemblyTerm> incoming(offsets.back()+received.back());
  MPI_Datatype type;
  MPI_Type_contiguous(sizeof(AssemblyTerm),MPI_BYTE,&type);
  MPI_Type_commit(&type);
  MPI_Alltoallv(outgoing.data(),counts.data(),starts.data(),type,
                incoming.data(),received.data(),offsets.data(),type,comm);
  MPI_Type_free(&type);
  std::sort(incoming.begin(),incoming.end(),[](const auto &a,const auto &z){return a.key()<z.key();});
  std::vector<PetscInt> rows(last-first+1),columns;
  std::vector<PetscScalar> values;
  double differences[2]{}, global[2]{};
  for(std::size_t j=0;j<incoming.size();)
  {
    const auto entry=incoming[j];
    if(entry.row<first || entry.row>=last) throw std::runtime_error("assembly owner");
    double sum=0., compensated=0., correction=0.;
    long double wide=0.;
    do
    {
      const auto &v=incoming[j];
      if(j && v.key()==incoming[j-1].key()) throw std::runtime_error("duplicate assembly key");
      sum+=v.value;
      wide+=v.value;
      const double adjusted=v.value-correction;
      const double next=compensated+adjusted;
      correction=(next-compensated)-adjusted;
      compensated=next;
      ++j;
    } while(j<incoming.size() && incoming[j].row==entry.row && incoming[j].column==entry.column);
    if(entry.column<0)
    {
      ck(VecSetValue(b,entry.row,sum,INSERT_VALUES));
      differences[0]=std::max(differences[0],std::abs(sum-compensated));
      differences[1]=std::max(differences[1],std::abs(sum-static_cast<double>(wide)));
    }
    else
    {
      ++rows[entry.row-first+1];
      columns.push_back(entry.column);
      values.push_back(sum);
    }
  }
  std::partial_sum(rows.begin(),rows.end(),rows.begin());
  if(ranks==1) ck(MatSeqAIJSetPreallocationCSR(A,rows.data(),columns.data(),values.data()));
  else ck(MatMPIAIJSetPreallocationCSR(A,rows.data(),columns.data(),values.data()));
  MPI_Reduce(differences,global,2,MPI_DOUBLE,MPI_MAX,0,comm);
  unsigned long long total=0;
  MPI_Reduce(&remote_bytes,&total,1,MPI_UNSIGNED_LONG_LONG,MPI_SUM,0,comm);
  if(rank==0)
    std::cout<<"owner exchange_bytes "<<total<<" rhs_max_kahan "<<global[0]<<" rhs_max_wide "<<global[1]<<std::endl;
}
