"""Inspect accredited Beyer NetCDF metadata through an HTTP byte budget."""
import hashlib
import io
import json
from pathlib import Path
import sys
import urllib.request

import h5py
import numpy as np


class RangeFile(io.RawIOBase):
    block_size = 131072
    maximum_blocks = 16

    def __init__(self, url, size, first):
        self.url = url
        self.size = size
        self.offset = 0
        self.cache = {0:first}
        self.transfers = [{"range":[0,len(first)-1], "sha256":hashlib.sha256(first).hexdigest()}]

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.offset

    def seek(self, offset, whence=0):
        self.offset = {0:0,1:self.offset,2:self.size}[whence] + offset
        return self.offset

    def _block(self, start):
        if start not in self.cache:
            if len(self.cache) >= self.maximum_blocks:
                raise ValueError("NETCDF_RANGE_BUDGET")
            end = min(start+self.block_size,self.size)-1
            url = f"{self.url}?offset={start}"
            req = urllib.request.Request(url,headers={"Range":f"bytes={start}-{end}","Accept-Encoding":"identity"})
            with urllib.request.urlopen(req,timeout=10) as response:
                if response.status != 206 or response.headers.get("Content-Range") != f"bytes {start}-{end}/{self.size}":
                    raise ValueError("NETCDF_RANGE_IDENTITY")
                data = response.read(end-start+2)
            if len(data) != end-start+1:
                raise ValueError("NETCDF_SHORT_RANGE")
            self.cache[start] = data
            self.transfers.append({"range":[start,end],"sha256":hashlib.sha256(data).hexdigest()})
        return self.cache[start]

    def readinto(self, buffer):
        total = min(len(buffer),self.size-self.offset)
        written = 0
        while written < total:
            start = self.offset//self.block_size*self.block_size
            idx = self.offset-start
            data = self._block(start)
            count = min(total-written,len(data)-idx)
            if count <= 0:
                raise ValueError("NETCDF_BAD_BLOCK")
            buffer[written:written+count] = data[idx:idx+count]
            self.offset += count
            written += count
        return written


def clean(value):
    if isinstance(value,bytes):
        return value.decode("utf-8")
    if hasattr(value,"tolist"):
        return clean(value.tolist())
    if isinstance(value,(list,tuple)):
        return [clean(item) for item in value]
    return value


def inspect(first, metadata, sample=False):
    record = json.loads(metadata.read_text())
    artifact, = [f for f in record["files"] if f["name"]=="LateQuaternary_Environment.nc"]
    if len(first) != RangeFile.block_size or not first.startswith(b"\x89HDF\r\n\x1a\n"):
        raise ValueError("NETCDF_FIRST_RANGE")
    client = RangeFile(artifact["download_url"],artifact["size"],first)
    with h5py.File(client,"r") as nc:
        shortlist = ("time","month","latitude","longitude","temperature","precipitation","cloudiness","cloud_cover","cld")
        variables = {}
        for name in shortlist:
            if name in nc:
                var=nc[name]
                row = dict(shape=var.shape,dtype=str(var.dtype),
                    dimensions=[list(dim.keys()) for dim in var.dims],
                    attrs={key:clean(var.attrs[key]) for key in ("units","long_name","standard_name","calendar","scale_factor","add_offset") if key in var.attrs})
                if name in ("time","month","latitude","longitude"):
                    coords=np.asarray(var[:])
                    row["coordinate_range"]=[float(coords[0]),float(coords[-1])]
                    if name in ("time","month"):
                        row["coordinates"]=coords.tolist()
                variables[name]=row
        coupon = None
        if sample:
            requested = {"time": 0, "month": 6, "latitude": 52.25, "longitude": 0.25}
            index = []
            for key, value in requested.items():
                points = np.flatnonzero(nc[key][:]==value)
                if len(points) != 1:
                    raise ValueError("NETCDF_SAMPLE_COORDINATE")
                index.append(int(points[0]))
            names = ("temperature","precipitation","cloudiness")
            values = {key:float(nc[key][tuple(index)]) for key in names}
            if (not all(np.isfinite(v) for v in values.values()) or values["precipitation"] < 0
                    or not 0 <= values["cloudiness"] <= 100
                    or variables["cloudiness"]["attrs"]["units"] != "percent"):
                raise ValueError("NETCDF_SAMPLE_RANGE")
            coupon = {"coordinates":requested,"values":values,
                      "sunshine_percent_possible":100-values["cloudiness"],
                      "scope":"Terrestrial dataset coupon on native support"}
        return dict(dataset_doi=record["doi"], license=record["license"]["name"], package_md5=artifact["computed_md5"],
           size_bytes=artifact["size"], transferred_bytes=sum(len(block) for block in client.cache.values()),
           ranges=client.transfers, coupon=coupon, HDF5_version=h5py.version.hdf5_version, variables=variables,
           other_root_variables=sorted(set(nc.keys())-set(variables)), full_payload_md5_verified=False)


if __name__=="__main__":
    first,meta,out=map(Path,sys.argv[1:4])
    report=inspect(first.read_bytes(),meta,sys.argv[4:]==["--sample"])
    with out.open("x") as stream:
        json.dump(report,stream,indent=2,allow_nan=False)
        stream.write("\n")
