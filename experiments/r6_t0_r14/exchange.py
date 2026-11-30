"""Validate WorldSim exchange fixtures and conservative overlap accounting."""
from dataclasses import dataclass
import hashlib
import json
import re
from pathlib import Path
from typing import Mapping

import numpy as np


HERE = Path(__file__).resolve().parent
PIN = json.loads((HERE/"exchange_contracts.json").read_text())
EXCHANGES = PIN["exchanges"]
TOL = PIN["relative_tolerance"]
HEX = re.compile("[a-f0-9]{64}")
CATEGORIES = {"intensive", "extensive", "categorical"}
AXES = {"temperature_C":12,"precipitation_mm_month":12,"sunshine_percent":12,
        "WHC_mm_cm":6,"Ksat_mm_h":6,"LAI":13,"NPP_g_m2_year":13}


def sha(value):
    payload = json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    return hashlib.sha256(payload).hexdigest()


@dataclass(frozen=True)
class Support:
    grid_sha256: str
    cell_ids: tuple[str,...]
    resolution_m: float
    area_m2: tuple[float,...]
    mask: tuple[str,...]
    owner: tuple[str,...]

    @property
    def digest(self):
        return sha(self.__dict__)

    def validate(self):
        n = len(self.cell_ids)
        if not HEX.fullmatch(self.grid_sha256) or n==0 or len(set(self.cell_ids))!=n or any(not x for x in self.cell_ids):
            raise ValueError("SUPPORT_IDENTITY")
        if len(self.area_m2)!=n or len(self.mask)!=n or len(self.owner)!=n or not all(self.owner):
            raise ValueError("SUPPORT_SHAPE_OR_OWNER")
        if not np.isfinite(self.resolution_m) or self.resolution_m<=0. or not np.all(np.isfinite(self.area_m2)) or min(self.area_m2)<=0.:
            raise ValueError("SUPPORT_AREA_RESOLUTION")
        if set(self.mask)-set(PIN["envelope"]["mask_values"]):
            raise ValueError("SUPPORT_MASK")


@dataclass(frozen=True)
class Packet:
    exchange: str
    provider: str
    consumer: str
    support: Support
    epoch: str
    checkpoint: str
    interval_s: tuple[float,float]
    authority_sha256: str
    support_sha256: str
    upstream_sha256: Mapping[str,str]
    units: Mapping[str,str]
    values: Mapping[str,tuple]
    uncertainty: Mapping[str,str]
    deep_authority_sha256: str | None = None

    def validate(self, authority, support, upstream, checkpoint, *, epoch, deep_authority=None):
        c = EXCHANGES[self.exchange]
        self.support.validate()
        if self.provider!=c["provider"] or self.consumer not in c["consumers"]:
            raise ValueError("EXCHANGE_ROUTE")
        if self.epoch not in PIN["envelope"]["epochs"] or self.epoch != epoch or not self.checkpoint or self.checkpoint!=checkpoint:
            raise ValueError("EXCHANGE_EPOCH_OR_CHECKPOINT")
        low, high = self.interval_s
        if not np.isfinite((low,high)).all() or low>high or self.epoch=="static_T0_candidate" and (low,high)!=(0.,0.):
            raise ValueError("EXCHANGE_INTERVAL")
        if (self.authority_sha256,self.support_sha256)!=(authority,support) or self.support_sha256!=self.support.digest:
            raise ValueError("EXCHANGE_LINEAGE_CHANGED")
        if not HEX.fullmatch(authority) or set(upstream)!=set(c["upstream"]) or self.upstream_sha256!=upstream or any(
            not HEX.fullmatch(h) for h in upstream.values()
        ):
            raise ValueError("EXCHANGE_DEPENDENCIES")
        if self.exchange=="deep" and (not deep_authority or self.deep_authority_sha256!=deep_authority or not HEX.fullmatch(deep_authority)):
            raise ValueError("DEEP_AUTHORITY")
        fields = c["fields"]
        if set(fields)!=set(self.units) or set(fields)!=set(self.values) or set(fields)!=set(self.uncertainty):
            raise ValueError("EXCHANGE_FIELDS")
        for field,(unit,kind) in fields.items():
            if self.units[field]!=unit or not self.uncertainty[field] or kind not in CATEGORIES:
                raise ValueError("EXCHANGE_UNITS_OR_UNCERTAINTY")
            if len(self.values[field])!=len(self.support.mask):
                raise ValueError("EXCHANGE_VALUE_SHAPE")
            for status,value in zip(self.support.mask,self.values[field],strict=True):
                if status!="KNOWN":
                    if value is not None:
                        raise ValueError("UNSUPPORTED_NUMERIC_VALUE")
                    continue
                if kind=="categorical":
                    valid = isinstance(value,(str,int)) and not isinstance(value,bool)
                else:
                    n = AXES.get(field) if self.exchange.startswith("biome4") or self.exchange=="soils" else None
                    numeric = np.asarray(value)
                    valid = numeric.shape==((n,) if n else ()) and numeric.dtype.kind in "fiu" and np.isfinite(numeric).all()
                if not valid:
                    raise ValueError("EXCHANGE_VALUE_TYPE")


def remap(source_area, target_area, overlap, values, kind, source_mask):
    """Apply an externally bounded same-area intersection; return no estimates on gaps."""
    if kind not in {"extensive","intensive"}:
        raise ValueError("REMAP_KIND")
    s,t,a = (np.asarray(v,dtype=float) for v in (source_area,target_area,overlap))
    n,m = len(s),len(t)
    if a.shape!=(m,n) or len(values)!=n or len(source_mask)!=n:
        raise ValueError("OVERLAP_SHAPE")
    if not np.isfinite(a).all() or not np.isfinite(s).all() or not np.isfinite(t).all() or np.any(a<0) or np.any(s<=0) or np.any(t<=0):
        raise ValueError("OVERLAP_DOMAIN")
    if np.any(a.sum(axis=0)>s*(1+TOL)) or np.any(a.sum(axis=1)>t*(1+TOL)):
        raise ValueError("OVERLAP_DOUBLE_COUNTS_AREA")
    if set(source_mask)-set(PIN["envelope"]["mask_values"]):
        raise ValueError("OVERLAP_MASK")
    known = np.asarray(source_mask)=="KNOWN"
    if any(x is not None for x,k in zip(values,known,strict=True) if not k):
        raise ValueError("OVERLAP_GAP_VALUE")
    weights = np.asarray([x if k else 0. for x,k in zip(values,known,strict=True)],dtype=float)
    if weights.shape!=(n,) or not np.isfinite(weights).all():
        raise ValueError("OVERLAP_VALUE")
    coverage = a[:,known].sum(axis=1) / t
    density = weights / s if kind=="extensive" else weights
    contribution = a @ density
    covered_value = contribution if kind=="extensive" else contribution/t
    full = coverage >= 1-TOL
    left_over = float((s-a.sum(axis=0)) @ density)
    expected = float(s @ density)
    if not np.isclose(contribution.sum()+left_over,expected,rtol=TOL,atol=TOL):
        raise ValueError("REMAP_CONSERVATION")
    return dict(values=[float(x) if ok else None for x,ok in zip(covered_value,full,strict=True)],
                mask=["KNOWN" if f else "UNKNOWN" for f in full], coverage=coverage.tolist(),
                known_integrals=contribution.tolist(), unmapped_known_integral=left_over, source_known_integral=expected)


def verify_fixtures(repo):
    support = Support(sha("synthetic grid"),("a","b"),100.,(3.,2.),("KNOWN","UNKNOWN"),("owner-a","owner-b"))
    reports = {}
    for name,spec in EXCHANGES.items():
        authorities = hashlib.sha256((repo/spec["authority"]).read_bytes()).hexdigest()
        upstream = {prop:sha(prop) for prop in spec["upstream"]}
        deep = sha("manufactured Deep authority") if name=="deep" else None
        values = {k:("fixture" if mode=="categorical" else (1.,)*AXES[k] if (name.startswith("biome4") or name=="soils") and k in AXES else 1.,None)
                  for k,(_,mode) in spec["fields"].items()}
        packet = Packet(name,spec["provider"],spec["consumers"][0],support,"manufactured","fixture",(0.,1.),
                        authorities,support.digest,upstream,{k:v[0] for k,v in spec["fields"].items()}, values,
                        {k:"synthetic exact fixture; physical uncertainty unknown" for k in values},deep)
        packet.validate(authorities,support.digest,upstream,"fixture",epoch="manufactured",deep_authority=deep)
        reports[name] = dict(authority_sha256=authorities,provider=packet.provider,consumer=packet.consumer,
                             support_sha256=support.digest,depends_on=sorted(upstream))
    return dict(contracts=reports,
        extensive_complete=remap([3.,2.],[1.,4.],[[1.,0.],[2.,2.]],[9.,10.],"extensive",["KNOWN","KNOWN"]),
        intensive_complete=remap([3.,2.],[1.,4.],[[1.,0.],[2.,2.]],[9.,10.],"intensive",["KNOWN","KNOWN"]),
        extensive_gap=remap([3.,2.],[1.,4.],[[1.,0.],[2.,2.]],[9.,None],"extensive",["KNOWN","UNKNOWN"]),
        WORLD_HISTORY_writes=0,BIOME4_executions=0)


if __name__=="__main__":
    import sys
    with Path(sys.argv[1]).open("x") as f:
        json.dump(verify_fixtures(HERE.parents[1]),f,indent=2,allow_nan=False)
        f.write("\n")
