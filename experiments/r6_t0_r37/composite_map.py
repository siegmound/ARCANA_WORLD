"""Supplemental quartz grain-size and elastic prestress mechanism maps."""
from pathlib import Path
import math
import sys
import numpy as np
from regimes import PARENT,R36,Model,read,sha,write,quartz_rate,olivine_rates,GRAINS,R,YEAR
from viscoelastic import vm
from elastic_candidate import equivalent


def audit(work):
    packet=read(PARENT/"contract.json")
    model=Model(packet)
    raw=read(R36/"nonlinear.json")["cases"]["raw_positive_rate"]["R35_secant"]
    prestress=read(work/"elastic_diagnostic.json")["depth_stresses"]
    samples=[]
    for t,(dofs,B,area,mat,rows,gpe,eta) in model.elements.items():
        for i,row in enumerate(rows):
            if row["layer"]!=1:continue
            for source,sigma in (("R36",raw["elements"][str(t)]["depth_stress_Pa"][i]),
                                 ("elastic_prestress",equivalent(prestress[str(t)]["stress_plane_Pa"][i]))):
                for grain in GRAINS:
                    # Rutter/Brodie wet quartz grain-sensitive volume
                    # diffusion analogue, differential stress MPa, d um.
                    diffusion=.4*(sigma/1e6)*math.exp(-220000/(R*row["T_K"]))/(grain*1e6)**2
                    for water in (.1,1.,10.):
                        dislocation=quartz_rate(row,sigma,water)
                        samples.append([0 if source=="R36" else 1,t,i,grain,water,dislocation,diffusion])
    a=np.array(samples)
    np.savez_compressed(work/"quartz_mechanism_map.npz",values=a,columns=["state_index","triangle","sample","grain_m","water_proxy_multiplier","dislocation_rate_s_inverse","volume_diffusion_rate_s_inverse"])
    summary={}
    for source,name in ((0,"R36"),(1,"elastic_prestress")):
        summary[name]={}
        for grain in GRAINS:
            sub=a[(a[:,0]==source)&(a[:,3]==grain)&(a[:,4]==1)]
            positive=(sub[:,5]+sub[:,6])>0
            summary[name][str(grain)]={"dislocation_dominant":int(np.count_nonzero(positive&(sub[:,5]>=sub[:,6]))),
                "diffusion_dominant":int(np.count_nonzero(positive&(sub[:,6]>sub[:,5]))),
                "max_diffusion_s_inverse":float(sub[:,6].max()),"max_dislocation_s_inverse":float(sub[:,5].max())}
    return {"quartz":summary,"map_sha256":sha(work/"quartz_mechanism_map.npz"),
            "source":"https://research.manchester.ac.uk/en/publications/experimental-grain-size-sensitive-flow-of-hot-pressed-brazilian-q/",
            "pressure_solution":{"source":"https://doi.org/10.1029/2008jb005652",
                                 "diffusion_controlled_grain_scale":"inverse cubic in grain diameter for continuous thin-film geometry, conditional only",
                                 "reaction_controlled_grain_scale":"inverse grain length for reaction-limited geometry",
                                 "fluid_mobility":"no connected intergranular fluid films in the ratified regional candidate; no absolute rate for an unratified connected-fluid model",
                                 "status":"inactive by explicit model authority; not asserted globally"},
            "cold_plasticity":"strength checked against Coulomb cap at prestress and both endpoints, low-temperature dislocation/plastic flow not promoted to full long-term law",
            "model_scope":"mechanism maps and bounded short-time perturbation only"}


if __name__=="__main__":
    p=Path(sys.argv[1])
    write(p/"composite_map.json",audit(p))
