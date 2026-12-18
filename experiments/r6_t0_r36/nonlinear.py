"""Nonlinear depth-integrated plate-5 R36 diagnostic with retained R35 forcing."""
from collections import Counter
import math
from pathlib import Path
import sys
import time
import numpy as np
from scipy.optimize import brentq

CODE=Path(__file__).resolve().parent
sys.path.insert(0,str(CODE.parent/"r6_t0_r35"))
from initialize import (REPO,SOURCE,EULER,read,sha,write,pre_for_nodes,frames_and_cartesian,
                        tangent_log_map,triangle_B,column_hydrostatics,G,RADIUS,YEAR,R,RATE,quartz)
from native_cases import exact_inventory

DELIVERY=REPO.parent/"ARCANA_R6_T0_R35_DELIVERY_NEW01"
PARENT=DELIVERY/"fair-fresh-restore/R6_T0_P1R35_20261218_NEW01"
D=np.array([[4.,2.,0.],[2.,4.,0.],[0.,0.,1.]])
FLOOR=1e-30
LIMITS=(1e19,1e25)
STARTS=("weak","R35_secant","strong")
MODES=("R35_bounded","raw_positive_rate")
TOL=1e-10
MAX_ITER=120


def baseline():
    receipt=read(CODE.parent/"r6_t0_r35/receipt.json")
    actual=exact_inventory(PARENT)
    for k in ("files","manifest_sha256","bytes"):
        assert actual[k]==receipt["archive"][k]
    assert sha(DELIVERY/"r35-fair.tar.zst")==receipt["archive"]["archive_sha256"]
    for k,v in receipt["reports"].items():
        assert sha(PARENT/(k+".json"))==v
    assert receipt["replay"]["inherited_histories"]==44
    assert receipt["CANON_R_G_SCOPE"]=="PASS" and receipt["T0_R_D"]=="CLOSED_1_OF_8"
    return receipt


def rates(strain):
    return float(np.sqrt(max(strain@D@strain/3,0.)))


def material(rows):
    # At fixed P/T, the inverse creep law is C * (rate/RATE)^a.
    # R35 log interpolation of the quartz transition is carried verbatim.
    k=[];n=[];cap=[];dz=[]
    for row in rows:
        P,T,pore=row["P_Pa"],row["T_K"],row["pore_Pa"]
        if row["layer"]==1:
            w=float(np.clip((P-560e6)/140e6,0,1))
            f=max(pore*.5,1e6)
            a=(1-w)/3.5+w/2
            c=math.exp((1-w)*math.log(quartz(P,T,RATE,f,"low"))+w*math.log(quartz(P,T,RATE,f,"high")))
        else:
            a=1/3.5
            c=math.exp((math.log(RATE/1.1e-16)+(530000+P*14e-6)/(R*T))/3.5)
        k.append(c);n.append(a);cap.append(row["friction_differential_Pa"]);dz.append(row["dz_m"]/3)
        assert abs(c/row["creep_differential_Pa"]-1)<1e-12
    return tuple(np.asarray(v) for v in (k,n,cap,dz))


def response(mat,rate,mode):
    c,a,cap,dz=mat
    evaluation=max(rate,FLOOR)
    creep=c*(evaluation/RATE)**a
    raw=np.minimum(creep,cap)
    raw_eta=raw/(3*evaluation)
    eta=np.clip(raw_eta,*LIMITS) if mode=="R35_bounded" else raw_eta
    exponent=np.where(creep<cap,a,0.)
    exponent=np.where((eta!=raw_eta)|(rate<FLOOR),1.,exponent)
    return eta,exponent,raw,dz


class Model:
    def __init__(self,packet):
        self.packet=packet
        self.ids=packet["nodes"]
        loc={n:i for i,n in enumerate(self.ids)}
        self.n=2*len(self.ids)
        ll=np.array(packet["canonical_lat_lon"])
        self.xy=tangent_log_map(ll,ll.mean(axis=0))
        xyz,radial,_,_=frames_and_cartesian(ll,RADIUS)
        _,_,east,north=frames_and_cartesian([ll.mean(axis=0)],RADIUS)
        self.radial=radial
        self.basis=np.vstack((east,north))
        self.rigid3=np.cross(packet["euler_rad_per_year"],xyz)/YEAR
        self.rigid=(self.rigid3@self.basis.T).ravel()
        pre=pre_for_nodes(set(self.ids))
        cols=[column_hydrostatics(pre[n],h,gravity_m_s2=G,reference_elevation_m=-200000.)
              for n,h in zip(self.ids,packet["isostatic_elevation_m"])]
        self.pressure=np.array([v["hydrostatic_normal_pressure_Pa"] for v in cols])
        U=np.array([v["gpe_J_m2"] for v in cols])
        assert np.ptp(self.pressure)/np.mean(self.pressure)<1e-12
        self.elements={}
        edges=Counter();mass=np.zeros(len(loc));self.gpe=np.zeros(self.n)
        for t,nodes in packet["triangles"].items():
            ix=[loc[n] for n in nodes]
            i,j,k=ix
            edges.update(tuple(sorted(x)) for x in ((i,j),(j,k),(k,i)))
            B,area=triangle_B(self.xy[ix])
            dofs=np.array([2*n+k for n in ix for k in (0,1)])
            grad=np.array([B[0,::2]@U[ix],B[1,1::2]@U[ix]])
            force=np.tile(-area*grad/3,3)
            self.gpe[dofs]+=force
            mass[ix]+=area/3
            rows=[row for n in nodes for row in packet["columns"][str(n)]]
            eta=np.mean([packet["integrated_viscosity_Pa_s_m"][str(n)] for n in nodes])
            self.elements[int(t)]=(dofs,B,area,material(rows),rows,force,eta)
        cut={n for edge,count in edges.items() if count==1 for n in edge}
        self.fixed=np.array([2*n+k for n in sorted(cut) for k in (0,1)])
        self.free=np.setdiff1d(np.arange(self.n),self.fixed)
        self.mass=mass
        self.drag=np.repeat(mass*packet["assumptions"]["basal_eta_Pa_s"]/packet["assumptions"]["basal_thickness_m"],2)
        self.rhs=self.gpe-self.drag*self.rigid

    def initial(self,start,rhs):
        K=np.diag(self.drag)
        for dofs,B,area,mat,rows,force,eta in self.elements.values():
            if start!="R35_secant":
                eta=sum(mat[3])*LIMITS[0 if start=="weak" else 1]
            K[np.ix_(dofs,dofs)]+=area*eta*B.T@D@B
        q=np.zeros(self.n)
        q[self.free]=np.linalg.solve(K[np.ix_(self.free,self.free)],rhs[self.free])
        return q

    def assemble(self,q,mode,tangent=True):
        internal=np.zeros(self.n)
        K=np.diag(self.drag) if tangent else None
        values={}
        for t,(dofs,B,area,mat,rows,force,old_eta) in self.elements.items():
            strain=B@q[dofs]
            rate=rates(strain)
            eta,a,raw,dz=response(mat,rate,mode)
            eta_h=eta@dz
            de=D@strain
            stress=eta_h*de
            internal[dofs]+=area*B.T@stress
            if tangent:
                derivative=eta_h*D
                if rate>FLOOR:
                    derivative+=(eta*(a-1)@dz)*np.outer(de,de)/(3*rate**2)
                K[np.ix_(dofs,dofs)]+=area*B.T@derivative@B
            values[t]=(strain,rate,eta,raw,dz,stress)
        return internal,K,values

    def solve(self,mode,start,rhs=None):
        rhs=self.rhs if rhs is None else rhs
        q=self.initial(start,rhs)
        history=[]
        scale=max(np.linalg.norm(rhs[self.free]),1.)
        previous=None
        for iteration in range(MAX_ITER+1):
            internal,K,values=self.assemble(q,mode)
            reaction=internal+self.drag*q-rhs
            error=np.linalg.norm(reaction[self.free])/scale
            # Verify stress from the current strain and compare against the
            # unregularized candidate, independently of equilibrium.
            raw_change=max(float(np.max(abs(3*v[2]*v[1]-v[3])/v[3])) for v in values.values())
            viscosity_change=None if previous is None else max(float(np.max(abs(np.log(v[2]/previous[t][2])))) for t,v in values.items())
            history.append({"iteration":iteration,"mechanical_relative":float(error),
                            "raw_constitutive_max_relative":raw_change,"max_log_viscosity_change":viscosity_change,
                            "strain_rate_range_s_inverse":[min(v[1] for v in values.values()),max(v[1] for v in values.values())]})
            if error<=TOL or iteration==MAX_ITER:
                break
            df=np.linalg.solve(K[np.ix_(self.free,self.free)],-reaction[self.free])
            step=1.
            for _ in range(45):
                trial=q.copy()
                trial[self.free]+=step*df
                it,_,_=self.assemble(trial,mode,False)
                norm=np.linalg.norm((it+self.drag*trial-rhs)[self.free])/scale
                if norm<error*(1-1e-4*step) or norm<=TOL:
                    break
                step*=.5
            else:
                history[-1]["line_search_failed"]=True
                break
            history[-1]["accepted_step"]=step
            previous=values
            q=trial
        return q,history,values

    def summarize(self,q,history,values,mode):
        internal,_,_=self.assemble(q,mode,False)
        reaction=internal+self.drag*q-self.rhs
        basal=-self.drag*(q+self.rigid)
        force=self.gpe+basal+reaction
        moment=lambda f:float(np.sum(self.xy[:,0]*f.reshape(-1,2)[:,1]-self.xy[:,1]*f.reshape(-1,2)[:,0]))
        scale=max(sum(np.linalg.norm(f.reshape(-1,2),axis=1).sum() for f in (self.gpe,basal,reaction)),1.)
        dissipation=sum(float(self.elements[t][2]*v[0]@v[5]) for t,v in values.items())
        work=float(q@force-dissipation)
        workscale=max(abs(q@self.gpe)+abs(q@basal)+abs(q@reaction)+abs(dissipation),1.)
        center=np.zeros(self.n)
        records={}
        for t,v in values.items():
            dofs,B,area,mat,rows,gpe,eta=self.elements[t]
            strain,rate,eta,raw,dz,stress=v
            if t in self.packet["central_triangles"]:
                center[dofs]+=area*B.T@stress-gpe-basal[dofs]*(area/3)/np.repeat(self.mass[dofs[::2]//2],2)
            records[str(t)]={"strain":strain.tolist(),"rate_s_inverse":rate,"depth_stress_Pa":(3*rate*eta).tolist(),
                             "raw_depth_stress_Pa":raw.tolist(),"depth_viscosity_Pa_s":eta.tolist(),
                             "stress_resultant_N_m":stress.tolist(),
                             "dissipation_W":float(area*strain@stress)}
        central=sorted({self.ids.index(n) for t in self.packet["central_triangles"] for n in self.packet["triangles"][str(t)]})
        force_error=np.linalg.norm(force.reshape(-1,2).sum(axis=0))/scale
        torque_error=abs(moment(force))/(scale*np.max(np.linalg.norm(self.xy,axis=1)))
        physical_gate=history[-1]["raw_constitutive_max_relative"]<=.05
        return {"history":history,"mechanical_converged":history[-1]["mechanical_relative"]<=TOL,
                "raw_5_percent_gate":physical_gate,"force_relative":float(force_error),"torque_relative":float(torque_error),
                "work_relative":abs(work)/workscale,"dissipation_W":dissipation,
                "basal_dissipation_W":float(np.sum(self.drag*(q+self.rigid)**2)),
                "all_velocity_increment_m_s":q.reshape(-1,2).tolist(),"outer_reaction_N":reaction.reshape(-1,2).tolist(),
                "central_nodes":[self.ids[i] for i in central],"central_cut_reaction_N":center.reshape(-1,2)[central].tolist(),
                "central_velocity_increment_m_s":q.reshape(-1,2)[central].tolist(),"elements":records,
                "physical_admission":False}


def freeze(path):
    receipt=baseline()
    write(path,{"baseline":receipt["archive"],"R35_contract_sha256":sha(PARENT/"contract.json"),
                "R35_mechanical_sha256":sha(PARENT/"mechanical.json"),"R35_decision_sha256":sha(PARENT/"decision.json"),
                "solver_sha256":sha(Path(__file__)),"python_sha256":sha(Path(sys.executable).resolve()),"numpy":np.__version__,
                "scope":"authorized bounded nonlinear diagnostic; no physical evolution until physical validity passes",
                "authority":{"parent":"plate 5 4x4","selected":"isostatic_stationary","material":"R35 candidates under applicability gate"},
                "mode":list(MODES),"starts":list(STARTS),"max_iterations":MAX_ITER,"rate_floor_s_inverse":FLOOR,
                "viscosity_bounds_Pa_s":list(LIMITS),"forcing":"exact R35 selected case, outer SOURCE Euler, stationary mantle, one external GPE",
                "acceptance":{"mechanics":TOL,"force_torque_work":TOL,"constitutive":.05,"initial_guess_parity":1e-6,
                              "tangent_test":1e-6,"manufactured":1e-8},
                "budget":{"parent_cases":6,"manufactured_cases":1,"wall_s":600,"virtual_memory_GiB":16,"CPU":1},
                "physical_dt_s":None,"physical_T1":None,"physical_T2":None})


def run(contract):
    assert contract["solver_sha256"]==sha(Path(__file__))
    packet=read(PARENT/"contract.json")
    m=Model(packet)
    r35=np.array(read(PARENT/"mechanical.json")["isostatic_stationary"]["all_velocity_increment_m_s"]).ravel()
    initial=m.initial("R35_secant",m.rhs)
    parity=float(np.linalg.norm(initial-r35)/np.linalg.norm(r35))
    assert parity<1e-12
    # Analytic scalar monotonic power law with drag, independent root solver.
    c,a,b=4.,1/3.5,.7
    expected=2.
    rhs=c*expected**a+b*expected
    scalar=brentq(lambda x:c*x**a+b*x-rhs,0.,10.)
    assert abs(scalar-expected)<1e-10
    # Manufactured nodal solution of the same assembled weak form with
    # independent finite-difference Jacobian test and exact D contraction.
    target=np.zeros(m.n)
    target[m.free]=np.linspace(-2e-10,3e-10,len(m.free))
    internal,K,vs=m.assemble(target,"raw_positive_rate")
    direction=np.zeros(m.n);direction[m.free]=np.linspace(.1,1.,len(m.free))
    h=1e-16
    diff=(m.assemble(target+h*direction,"raw_positive_rate",False)[0]-
          m.assemble(target-h*direction,"raw_positive_rate",False)[0])/(2*h)+m.drag*direction
    tangent_error=float(np.linalg.norm(diff-K@direction)/np.linalg.norm(K@direction))
    assert tangent_error<1e-6
    solved,hist,_=m.solve("raw_positive_rate","R35_secant",internal+m.drag*target)
    manufactured=float(np.linalg.norm(solved-target)/np.linalg.norm(target))
    assert manufactured<1e-8 and hist[-1]["mechanical_relative"]<=TOL
    cases={}
    for mode in MODES:
        cases[mode]={}
        for start in STARTS:
            q,history,values=m.solve(mode,start)
            cases[mode][start]=m.summarize(q,history,values,mode)
        ref=np.array(cases[mode]["R35_secant"]["all_velocity_increment_m_s"])
        for v in cases[mode].values():
            v["initial_guess_parity_relative"]=float(np.linalg.norm(np.array(v["all_velocity_increment_m_s"])-ref)/np.linalg.norm(ref))
    return {"R35_linear_replay_relative":parity,"manufactured":{"scalar_root":scalar,"tangent_relative":tangent_error,
            "nodal_solution_relative":manufactured,"history":hist},"cases":cases,
            "physical_T1":None,"physical_T2":None,"physical_dt_s":None}


if __name__=="__main__":
    if sys.argv[1]=="freeze":
        freeze(Path(sys.argv[2]))
    else:
        write(Path(sys.argv[3]),run(read(Path(sys.argv[2]))))
