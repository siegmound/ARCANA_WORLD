"""Read the two sealed authorities and quantify D12-supported crust only."""
import json
import math
from pathlib import Path
import re
import subprocess
import sys

import numpy as np
from layers import G,digest
PIN=json.loads(Path(__file__).with_name("pin.json").read_text())
NAMES=list(PIN["source_sha256"])

def load(path):
    return json.loads(path.read_text())

def execute(dest,root,source,g43):
    frozen="901cbb4a38916190df6a881bb561b6558dd997dd"
    git=lambda *args:subprocess.check_output(["git","-C",str(source),*args]).strip()
    if git("rev-parse","HEAD").decode()!=frozen or git("status","--porcelain"):
        raise ValueError("SOURCE_LOCK")
    for name in NAMES:
        if digest(root/name)!=PIN["source_sha256"][name] or digest(source/name)!=PIN["source_sha256"][name]:
            raise ValueError("SOURCE_DIGEST:"+name)
    world,pre=map(load,(source/NAMES[0],source/NAMES[1]))
    for name,meta in pre["authority_sources"].items():
        if digest(source/name)!=meta["sha256"]:
            raise ValueError("PRE_DEPENDENCY_DIGEST")
    payload=(root/world["payload"]["relative_path"]).resolve()
    if digest(payload)!=world["payload"]["sha256"]:
        raise ValueError("GEOGRAPHIC_PAYLOAD")
    if digest(g43/"MANIFEST.json")!=PIN["G43_manifest"]:
        raise ValueError("G43_MANIFEST")
    ledger=load(g43/"MANIFEST.json")["files"]
    for item in ("T0_THERMAL_SOURCE_PACKET.npz","MANTLE_INITIALIZER_CONTRACT.json"):
        if digest(g43/item)!=ledger[item]:
            raise ValueError("G43_DEPENDENCY")
    R=world["planetary_constants"]["mean_radius_m"]
    omega=2*math.pi/world["planetary_constants"]["sidereal_rotation_period_s"]
    gravity=world["planetary_constants"]["surface_gravity_m_s2"]
    with np.load(g43/"T0_THERMAL_SOURCE_PACKET.npz") as z, np.load(source/NAMES[2]) as fields:
        node=z["node_id"]
        coords=z["unit_xyz"]
        tri=z["triangle_node_id"]
        ix=np.searchsorted(node,tri)
        if not np.array_equal(node[ix],tri) or np.max(abs(np.linalg.norm(coords,axis=1)-1))>1e-10:
            raise ValueError("G43_MESH")
        points=coords[ix]
        a,b,c=np.moveaxis(points,1,0)
        area=2*R**2*np.arctan2(abs(np.einsum("ij,ij->i",a,np.cross(b,c))),
                             1+np.sum(a*b+b*c+c*a,axis=1))
        matches=[re.fullmatch(r"R6G1D-R(\d{3})-C(\d{3})",name) for name in z["triangle_parent_cell"]]
        if any(m is None for m in matches): raise ValueError("PARENT_CELL")
        i,j=np.array([(int(m[1]),int(m[2])) for m in matches]).T
        h=fields["crustal_thickness_m"][i,j]
        kind=fields["physical_crust_domain_id"][i,j]
        supported=z["triangle_D12_admitted"].astype(bool)
        records={}
        for key,material,k in (("oceanic","oceanic_crust",kind==1),
                               ("continental","continental_crust",kind>=3)):
            ok=supported & k & np.isfinite(h) & (h>0.)
            rho=pre["density"][material]
            inner=area*h*(1-h/R+h*h/(3*R**2))
            outer=area*h*(1+h/R+h*h/(3*R**2))
            records[key]=dict(triangles=int(ok.sum()),area_m2=float(area[ok].sum()),
                              mass_kg_bracket=[float(inner[ok].sum()*rho["sensitivity_range"][0]),
                                               float(outer[ok].sum()*rho["sensitivity_range"][1])],
                              nominal_below_radius_kg=float(np.sum(inner[ok])*rho["nominal"]))
        unknown=~supported|(kind==2)|~np.isfinite(h)|(h<=0.)
        total_area=float(np.sum(area))
        if abs(total_area/(4*math.pi*R**2)-1)>1e-8:
            raise ValueError("SPHERE_AREA")
        if int(z["physical_mantle_admission"].sum())!=0:
            raise ValueError("PARENT_ADMISSION_DRIFT")
    model=load(g43/"MANTLE_INITIALIZER_CONTRACT.json")
    result=dict(source_commit=frozen,source_verified=PIN["source_sha256"],world_payload_sha256=digest(payload),
                pre_dependencies=pre["authority_sources"],radius_m=R,surface_parameter_m_s2=gravity,
                rotational_equator_term_m_s2=omega**2*R,
                Newtonian_mass_if_surface_parameter_is_gravitational_kg=gravity*R**2/G,
                Newtonian_mass_if_surface_parameter_is_equatorial_effective_kg=(gravity+omega**2*R)*R**2/G,
                gravity_convention="UNRESOLVED_DESIGN_PARAMETER; no ellipticity or rotation correction assigned",
                crust=records,area_unknown_m2=float(area[unknown].sum()),
                excluded_D12_triangles=int((~supported).sum()),
                transitional_triangles=int((kind==2).sum()),global_crust_admitted=False,
                mantle_geometry=model["geometry"],absolute_pressure=model["unknown_or_unselected"]["absolute_pressure"])
    with dest.open("x") as f: json.dump(result,f,indent=2,allow_nan=False); f.write("\n")
if __name__=="__main__":
    execute(*(Path(x) for x in sys.argv[1:]))
