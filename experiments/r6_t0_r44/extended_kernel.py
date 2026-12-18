"""Native extended-precision return with the same R44 reference equations."""
import ctypes
from pathlib import Path
import numpy as np

def load(library,workers=8):
    if np.dtype(np.longdouble).itemsize!=ctypes.sizeof(ctypes.c_longdouble) or np.finfo(np.longdouble).nmant!=63:
        raise RuntimeError("unqualified extended-precision ABI")
    lib=ctypes.CDLL(str(Path(library).resolve()))
    f=lib.arcana_return_extended
    ptr=ctypes.POINTER(ctypes.c_longdouble)
    f.argtypes=[ctypes.c_size_t,ptr,ptr,ptr,ptr,ptr,ptr,ctypes.c_int,ctypes.c_int]
    f.restype=None
    def returned(trial,compliance,cap,tangent=False):
        trial=np.ascontiguousarray(trial,dtype=np.longdouble)
        compliance=np.ascontiguousarray(compliance,dtype=np.longdouble)
        cap=np.ascontiguousarray(cap,dtype=np.longdouble)
        stress=np.empty_like(trial);lam=np.empty(len(trial),dtype=np.longdouble)
        jac=np.empty((len(trial),3,3),dtype=np.longdouble) if tangent else None
        def p(a):return a.ctypes.data_as(ptr) if a is not None else None
        f(len(trial),p(trial),p(compliance),p(cap),p(stress),p(lam),p(jac),int(tangent),workers)
        return stress,np.asarray(lam,float),np.asarray(jac,float) if tangent else None
    return returned
