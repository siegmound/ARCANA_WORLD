"""Audit the preserved R4 phase ordering with an independent volume integral."""
from env import Path,save
from iron import PHASES
from scipy.integrate import quad
from scipy.optimize import minimize_scalar
import sys


def audit():
    p=328.9e9
    T=5881.504440065413
    rows={}
    for label,phase in PHASES.items():
        current=phase.state(p,T)
        x=current["V"]/phase.V0
        integral,error=quad(lambda z:phase.P(z,T)*phase.V0,x,1.,epsabs=1e-7,epsrel=1e-12)
        rebuilt=phase.F(1.,T)+integral+p*current["V"]
        # Distinct Legendre minimization check of the pressure root.
        minimum=minimize_scalar(lambda z:phase.F(z,T)+p*z*phase.V0,bounds=(.4,.95),
                                method="bounded",options={"xatol":1e-12})
        rows[label]=dict(G_original_J_mol=current["G"],G_integrated_J_mol=rebuilt,
                         integral_relative=abs(rebuilt-current["G"])/max(abs(current["G"]),1),
                         quadrature_bound_J_mol=error,
                         independent_minimum_relative_G=abs(minimum.fun-current["G"])/max(abs(current["G"]),1))
    return dict(P_GPa=p/1e9,T_K=T,phases=rows,
                fcc_minus_hcp_J_mol=rows["fcc"]["G_integrated_J_mol"]-rows["hcp"]["G_integrated_J_mol"],
                high_pressure_source_workbook_reexecution=False,
                scope="differential consistency of published formulas; cannot arbitrate undocumented legacy UDFs")


if __name__=="__main__":
    save(Path(sys.argv[1]),audit())
