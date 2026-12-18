"""Minimum restart-state qualification with exact numerical-bit comparison."""
from pathlib import Path
import numpy as np
from codec_probe import manifest,block
from codec import digest

def field(root,meta):
    data=b"".join(block(root,ref)[0] for ref in meta["chunks"])
    return np.frombuffer(data,dtype=np.dtype(meta["dtype"])).reshape(meta["shape"])

def numeric_bits(a):
    a=np.asarray(a)
    if a.dtype==np.dtype(np.longdouble) and a.dtype.itemsize==16 and np.finfo(np.longdouble).nmant==63:
        # x86 little-endian 80-bit extended value plus six padding bytes.
        return np.ascontiguousarray(a).view(np.uint8).reshape(-1,16)[:,:10].tobytes()
    return a.tobytes()

def load_original(root,ref,geometry_only=False):
    m=manifest(root,ref);state={};geo={};chemical={}
    for name,meta in m.items():
        if geometry_only and not (name.startswith("geo/") or name=="u"):continue
        arr=field(root,meta)
        if name.startswith("geo/"):
            parts=name.split("/")
            if len(parts)==3:chemical[int(parts[2])]=arr
            else:geo[parts[1]]=arr
        else:state[name]=arr
    geo["chemical"]=tuple(chemical[i] for i in sorted(chemical));state["geo"]=geo
    if "clock" in state:state["clock"]=float(state["clock"])
    return state

def minimal(state):
    # b and sea encode the independent compensation stock and the water
    # surface guess; exact spherical support follows the material displacement.
    return state|{"geo":{k:state["geo"][k] for k in ("b","sea","mass")}}

def reconstruct(state,columns):
    omega,_,_=columns.geometry(state["u"].reshape(-1,2))
    guess=state["geo"]|{"omega":omega}
    geo=columns.geometry_with_stock(state["u"].reshape(-1,2),guess)
    assert numeric_bits(geo["mass"])==numeric_bits(state["geo"]["mass"])
    return state|{"geo":geo}

def compare(original,reconstructed):
    checks={}
    for k,v in original["geo"].items():
        a=reconstructed["geo"][k]
        if k=="chemical":
            for i,(x,y) in enumerate(zip(v,a)):checks[f"chemical/{i}"]={"numeric_bits":numeric_bits(x)==numeric_bits(y),"raw_bytes":np.asarray(x).tobytes()==np.asarray(y).tobytes()}
        else:checks[k]={"numeric_bits":numeric_bits(v)==numeric_bits(a),"raw_bytes":np.asarray(v).tobytes()==np.asarray(a).tobytes()}
    return checks
