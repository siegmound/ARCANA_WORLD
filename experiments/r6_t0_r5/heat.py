"""Audit transfer ownership and enthalpy without advancing state."""
from env import Path,save
from dataclasses import dataclass
from math import isfinite
import sys


@dataclass(frozen=True)
class Volume:
    mass_kg:float
    h0_J_kg:float
    h1_J_kg:float


@dataclass(frozen=True)
class Transfer:
    id:str
    owner:str
    from_id:str
    to_id:str
    conduction_W:float
    advection_W:float=0.


def audit(volumes,sources,external,transfers,interval_s):
    if not isfinite(interval_s) or interval_s<=0:
        raise ValueError("INTERVAL")
    terms={key:[0.,0.,0.] for key in volumes}
    ids=set()
    def claim(token):
        if not token or token in ids:
            raise ValueError("OWNERSHIP_DUPLICATE")
        ids.add(token)
    for identifier,volume,power in sources:
        claim(identifier)
        terms[volume][0]+=power
    for identifier,volume,power in external:
        claim(identifier)
        terms[volume][1]+=power
    for face in transfers:
        claim(face.id)
        if not face.owner or face.from_id==face.to_id:
            raise ValueError("INVALID_INTERFACE")
        watts=face.conduction_W+face.advection_W
        terms[face.from_id][2]-=watts
        terms[face.to_id][2]+=watts
    report={}
    for key,v in volumes.items():
        if not isfinite(v.mass_kg) or v.mass_kg<=0:
            raise ValueError("VOLUME_MASS")
        hdot=v.mass_kg*(v.h1_J_kg-v.h0_J_kg)/interval_s
        source,outgoing,exchange=terms[key]
        if not all(isfinite(x) for x in (hdot,source,outgoing,exchange)):
            raise ValueError("NONFINITE")
        report[key]=dict(enthalpy_rate_W=hdot,source_W=source,outward_W=outgoing,exchange_W=exchange,
                         residual_W=hdot-source+outgoing-exchange)
    scale=max(1,sum(abs(v[key]) for v in report.values() for key in ("enthalpy_rate_W","source_W","outward_W","exchange_W")))
    residual=max(abs(v["residual_W"]) for v in report.values())/scale
    total=sum(v["residual_W"] for v in report.values())/scale
    return dict(volumes=report,max_relative=residual,global_relative=abs(total),
                interface_net_W=sum(v["exchange_W"] for v in report.values()),
                pass_budget=max(residual,abs(total))<=1e-10,native_state_advanced=False)


def example():
    volumes={"core":Volume(20.,1000.,997.),"mantle":Volume(20.,2000.,2011.)}
    internal=[("core_power","core",10.),("mantle_power","mantle",8.)]
    boundary=[("surface","mantle",3.),("core_external","core",7.)]
    exchanges=[Transfer("CMB","coupler","core","mantle",9.,-3.)]
    return audit(volumes,internal,boundary,exchanges,20.)


if __name__=="__main__":
    save(Path(sys.argv[1]),example())
