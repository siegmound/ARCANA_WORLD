"""Small-increment GPE attribution on actual accepted R44 state."""
from pathlib import Path
import sys
import numpy as np
from run_r44 import unpack
from restart_writer import RestartWriter
from guard_audit import paths
from run_r41 import read,write,MODES,YEAR
from endpoint_projection import ProjectedCentennial

def quadrature(model,before,du,order):
    nodes,weights=np.polynomial.legendre.leggauss(order)
    mid=model.geometry(before["u"]+du/2,before["geo"])["force"].ravel()
    differences=[]
    for node,weight in zip(nodes,weights):
        fraction=(1+node)/2
        f=model.geometry(before["u"]+fraction*du,before["geo"])["force"].ravel()
        differences.append(weight/2*np.dot(f-mid,du))
    correction=float(sum(differences))
    return float(-np.dot(mid,du)-correction),float(correction),mid

def main(root,out):
    r=read(root/"result.json")
    r40,_=paths("R40_CONTINUATION","R6_T0_P1R40_CONTINUATION_20261218_NEW01","r40-continuation-fair.tar.zst")
    m=ProjectedCentennial(r40/"phase_reference",r40/"prestress_volume16")
    writer=RestartWriter(root/"archive",readonly=True);rows=[]
    for mode in MODES:
        s=unpack(writer,r["final_checkpoint"],mode)
        for years in (1.0535219374,.5267609687,.26338048435):
            du=s["v"]*years*YEAR
            # Perturb the actual trial direction by a tiny deterministic
            # relative change in the displacement magnitude.
            for scale in (1.,1.+1e-7,1.-1e-7):
                inc=du*scale;end=m.geometry(s["u"]+inc,s["geo"])
                direct=m.m.columns.energy_difference(s["geo"],end)
                q2,c2,f=quadrature(m,s,inc,2);q3,c3,_=quadrature(m,s,inc,3)
                norm=float(np.linalg.norm(f)*np.linalg.norm(inc))
                rows.append({"mode":mode,"years":years,"scale":scale,"direct_J":direct,"quadrature2_J":q2,"quadrature3_J":q3,"direct_correction_relative":float(abs(-direct-f@inc)/norm),"quadrature2_correction_relative":abs(c2)/norm,"quadrature3_correction_relative":abs(c3)/norm,"quadrature_difference_relative":abs(q2-q3)/norm,"direct_vs_quadrature_relative":abs(direct-q3)/norm,"increment_norm_m":float(np.linalg.norm(inc))})
    writer.close();write(out,{"checkpoint":r["final_checkpoint"],"rows":rows})
    print("GPE_PROBE_COMPLETE",len(rows),flush=True)

if __name__=="__main__":main(*map(Path,sys.argv[1:]))
