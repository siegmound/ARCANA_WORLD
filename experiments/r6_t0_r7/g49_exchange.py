"""Exchange topology, trial vectors and separately held oracle to the C++ kernel."""
import json
from pathlib import Path
import sys
import numpy as np

def prepare(base, oracle, dest):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "r6_t0_r6"))
    import r6env
    from amr import amr
    from g48_sparse import restrictions

    cells = amr(base)
    C, ue, _ = restrictions(cells, 2)
    Q, pe, _ = restrictions(cells, 1)
    trace = sorted({j for i, cell in enumerate(cells) for side in (0,1)
                    if cell.bounds[2,side] == side for j in Q[pe[i][side::2]].indices})
    nv = 3*C.shape[1]+3
    nq = Q.shape[1]
    nt = len(trace)
    size = nv+nq+nt+4
    tr = {j:nv+nq+i for i,j in enumerate(trace)}
    state = np.load(oracle/f"{base}_state.npy")
    if state.shape != (size,):
        raise ValueError("ORACLE_SIZE")
    with dest.open("x") as out:
        def put(values):
            print(*values, file=out)
        def rows(matrix, convert):
            for row in matrix:
                put([row.nnz, *(a for j,v in zip(row.indices,row.data,strict=True) for a in (convert(j),v))])
        put((len(cells),nv,nq,nt))
        put(state)
        for k,cell in enumerate(cells):
            put((cell.patch,*cell.bounds.ravel()))
            rows(C[ue[k]],int)
            rows(Q[pe[k]],lambda j:nv+j)
            for side in (0,1):
                if cell.bounds[2,side] == side:
                    rows(Q[pe[k][side::2]],tr.__getitem__)

def compare(base, oracle, results, dest):
    ref = {name:np.load(oracle/f"{base}_{name}.npy") for name in ("action","rhs","state")}
    array = np.loadtxt(results)
    if array.shape not in ((len(ref["rhs"]),3), (len(ref["rhs"]),4)):
        raise ValueError("NATIVE_OUTPUT_SHAPE")
    norm = lambda x,y:float(np.linalg.norm(x-y)/max(1.,np.linalg.norm(y)))
    metrics=dict(action=norm(array[:,0],ref["action"]),rhs=norm(array[:,1],ref["rhs"]),
                 augmented_residual=norm(array[:,2],ref["rhs"]))
    if array.shape[1]==4:
        metrics["original_residual"]=norm(array[:-4,3],ref["rhs"][:-4])
        audit=np.loadtxt(results.with_name(results.name+".audit"))
        dg=json.loads((oracle/f"{base}.json").read_text())["DG_residual"]
        force,moment,work,net_force,dg_native,volume,inner,outer=audit
        metrics.update(force=force,moment=moment,work=work,net_force=net_force,
                       DG_difference=abs(dg-dg_native),volume=volume,inner_area=inner,outer_area=outer)
    with dest.open("x") as f:
        json.dump(dict(metrics=metrics,numerical_kernel_pass=max(metrics.values())<=1e-10,
                       native_solver=False,native_topology=False,
                       rank_expansion_allowed=False),f,indent=2)
        f.write("\n")

if __name__=="__main__":
    mode, base, oracle, *paths = sys.argv[1:]
    {"prepare":prepare,"compare":compare}[mode](int(base),Path(oracle),*(Path(p) for p in paths))
