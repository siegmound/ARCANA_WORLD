"""Independent radius-coordinate oracle for compressible mass-coordinate shooting."""
from pathlib import Path
import json
import math
import sys

from scipy.integrate import solve_ivp

from layers import G,Layer,Provider,digest,shoot

def eos(p,T,name):
    base,slope,alpha={"core":(6900.,7e-8,1.0e-5),"mantle":(3500.,2e-8,2.0e-5),
                      "shell":(1900.,1e-8,3.0e-5)}[name]
    return base+slope*p-.03*(T-1200.),1200.,alpha

def oracle(pc,Tc,mass):
    end_r=0.
    state=(0.,pc,Tc)
    previous=0.
    radii=[]
    for name,fraction,jump,gradient in (("core",.31,0.,0.),("mantle",.67,90.,0.),("shell",.02,20.,-40.)):
        cutoff=previous+fraction
        state=(state[0],state[1],state[2]-jump)
        def deriv(r,y):
            m,P,T=y
            rho,cp,alpha=eos(P,T,name)
            dm=4*math.pi*r*r*rho
            dp=-G*m*rho/r**2 if r else 0.
            ds=dm/(3*mass*(m/mass)**(2/3)) if m>0. else 0.
            return dm,dp,alpha*T*dp/(rho*cp)+gradient*ds
        def event(r,y): return y[0]-cutoff*mass
        event.terminal=True
        event.direction=1
        path=solve_ivp(deriv,(end_r,5e6),state,events=event,method="DOP853",
                       rtol=3e-13,atol=(1e5,1e-4,1e-9),max_step=12000.)
        end_r=float(path.t[-1])
        state=path.y[:,-1]
        if not len(path.t_events[0]): raise ValueError("ORACLE_MASS")
        radii.append(end_r)
        previous=cutoff
    return radii,tuple(state[1:])

def run(output):
    directory=Path(__file__).resolve().parent
    manifest={name:digest(directory/name) for name in ("r9_manufactured.py","layers.py","contract.json")}
    domains={k:dict(P=[1e6,3e11],T=[400.,5000.]) for k in ("core","mantle","shell")}
    results=[]
    for mass,pc,Tc in ((1e23,7e10,2300.),(1.01e23,7e10,2300.),(.99e23,7e10,2300.)):
        radii,surface=oracle(pc,Tc,mass)
        samples=[]
        for n in (12,24):
            counter=[70000]
            p=Provider(eos,directory,manifest,domains,counter)
            layers=[Layer("core",.31,p),
                    Layer("mantle",.67,p,contact_resistance_m2_K_W=9.,
                          contact_flux_W_m2=10.),
                    Layer("shell",.02,p,boundary_layer_gradient=-40.,
                          contact_resistance_m2_K_W=2.,contact_flux_W_m2=10.)]
            out=shoot(layers,mass,surface,(radii[-1],pc*.97,Tc*1.01),n)
            errors={
                "interface_radii":max(abs(a["r_right"]/b-1.) for a,b in zip(out["layers"],radii,strict=True)),
                "reservoir_mass":max(abs(v["integrated_mass"]/v["target_mass"]-1.) for v in out["layers"]),
                "center_P_T":max(abs(out["central_pressure"]/pc-1.),abs(out["central_temperature"]/Tc-1.)),
                "surface_P_T":max(abs(out["surface_pressure"]/surface[0]-1.),abs(out["surface_temperature"]/surface[1]-1.)),
                "contact_P_T":max(max(abs(x["interface_pressure_jump"])/pc,abs(x["interface_temperature_error"])/Tc) for x in out["layers"]),
            }
            out.update(errors=errors,eos_calls=70000-counter[0])
            samples.append(out)
        refine=max(abs(samples[0][k]/samples[1][k]-1.) for k in ("radius","gravity","central_temperature"))
        results.append(dict(mass=mass,reference_interface_radii=radii,reference_surface=list(surface),
                            refinement=refine,passed=max(refine,*errors.values())<=1e-8,samples=samples))
    negatives={}
    for name,change in (("dependency",True),("interior_hole",False)):
        try:
            scope={k:dict(v,P_T_holes=[[2e10,4e10,800,3000]]) for k,v in domains.items()}
            lock=dict(manifest,**{"layers.py":"0"*64}) if change else manifest
            Provider(eos,directory,lock,scope,[4])(3e10,1200.,"core")
        except ValueError as e:
            negatives[name]=str(e)
    with output.open("x") as f:
        json.dump(dict(fixtures=results,negative=negatives,dependency_manifest=manifest,
                       planetary_calls=0,uncertainty_scope="manufactured +/-1% target mass"),f,indent=2,allow_nan=False)
        f.write("\n")
    if not all(x["passed"] for x in results) or len(negatives)!=2:
        raise ValueError("R9_MANUFACTURED")
if __name__=="__main__":
    run(Path(sys.argv[1]))
