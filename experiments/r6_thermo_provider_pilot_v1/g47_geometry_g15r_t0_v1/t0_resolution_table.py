"""Concrete decision products and gates, with no physical assignments."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]));import arcana_g47_program as p
ROOT=p.ROOTS['C']

def main():
 p.check('C');source=p.CODE.parent/'g46_constrained_gauge_v1/mantle_T0_decision_matrix.json';old=p.read(source)
 specifications=[
 ('T0-01','P1','Root/CMB/interface profile with coordinate convention, interval uncertainty, named core inventory','r_i[m], shell volume[m3], core mass[kg]','positive shell thickness; no unapproved Earth CMB; volume/mass/gravity jointly closed','PREM1981, SLB2011; original boundary choices explicit'),
 ('T0-02','P1','Versioned EOS/assemblage evaluator contract and radial closure residual report','rho[kg/m3], M[kg], g[m/s2], P[Pa], EOS parameter set and validity envelope','coupled hydrostatic/EOS/enthalpy solve; positive compressibility where law requires; total surface g closure','SLB2011; compare PREM/REM1D only as independent present-Earth benchmarks'),
 ('T0-03','P2','Full-volume enthalpy/thermal-state family conditional on P1; shallow G43 join plan','T[K], h[J/kg], phase fractions, LAB support and matching conditions','continuous or source-bound discontinuous interfaces; enthalpy/flux closure; no extrapolation of conditional shallow G43','SLB2011, DD2010; initial thermal condition is an author model choice'),
 ('T0-04','P1','Element, volatile and redox stock ledger with phase-domain source catalogue','X_i[kg/kg], H2O[kg/kg], redox convention, phase fractions[1]','sum/positivity and core-mantle elemental/volatile balance; source applicability in P,T,X; no global water inferred from one sample','ARCANA_DM_CC, SLB2011, PEARSON2014; differentiated resource-generation assumptions explicit'),
 ('T0-05','P1','Physical absolute pressure boundary and EOS pressure reference, separate from solver gauge','P_abs[Pa], reference potential/height/frame and boundary authority','hydrostatic/EOS coupling with T,X,rho; a relative traction datum never supplies absolute thermodynamic P','SLB2011; no offset selected by cancelling discrete force residual'),
 ('T0-06','P2','Rheology regime map conditional on admitted composition/phase and stress range','eta[Pa s], strain_rate[1/s], stress[Pa], power[W], grain/water regime','finite positive viscosity and nonnegative dissipation; domain checks; numerical cutoffs declared; no energy source created','HK2003 upper-mantle range only; lower-mantle/phase laws require separately bound primary sources'),
 ('T0-07','P2','Basal/internal/top heat-source ledger and boundary-choice proposal','flux[W/m2], volumetric heating[W/m3], nuclide inventory[kg], enthalpy change[J]','top loss=internal+basal minus enthalpy change in stated sign convention; choose independent thermal BC only; avoid source double count','DD2010 is Earth surface benchmark, not CMB or radiogenic stock; Deep law/energy requires distinct authority'),
 ('T0-08','P2','Initial mechanical/thermal perturbation covariance and numerical relaxation protocol','velocity[m/s], anomaly[K or J/kg], seed, spectrum, numeric relaxation clock','model stationary only if explicitly selected; actual non-null/gauge-space operator checks; no pre-existing history fabricated by spin-up','ARCANA_G46 plus author chosen model assumption; no relaxation executed'),
 ('T0-09','P3','Real SHELLS-ASPECT support/ownership and interface-work contract','traction[Pa], force[N], torque[N m], work[W], frame, pressure datum','adjoint/force/moment/work tests on real noncoincident meshes; normal physical reaction authority; resolved/OneBar ownership disjoint','ARCANA_G46 and new interface schema; common coupled frame differs from free-shell gauge'),
 ('T0-10','P3','Masked/event-aware native-state manifest and region/epoch/process query proposal','support/clock/events, hashes, engine ABI, bytes, uncertainty, convergence, anchor IDs','UNKNOWN never filled; D12 source masks preserved; immutable parent/anchor consistency; missing resolution returned explicitly; storage benchmark before long run','ARCANA_G46, D024/D025 and history schema; preserve 12 anchors, CHA-1, H0 and provisional500000000000bytes')]
 rows=[]
 for ident,pack,product,units,gate,authority in specifications:
  parent=next(x for x in old['rows'] if x['id']==ident);rows.append({'id':ident,'field':parent['field'],'pack':pack,'reviewable_product':product,'required_units':units,'admission_gate':gate,'authority_and_limit':authority,'author_choice':None,'assigned_value':None,'physical_admission':False,'source_row':parent})
 p.need({r['id'] for r in rows}=={r['id'] for r in old['rows']},'T0_DECISION_COVERAGE')
 p.write(ROOT/'T0_RESOLUTION_TABLE.json',{'source_matrix_sha256':p.sha(source),'rows':rows,'decision_order':'P1 then conditional P2; P3 contract independent; physical implicit closure remains coupled','selected_values':0,**p.SCOPE})
 lines=['# Dieci decisioni T0: prodotti e condizioni di ammissione','','Proposta concreta, non scelta fisica. Le alternative e i costi sono nei tre pacchetti. Questa tabella lega ciascuna decisione a un prodotto rivedibile e a una verifica prima di qualsiasi inizializzazione. Tutte le scelte e i valori restano null.','','| Decisione / pacchetto | Prodotto proposto | Unità/campi | Gate |','|---|---|---|---|']
 for r in rows:lines.append('| '+r['id']+' / '+r['pack']+' | '+r['reviewable_product']+' | '+r['required_units']+' | '+r['admission_gate']+' |')
 lines+=['','P1 sceglie la famiglia interna; P2 ne dipende e rimane termochimicamente accoppiato; P3 può progredire come contratto, mentre i trasferimenti fisici restano non qualificati. Nessuna decisione viene risolta da una tolleranza numerica più permissiva.']
 with (ROOT/'T0_RESOLUTION_TABLE.md').open('x') as f:f.write('\n'.join(lines)+'\n')
 print('T0_RESOLUTION_TABLE_READY',len(rows),flush=True)
if __name__=='__main__':main()
