"""Reversible raw, temporal XOR, byte-shuffle and bit-shuffle codecs."""
import ctypes
import hashlib
import numpy as np
from chunks import lib,decompress

def digest(data):
    return hashlib.sha256(data).hexdigest()

def compress(data,level=1):
    buf=ctypes.create_string_buffer(lib.ZSTD_compressBound(len(data)))
    n=lib.ZSTD_compress(buf,len(buf),data,len(data),level)
    if lib.ZSTD_isError(n):raise ValueError("zstd compress")
    return buf.raw[:n]

def xor(a,b):
    if len(a)!=len(b):raise ValueError("incompatible delta")
    return np.bitwise_xor(np.frombuffer(a,dtype=np.uint8),np.frombuffer(b,dtype=np.uint8)).tobytes()

def transform(raw,width,kind,parent=None):
    if kind.startswith("xor"):
        if parent is None:raise ValueError("delta parent required")
        raw=xor(raw,parent)
    if kind.endswith("bitshuffle"):
        a=np.frombuffer(raw,dtype=np.uint8).reshape(-1,width)
        return np.packbits(np.unpackbits(a,axis=1).T.ravel()).tobytes()
    if kind.endswith("shuffle"):
        return np.frombuffer(raw,dtype=np.uint8).reshape(-1,width).T.copy().tobytes()
    return raw

def inverse(encoded,width,kind,parent=None):
    if kind.endswith("bitshuffle"):
        a=np.unpackbits(np.frombuffer(encoded,dtype=np.uint8)).reshape(width*8,-1).T
        encoded=np.packbits(a,axis=1).tobytes()
    elif kind.endswith("shuffle"):
        encoded=np.frombuffer(encoded,dtype=np.uint8).reshape(width,-1).T.copy().tobytes()
    if kind.startswith("xor"):
        encoded=xor(encoded,parent)
    return encoded

def encode(raw,width,kind,level,parent=None):
    return compress(transform(raw,width,kind,parent),level)

def decode(packed,size,width,kind,parent=None):
    return inverse(decompress(packed,size),width,kind,parent)
