
import numpy as np
import pytest

from quadrature import amr, geometry, integrate, rule
from terrain_slice import PIN
from exchange import remap
from vector_gamg import constrained_modes


def test_analytic_geometry_matches_governed_atlas():
    x,_=rule(5,3)
    for c in amr(2)[::10]:
        X,J=geometry(c,x)
        oracle,oracle_j=c.map(x)
        np.testing.assert_allclose(X,oracle,rtol=1e-14,atol=1e-15)
        np.testing.assert_allclose(J,oracle_j,rtol=1e-14,atol=1e-15)


def test_independent_quadrature_and_exact_rigid_kernel():
    c=amr(2)[0]
    A,M,B,pressure,rhs,_,jac=integrate((c,16,None))
    assert jac>0 and A.shape==(84,84)
    np.testing.assert_allclose(A,A.T,atol=4e-16)
    assert np.linalg.norm(A[-3:])==0 and np.linalg.norm(B[:,-3:])==0
    assert np.linalg.eigvalsh(pressure).min()>0 and np.isfinite(rhs).all()
    for dim in (2,3):
        _,w=rule(16,dim)
        assert sum(w)==pytest.approx(2**dim)


def test_vector_modes_are_orthonormal(tmp_path):
    fname=tmp_path/"modes.txt"
    constrained_modes(fname,6)
    x=np.loadtxt(fname)
    np.testing.assert_allclose(x.T@x,np.eye(6),atol=1e-12)


def test_static_exchange_does_not_invent_area():
    assert PIN["epoch"]=="static_T0_candidate"
    fixture=remap([2.,1.],[3.],[[2.,1.]],[8.,None],"intensive",["KNOWN","UNKNOWN"])
    assert fixture["values"]==[None] and fixture["known_integrals"]==[16.]
