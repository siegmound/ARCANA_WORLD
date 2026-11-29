"""Source-defined hot binary mixing slice, with phase equilibrium admission gate."""
from base import *
import math

CORE=json.loads((CODE/'core_addendum.json').read_text())

def mixing(phase,p,t,x):
    """Return ideal+excess mixing Gibbs in J/mol of atoms, at the source slice."""
    if p!=323e9 or t!=6000 or not 0<=x<.5:raise ValueError('SOURCE_DOMAIN')
    coeff=CORE['parameters_meV_atom'][phase]
    enthalpy=x*(1-x)*sum(v*(1-2*x)**int(k) for k,v in coeff.items())*96.48533212
    ideal=8.31446261815324*t*(x*math.log(x)+(1-x)*math.log1p(-x)) if x else 0.
    return {'Hmix_J_mol':enthalpy,'Gmix_J_mol':enthalpy+ideal,'G_absolute':None}

def equilibrium():
    raise ValueError('COMMON_NUMERICAL_SOLID_LIQUID_GIBBS_REFERENCE_MISSING')

def inventory():
    stock=json.loads((parent('P1R2_COMPLETE')/'INVENTORY_COMPARISON.json').read_text())
    fixed=[r for r in stock['fixed_planet_inventory'] if r['alternative']=='REFERENCE_METAL_CONTROL']
    assert len(fixed)==3
    for r in fixed:
        assert r['element_balance_error']<=1e-10
    return fixed

if __name__=='__main__':
    mFe,mNi=55.845,58.6934
    x=(.05/mNi)/(.05/mNi+.95/mFe)
    results={phase:mixing(phase,323e9,6000,x) for phase in CORE['parameters_meV_atom']}
    try:equilibrium()
    except ValueError as e:gate=str(e)
    report('A_core.json',dict(P=323e9,T=6000,x_Ni=x,phases=results,gate=gate,
           fixed_global_inventory=inventory(),partition_equilibrium_qualified=False,radial_calls=0))
