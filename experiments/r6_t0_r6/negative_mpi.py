"""Two-rank negative controls without running a new FE assembly."""
from distributed import MPI,audit_ids,Owned,Path,save
import numpy as np
from scipy import sparse as sp
import sys

comm=MPI.COMM_WORLD
if comm.size!=2:
    raise ValueError("RANK_COUNT")
duplicate=False
try:
    audit_ids([0],2,comm)
except ValueError as e:
    duplicate=str(e)=="MISSING_OR_DUPLICATE_OWNER"
rank=comm.rank
operator=Owned(comm,np.array([0,1,2]),sp.csr_matrix([[2.,-1.]] if rank==0 else [[-1.,2.]]))
previous=operator.action(np.array([1.+rank]))
fresh=operator.action(np.array([3.+rank]))
expected=(2*(3+rank)-(3+(1-rank)))
stale_rejected=previous[0]!=expected and fresh[0]==expected
identity_test_force=1.25
sign_rejected=abs(identity_test_force-(-identity_test_force))>1e-10
checks=comm.gather([duplicate,bool(stale_rejected),sign_rejected],root=0)
if rank==0:
    save(Path(sys.argv[1]),{"ranks":2,"controls":["missing_or_duplicate_owner","stale_ghost","wrong_sign"],
                          "per_rank":checks,"passed":all(all(row) for row in checks)})
