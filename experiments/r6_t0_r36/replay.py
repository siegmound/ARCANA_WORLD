"""Independent observation during a deterministic numerical replay (no physical evolution)."""
from pathlib import Path
import sys
import numpy as np
from nonlinear import Model,read,sha,write,run
from adjudicate import raw_law,strain_tensor


def replay(contract,expected):
    original_solve=Model.solve
    original_assemble=Model.assemble
    observations=[]
    current=None

    def observe(self,q,mode,tangent=True):
        result=original_assemble(self,q,mode,tangent)
        if current is None or not tangent:
            return result
        internal,_,values=result
        rows=[]
        positive=0
        zero=0
        for t,(dofs,B,area,mat,samples,gpe,eta) in self.elements.items():
            strain=B@q[dofs]
            E=strain_tensor(strain)
            eq=float(np.sqrt(2*np.sum(E*E)/3))
            actual_eta=values[t][2]
            if eq==0:
                zero+=len(samples)
                continue
            for sample,viscosity in zip(samples,actual_eta,strict=True):
                raw,_,_=raw_law(sample,eq)
                stress=2*viscosity*E
                sigma=float(np.sqrt(1.5*np.sum(stress*stress)))
                rows.append(abs(raw-sigma)/raw)
                positive+=1
        rhs=current["rhs"]
        mechanical=float(np.linalg.norm((internal+self.drag*q-rhs)[self.free])/max(np.linalg.norm(rhs[self.free]),1.))
        current["iterations"].append({"mechanical_relative":mechanical,"positive_samples":positive,"zero_samples":zero,
                                     "raw_constitutive_max_positive_relative":max(rows,default=0.)})
        return result

    def solve(self,mode,start,rhs=None):
        nonlocal current
        record={"mode":mode,"start":start,"manufactured":rhs is not None,"rhs":self.rhs if rhs is None else rhs,"iterations":[]}
        current=record
        try:
            result=original_solve(self,mode,start,rhs)
        finally:
            current=None
        record.pop("rhs")
        assert len(record["iterations"])==len(result[1])
        observations.append(record)
        return result

    Model.solve=solve
    Model.assemble=observe
    try:
        actual=run(contract)
    finally:
        Model.solve=original_solve
        Model.assemble=original_assemble
    assert actual==expected
    return {"exact_numerical_replay":True,"observations":observations,
            "scope":"independent positive-rate tensor stress and mechanical residual recorded per Newton iteration; original legacy floor metric retained"}


if __name__=="__main__":
    work=Path(sys.argv[1])
    contract=read(work/"contract.json")
    budget=read(work/"replay_contract.json")
    assert budget["solver_sha256"]==contract["solver_sha256"] and budget["observer_sha256"]==sha(Path(__file__))
    assert budget["original_nonlinear_sha256"]==sha(work/"nonlinear.json")
    write(Path(sys.argv[2]),replay(contract,read(work/"nonlinear.json")))
