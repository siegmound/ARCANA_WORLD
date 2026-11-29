"""Compare multiplier norms on the same physical operators."""
from base import *
bounded()
import numpy as np
from scipy.linalg import block_diag, solve_triangular
from scipy.special import sph_harm_y
from g48_operator import assemble, analyze, quadrature
from g48_geometry import mesh, Cell, constraints, basis, AXES

def fraction(x,w,T,M,L):
    r=np.linalg.norm(x,axis=1)
    dual=np.zeros_like(M)
    captured=np.zeros_like(M)
    for radius in [1.,2.]:
        take=np.isclose(r,radius)
        xx=x[take]/radius
        theta=np.arccos(np.clip(xx[:,2],-1,1))
        phi=np.arctan2(xx[:,1],xx[:,0])
        W=w[take,None]*T[take]/radius
        mass=T[take].T@(w[take,None]*T[take])
        local=np.zeros_like(M)
        for l in range(L+1):
            m=np.arange(-l,l+1)[:,None]
            Y=sph_harm_y(l,m,theta[None,:],phi[None,:])
            coeff=Y.conj()@W
            gram=(coeff.conj().T@coeff).real
            local+=gram
            dual+=gram*(1+l*(l+1)/radius**2)**(-.5)
        captured+=local
        dual+=(mass-local)*(1+(L+1)*(L+2)/radius**2)**(-.5)
    return dual, np.linalg.norm(M-captured)/np.linalg.norm(M)

def metric(A,M,B,D,Mp,Ml):
    J=np.linalg.cholesky(block_diag(Mp,Ml))
    V=np.linalg.cholesky(A+M)
    C=solve_triangular(J,np.vstack([B,D]),lower=True)
    C=solve_triangular(V,C.T,lower=True).T
    U,S,_=np.linalg.svd(C,full_matrices=False)
    valid=np.flatnonzero(S>1e-10*S[0])
    j=valid[-1]
    mode=solve_triangular(J.T,U[:,j])
    p,lam=mode[:len(B)],mode[len(B):]
    return {'beta':S[j],'nullity':len(S)-len(valid),'spectrum':S.tolist(),
            'pressure_norm2':p@Mp@p,'multiplier_norm2':lam@Ml@lam,
            'mode':mode.tolist(),'most_active_faces':np.argsort(np.linalg.norm(lam.reshape(-1,4),axis=1))[-5:].tolist() if len(lam)%4==0 else None}

def manufactured(data,cells):
    C,maps,_,_=constraints(cells,2)
    z,w=quadrature(12)
    N,_=basis(z,2)
    u=data['state'][:len(data['A'])]
    nodal=u[:-3].reshape(-1,3)
    gauge_z,gauge_w=np.polynomial.legendre.leggauss(48)
    r=1.5+.5*gauge_z
    offset=np.sum(gauge_w*r**4*np.cos(np.pi*(r-1)))/np.sum(gauge_w*r**4)
    err=norm=0.
    for i,c in enumerate(cells):
        X,J=c.map(z);rad=np.linalg.norm(X,axis=1)
        weight=w*np.linalg.det(J)
        numerical=N@C[maps[i]]@nodal+np.cross(u[-3:],X)
        exact=(np.cos(np.pi*(rad-1))-offset)[:,None]*np.cross(AXES[2],X)
        err+=weight@np.sum((numerical-exact)**2,axis=1)
        norm+=weight@np.sum(exact**2,axis=1)
    return np.sqrt(err/norm)

def review(data,cells):
    A,M,B,D,Mp,Ml=[data[k] for k in ['A','M','B','D','Mp','Ml']]
    lam=data['state'][len(A)+len(B):]
    results={'L2':metric(A,M,B,D,Mp,Ml),'velocity_L2_relative':manufactured(data,cells),
             'reaction_L2_absolute':np.sqrt(lam@Ml@lam)}
    for L in [8,16]:
        fractional,tail=fraction(data['XX'],data['wf'],data['T'],Ml,L)
        results[f'Hminus_{L}']=metric(A,M,B,D,Mp,fractional)
        results[f'Hminus_{L}'].update(tail_mass_relative=tail,reaction_absolute=np.sqrt(lam@fractional@lam))
    return results

if __name__=='__main__':
    old=parent('S0_S1')
    rows=[]
    for i,n in enumerate([6,6,13,13,20,20],1):
        path=old/'attempt01'/f'operator_{i:02}.npz'
        inventory=json.loads((old/'MANIFEST.json').read_text())['files']
        assert sha(path)==inventory[str(path.relative_to(old))]
        with np.load(path) as d:
            rows.append(dict(cells=n,operator=i,**review(d,mesh(n))))
        print('reused',i,flush=True)
    report('B_reused.json',rows)
    cells=[c for j in range(6) for c in Cell(j).children()]
    data=assemble(cells,16)
    row,state=analyze(data)
    keys=['A','M','B','D','Mp','Ml','K','C','Cp','H','T','wf','XX','nn','F']
    np.savez_compressed(ROOT/'B_uniform48.npz',**{k:data[k] for k in keys},
                        state=np.array([]) if state is None else state)
    report('B_uniform48_gate.json',row)
    if state is not None:
        data['state']=state
        report('B_uniform48.json',review(data,cells))
