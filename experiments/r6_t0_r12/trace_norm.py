"""Spectral and sparse rational control of the discrete Q1 trace norm."""
import json
from pathlib import Path

import numpy as np
from scipy import sparse as sp
from scipy.linalg import eigh,cho_factor,cho_solve
from scipy.sparse.linalg import splu

from accuracy import HERE
from amr import amr
from g48_sparse import basis,quadrature

PIN=json.loads((HERE/"trace_pin.json").read_text())


def make_trace(source, export=None, *, base=4):
    mesh=amr(base)
    Lift=sp.load_npz(source/"trace_lift.npz").tocsr()
    M=sp.load_npz(source/"trace_L2_mass.npz").tocsc()
    nx=M.shape[0]
    k=0
    K=sp.csr_matrix((nx,nx))
    mass_local=K.copy()
    z,w=quadrature(PIN["quadrature_per_axis"],2)
    for c in mesh:
        for side in (0,1):
            if c.bounds[2,side]!=side: continue
            points=np.c_[z,np.full(z.shape[0],2*side-1)]
            _,J=c.map(points)
            Jt=J[:,:,:2]
            tangent=np.einsum("qai,qaj->qij",Jt,Jt)
            weights=w*np.sqrt(np.linalg.det(tangent))
            B,dB=basis(points,1)
            d=dB[:,side::2,:2]
            B=B[:,side::2]
            loc=np.einsum("qia,qab,qjb,q->ij",d,np.linalg.inv(tangent),d,weights)
            loc_m=B.T@(weights[:,None]*B)
            E=Lift[k:k+4]
            k+=4
            K+=E.T@sp.csr_matrix(loc)@E
            mass_local+=E.T@sp.csr_matrix(loc_m)@E
    if k!=Lift.shape[0]:
        raise ValueError("TRACE_FACE_OWNERSHIP")
    merror=float(np.linalg.norm((M-mass_local).data)/np.linalg.norm(M.data))
    if merror>PIN["mass_frobenius_relative_max"]:
        raise ValueError("TRACE_MASS_REFERENCE")
    s,P=eigh(K.toarray(),M.toarray())
    s+=1.
    if np.min(s)<=0:
        raise ValueError("TRACE_POSITIVE")
    # Positive Gauss-Legendre quadrature of the Stieltjes integral for sqrt(s).
    q,weights=np.polynomial.legendre.leggauss(PIN["sqrt_rational_poles"])
    theta=(q+1)*np.pi/4
    t2=np.tan(theta)**2
    coeff=weights/(2*np.cos(theta)**2)
    approximate=(s[None,:]/(s[None,:]+t2[:,None])).T@coeff
    rel=float(max(abs(approximate/np.sqrt(s)-1)))
    if rel>PIN["spectral_relative_max"]:
        raise ValueError(f"TRACE_RATIONAL_ERROR:{rel}")
    B=M@P
    H=(B/np.sqrt(s)[None,:])@B.T
    H=(H+H.T)*.5
    if export is not None:
        export(M, K, H, t2, coeff)
    F=cho_factor(H)
    exact=lambda x:cho_solve(F,x)
    Mf=splu(M)
    shifted=[splu((K+(1+q)*M).tocsc()) for q in t2]
    def rational(x):
        base=Mf.solve(x)
        return sum(a*(base-t*f.solve(x)) for a,t,f in zip(coeff,t2,shifted,strict=True))
    return exact,rational,np.diag(H).copy(),dict(spectrum=[float(s.min()),float(s.max())],dimension=nx,
        trace_mass_frobenius_relative=merror,relative_spectral_error=rel,
        approximation_poles=len(t2),SPD_factors=True,
        exact_value="inverse discrete H^-1/2 trace mass",
        local_number_of_surface_faces=k//4)
