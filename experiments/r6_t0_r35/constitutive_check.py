"""Reevaluate the effective law at observed central rates; retain extrapolation flags."""
from pathlib import Path
import math
import sys
import numpy as np
from initialize import read,write,quartz,R,RATE


def audit(work):
    packet=read(work/"contract.json")
    results=read(work/"mechanical.json")
    witnesses=[]
    for name,row in results.items():
        strain=np.array(row["central_engineering_strain_s_inverse"])
        x,y,g=strain.T
        rates=np.sqrt(2/3*(x*x+y*y+(x+y)**2+g*g/2))
        rate=float(max(rates))
        ratios=[]
        for item in next(iter(packet["columns"].values())):
            P,T,pore=item["P_Pa"],item["T_K"],item["pore_Pa"]
            if item["layer"]==1:
                f=max(pore*.5,1e6)
                w=np.clip((P-560e6)/140e6,0,1)
                creep=math.exp((1-w)*math.log(quartz(P,T,rate,f,"low"))+w*math.log(quartz(P,T,rate,f,"high")))
            else:
                creep=math.exp((math.log(rate/1.1e-16)+(530000+P*14e-6)/(R*T))/3.5)
            actual=min(creep,item["friction_differential_Pa"])
            stress=3*item["eta_Pa_s"]*rate
            ratios.append(stress/max(actual,1e-300))
        witnesses.append({"case":name,"maximum_central_rate_s_inverse":rate,
                          "linearized_to_candidate_nonlinear_stress_ratio":[min(ratios),max(ratios)],
                          "complete_law_match":bool(max(abs(np.array(ratios)-1))<=.05)})
    samples=[]
    for s in next(iter(packet["columns"].values())):
        if s["layer"]!=1: continue
        P,T,pore=s["P_Pa"],s["T_K"],s["pore_Pa"]
        if 500e6<=P<=770e6:
            # Marginal extrema of published parameter intervals, not a
            # posterior confidence interval; covariances unknown.
            branches={}
            for name,A,Q,n,da,dq,dn in (("low",-9.30,118000,3.5,.66,5000,.2),("high",-7.90,77000,2.,.34,8000,.1)):
                values=[1e6*math.exp((math.log(RATE)-a*math.log(10)-r*math.log(max(.5*pore,1e6)/1e6)+(q+P*v)/(R*T))/nn)
                        for a in (A-da,A+da) for q in (Q-dq,Q+dq) for nn in (n-dn,n+dn)
                        for r in (.36,.62) for v in (.14e-6,5.04e-6)]
                branches[name]=[min(values),max(values)]
            samples.append({"depth_m":s["depth_m"],"P_Pa":P,"T_K":T,"branch_stress_at_reference_rate_Pa":branches,
                            "applicability":"560–700 MPa uncalibrated transition; high-P natural-rate extrapolation unqualified"})
    return {"case_checks":witnesses,"quartz_transition":samples,"phase_assignment":"unqualified",
            "diabase":"independent dry aggregate comparison; no supported full PRE P–T–rate window; excluded from assigned effective model",
            "verdict":"BLOCKED_COMPLETE_CONSTITUTIVE_FIT_AND_PHASES","physical_dt_s":None}


if __name__=="__main__":
    write(Path(sys.argv[2]),audit(Path(sys.argv[1])))
