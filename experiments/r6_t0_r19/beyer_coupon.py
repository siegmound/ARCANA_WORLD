"""Validate a bounded numerical coupon on the Figshare v3 native grid."""
import hashlib
import json
from pathlib import Path
import sys

import h5py
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r18"))
from beyer_metadata import RangeFile, clean

PIN=json.loads((HERE/"beyer_contract.json").read_text())


def coupon(meta, first):
    doc=json.loads(meta.read_text())
    ds,=[item for item in doc["files"] if item["name"]=="LateQuaternary_Environment.nc"]
    if (doc["id"],doc["version"],ds["id"],ds["size"],ds["computed_md5"]) != (
         PIN["article"],PIN["version"],PIN["file_id"],PIN["file_bytes"],PIN["published_md5"]):
        raise ValueError("BEYER_V3_IDENTITY")
    raw=first.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PIN["first_block_sha256"] or len(raw)!=PIN["range_block"]:
        raise ValueError("BEYER_V3_FIRST_RANGE")
    reader=RangeFile(ds["download_url"],ds["size"],raw)
    reader.maximum_blocks=PIN["maximum_blocks"]
    where=PIN["cell"]
    axes=("time","month","latitude","longitude")
    with h5py.File(reader,"r") as nc:
        coords={}
        pos={}
        for name in axes:
            axis=nc[name]
            values=axis[:]
            if not np.all(np.diff(values)>0):
                raise ValueError(f"BEYER_AXIS_ORDER:{name}")
            coords[name]={"size":len(values),"first":float(values[0]),"last":float(values[-1]),
                          "units":clean(axis.attrs.get("units",""))}
            if name=="month":
                if values.tolist()!=PIN["months"]:
                    raise ValueError("BEYER_MONTHS")
            else:
                found=np.flatnonzero(values==where[name])
                if len(found)!=1:
                    raise ValueError(f"BEYER_NATIVE_COORDINATE:{name}")
                pos[name]=int(found[0])
        if (coords["latitude"]["first"],coords["longitude"]["first"],coords["time"]["units"]) != (
            -59.75,-179.75,"years since present"):
            raise ValueError("BEYER_AXIS_IDENTITY")
        expected_units={"temperature":"degrees celsius","precipitation":"millimetres per month","cloudiness":"percent"}
        values={}
        masks={}
        attributes={}
        for name,unit in expected_units.items():
            field=nc[name]
            attrs={key:clean(field.attrs[key]) for key in ("long_name","units","scale_factor","add_offset") if key in field.attrs}
            if [tuple(dim.keys()) for dim in field.dims] != [(key,) for key in axes] or attrs.get("units")!=unit:
                raise ValueError(f"BEYER_FIELD_SCHEMA:{name}")
            x=np.asarray(field[pos["time"],:,pos["latitude"],pos["longitude"]])
            mask=np.isfinite(x)
            for attr in ("_FillValue","missing_value"):
                if attr in field.attrs:
                    for m in np.atleast_1d(field.attrs[attr]):
                        mask &= x!=m
            if len(x)!=12 or not mask.all():
                raise ValueError(f"BEYER_COUPON_MASK:{name}")
            z=x.astype(float)*attrs.get("scale_factor",1.)+attrs.get("add_offset",0.)
            values[name]=z.tolist()
            masks[name]=mask.tolist()
            attributes[name]=attrs
        minimum=nc["min_temperature"]
        minimum_metadata={key:clean(minimum.attrs[key]) for key in ("long_name","units") if key in minimum.attrs}
        minimum_metadata["dimensions"]=[list(dim.keys()) for dim in minimum.dims]
        if not (min(values["precipitation"])>=0 and min(values["cloudiness"])>=0
                and max(values["cloudiness"])<=100 and all(-100<t<80 for t in values["temperature"])):
            raise ValueError("BEYER_COUPON_RANGE")
        return {"source":PIN["doi"],"license":doc["license"]["name"],"file_id":ds["id"],
                "published_md5":ds["computed_md5"],"full_file_retrieved":False,"coordinates":where,
                "axes":coords,"months":PIN["months"],"calendar":clean(nc["time"].attrs.get("calendar","NOT_DECLARED")),
                "calendar_scope":"Native snapshot age and climatological month index; no day lengths assigned",
                "values":values,"masks":masks,"attributes":attributes,"minimum_temperature_metadata":minimum_metadata,
                "sunshine_percent_possible":[100-v for v in values["cloudiness"]],
                "conversion_scope":"BIOME4-authorized historical adapter convention only",
                "authority":PIN["scope"],"transfer_bytes":sum(len(b) for b in reader.cache.values()),"ranges":reader.transfers}


if __name__=="__main__":
    meta,first,out=map(Path,sys.argv[1:])
    result=coupon(meta,first)
    with out.open("x") as stream:
        json.dump(result,stream,indent=2,allow_nan=False)
        stream.write("\n")
