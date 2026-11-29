"""Pseudocompound LP with continuous pricing and active KKT refinement."""
from base import *
import warnings
import numpy as np
from scipy.optimize import linprog, minimize, least_squares
from thermo_provider import Pool, Rgas
from burnman.utils.chemistry import atomic_masses

class NoBudget:
    pass

def price_phase(pool,j,lam,starts):
    g=pool.groups[j]
    matrix=pool.A[:,g['slice']]
    n=matrix.shape[1]
    rt=Rgas*pool.T
    def f(x):
        value,mu=pool.phase_values(g,x)
        return value/rt-lam@(matrix@x),mu/rt-matrix.T@lam
    best=(float('inf'),None)
    for x in starts:
        trial=minimize(f,x,jac=True,method='SLSQP',bounds=[(0,1)]*n,
            constraints={'type':'eq','fun':lambda y:y.sum()-1,'jac':lambda y:np.ones(n)},
            options={'maxiter':100,'ftol':1e-12}) if n>1 else None
        y=trial.x if trial is not None else x
        if abs(y.sum()-1)>1e-10 or min(y)<0:
            continue
        val=f(y)[0]
        if val<best[0]:
            best=(val,y)
    return (j,*best)


def solve(pool, pressure, temperature, seed, evaluator=None):
    pool.set_state(pressure,temperature)
    rng = np.random.default_rng(seed)
    rt = Rgas*temperature
    columns = []
    def add(j,x,gibbs=None):
        g = pool.groups[j]
        if any(k==j and np.max(abs(z-x))<1e-11 for k,z,_,_ in columns):
            return
        assert len(columns)<CON['A']['max_columns']
        a = pool.A[:,g['slice']]@x
        columns.append((j,x,a,(pool.phase_values(g,x)[0] if gibbs is None else gibbs)/rt))
    initial = []
    for j,g in enumerate(pool.groups):
        n=len(g['allowed'])
        initial.extend((j,x) for x in np.eye(n))
        if n>1:
            initial.append((j,np.ones(n)/n))
            initial.extend((j,x) for x in rng.dirichlet(np.ones(n),16))
    if evaluator is None:
        for j,x in initial:
            add(j,x)
    else:
        payloads = [(pool.version,pressure,temperature,j,x) for j,x in initial]
        for (j,x),gibbs in zip(initial,evaluator("column",payloads),strict=True):
            add(j,x,gibbs)

    def pricing(lam):
        payloads=[]
        for j,g in enumerate(pool.groups):
            n=len(g['allowed'])
            starts=[np.ones(n)/n,*np.eye(n)]
            if n>1:
                starts.extend(rng.dirichlet(np.ones(n),2))
            payloads.append((pool.version,pressure,temperature,j,lam,starts))
        if evaluator is None:
            return [price_phase(pool,j,lam,starts) for _,_,_,j,lam,starts in payloads]
        return list(evaluator("price",payloads))

    rounds=[]
    for _ in range(CON['A']['max_rounds']):
        A=np.array([c[2] for c in columns]).T
        G=np.array([c[3] for c in columns])
        lp=linprog(G,A_eq=A,b_eq=pool.b,bounds=(0,None),method='highs',
                   options={'threads':1,'primal_feasibility_tolerance':1e-10,
                            'dual_feasibility_tolerance':1e-10})
        if not lp.success: raise ValueError(lp.message)
        prices=pricing(lp.eqlin.marginals)
        rounds.append(dict(columns=len(columns),G_RT=lp.fun,minimum_price=min(v for _,v,_ in prices)))
        if min(v for _,v,_ in prices)>=-5e-8:break
        ncols=len(columns)
        for j,v,x in prices:
            if v<-5e-8:add(j,x)
        if ncols==len(columns):break

    # Keep independently weighted occurrences of a phase for possible unmixing.
    active=[]
    for j,g in enumerate(pool.groups):
        choices=[(lp.x[k],columns[k][1]) for k in range(len(lp.x)) if columns[k][0]==j and lp.x[k]>1e-9]
        if not choices:continue
        total=sum(a for a,_ in choices)
        x=sum(a*y for a,y in choices)/total
        if max(np.linalg.norm(x-y,1) for _,y in choices)>.05:
            active.extend((j,a*y) for a,y in choices)
        else:active.append((j,total*x))
    fit_blocks=[]; amount=[]; stoich=[]
    for j,y in active:
        sel=np.where(y>1e-12)[0]
        fit_blocks.append((j,sel))
        amount.extend(y[sel])
        stoich.append(pool.A[:,pool.groups[j]['slice']][:,sel])
    Ac=np.concatenate(stoich,axis=1)
    def evaluate(z):
        off=0; values=[]; energy=0.
        for j,sel in fit_blocks:
            g=pool.groups[j]; n=np.zeros(len(g['allowed']))
            n[sel]=z[off:off+len(sel)]; off+=len(sel)
            val,mu=pool.phase_values(g,n);energy+=val/rt;values.extend(mu[sel]/rt)
        return energy,np.array(values)
    def kkt(y):
        z,lam=y[:-6],y[-6:]
        _,mu=evaluate(z)
        return np.r_[mu-Ac.T@lam,(Ac@z-pool.b)/pool.b]
    fit=least_squares(kkt,np.r_[amount,lp.eqlin.marginals],
        bounds=(np.r_[np.zeros(len(amount)),np.full(6,-np.inf)],np.inf),
        xtol=1e-13,ftol=1e-13,gtol=1e-13,max_nfev=100)
    z,lam=fit.x[:-6],fit.x[-6:]
    err=kkt(fit.x); prices=pricing(lam); value,_=evaluate(z)
    oxygen=np.array([pool.oxygen[pool.groups[j]['slice']][i] for j,sel in fit_blocks for i in sel])
    balance=max(np.max(abs(err[-6:])),abs(oxygen@z/pool.bulkO-1))
    tangent=min(v for _,v,_ in prices)
    station=np.max(abs(err[:-6]))
    phases=[]; off=0
    for j,sel in fit_blocks:
        g=pool.groups[j]
        x=z[off:off+len(sel)]
        phases.append(dict(name=g['name'],endmember_indices=sel.tolist(),amounts=x.tolist()))
        off+=len(sel)
    return dict(rounds=rounds, G_RT=value,balance=balance,stationarity=station,
                tangent=tangent,phase_prices={pool.groups[j]['name']:v for j,v,_ in prices},
                phases=phases,pass_local=balance<=1e-10 and station<=1e-6 and tangent>=-1e-6)

def run():
    version=sys.argv[1]
    rows=[]
    for p,t in CON['A']['PT']:
        states=[]
        for seed in CON['A']['seeds']:
            try:
                row=solve(Pool(version,NoBudget()),p,t,seed)
            except Exception as exc:
                row=dict(error=repr(exc),pass_local=False)
            states.append(row)
        result=dict(P=p,T=t,states=states,pass_gate=False)
        if all('G_RT' in r for r in states):
            gap=abs(states[0]['G_RT']-states[1]['G_RT'])/max(abs(states[0]['G_RT']),1.)
            def composition(state):
                values={}
                for phase in state['phases']:
                    for i,n in zip(phase['endmember_indices'],phase['amounts']):
                        k=(phase['name'],i)
                        values[k]=values.get(k,0)+n
                return values
            a,b=map(composition,states)
            dx=sum(abs(a.get(k,0)-b.get(k,0)) for k in a.keys()|b.keys())
            result.update(G_gap=gap,composition_L1=dx,
                          pass_gate=all(r['pass_local'] for r in states) and gap<=1e-8 and dx<=1e-4)
        rows.append(result)
        print(version,p,result['pass_gate'],flush=True)
    report(version+'.json',rows)

if __name__=='__main__':
    bounded()
    run()
