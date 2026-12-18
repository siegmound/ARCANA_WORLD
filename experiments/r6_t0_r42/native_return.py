"""Load bounded, deterministic OpenMP constitutive point kernel."""
import ctypes
import os
import numpy as np
from pathlib import Path
from membrane import returned as reference

def install(path,workers):
    import membrane,secular,secular_updated
    lib=ctypes.CDLL(str(Path(path).resolve()))
    f=lib.arcana_return
    ptr=ctypes.POINTER(ctypes.c_double)
    f.argtypes=[ctypes.c_size_t,ptr,ptr,ptr,ptr,ptr,ptr,ctypes.c_int,ctypes.c_int]
    f.restype=None
    def returned(trial,compliance,cap,tangent=False):
        trial=np.ascontiguousarray(trial,dtype=np.float64)
        compliance=np.ascontiguousarray(compliance,dtype=np.float64)
        cap=np.ascontiguousarray(cap,dtype=np.float64)
        stress=np.empty_like(trial);lam=np.empty(len(trial));jac=np.empty((len(trial),3,3)) if tangent else None
        def p(a):return a.ctypes.data_as(ptr) if a is not None else None
        f(len(trial),p(trial),p(compliance),p(cap),p(stress),p(lam),p(jac),int(tangent),workers)
        return stress,lam,jac
    membrane.returned=secular.returned=secular_updated.returned=returned
    return returned
