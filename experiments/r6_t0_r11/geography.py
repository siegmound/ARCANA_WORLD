"""Build disjoint geographic reservoirs before any compositional optimization."""
import json
from pathlib import Path
import re
import subprocess
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r10"))
from dossier import (AUTHORITIES, G, NAMES, PIN as R10, digest, load, sealed, shell_geometry)

PIN = load(HERE/"contract.json")


def shell(top, base):
    """Volume per steradian, stable at small thickness."""
    if np.any(top<base) or np.any(base<=0):
        raise ValueError("SHELL_DOMAIN")
    return (top-base)*(top**2+top*base+base**2)/3


def build(output, source, g43):
    if (subprocess.check_output(["git","-C",str(source),"rev-parse","HEAD"],text=True).strip()!=PIN["SOURCE"]
            or subprocess.check_output(["git","-C",str(source),"status","--porcelain"])):
        raise ValueError("SOURCE_LOCK")
    for name,expected in AUTHORITIES["source_sha256"].items():
        if digest(source/name)!=expected:
            raise ValueError("SOURCE_MEMBER")
    world,pre = [load(source/name) for name in NAMES[:2]]
    closure = source/"R6_T0_B_PANGAEA_LIKE_V2_OCEAN_SURFACE_CLOSURE.json"
    if digest(closure)!=R10["surface_closure_sha256"]:
        raise ValueError("SOURCE_SURFACE_CLOSURE")
    for name,spec in pre["authority_sources"].items():
        if digest(source/name)!=spec["sha256"]:
            raise ValueError("PRE_DEPENDENCY")
    surface_data = load(closure)["materialized"]
    surface = source/surface_data["field_package_path"]
    partition = source/world["payload"]["relative_path"]
    if digest(surface)!=surface_data["field_package_sha256"] or digest(partition)!=world["payload"]["sha256"]:
        raise ValueError("GEOGRAPHIC_SOURCE_PAYLOAD")
    mesh = sealed(g43,"T0_THERMAL_SOURCE_PACKET.npz",AUTHORITIES["G43_manifest"])
    r = float(world["planetary_constants"]["mean_radius_m"])
    g = world["planetary_constants"]["surface_gravity_m_s2"]
    density = pre["density"]
    with np.load(surface) as f,np.load(mesh) as m,np.load(partition) as w:
        mesh_index = np.searchsorted(m["node_id"],m["triangle_node_id"])
        if not np.array_equal(m["node_id"][mesh_index],m["triangle_node_id"]):
            raise ValueError("MESH_IDS")
        vertices = m["unit_xyz"][mesh_index]
        a,b,c = np.moveaxis(vertices,1,0)
        omega = 2*np.arctan2(abs(np.einsum("ij,ij->i",a,np.cross(b,c))),
                             1+np.sum(a*b+b*c+c*a,axis=1))
        if not np.isclose(omega.sum(),4*np.pi,rtol=1e-10,atol=0):
            raise ValueError("ANGULAR_OWNERSHIP")
        parent = m["triangle_parent_cell"]
        if len(np.unique(np.sort(m["triangle_node_id"],axis=1),axis=0))!=len(parent):
            raise ValueError("DUPLICATE_TRIANGLE")
        i,j = np.array([re.fullmatch(r"R6G1D-R(\d{3})-C(\d{3})",v).groups() for v in parent],dtype=int).T
        shore = w["land_ocean_mask"][i,j].astype(bool)
        z = f["total_surface_elevation_m"][i,j].astype(float)
        h = f["crustal_thickness_m"][i,j].astype(float)
        kind = f["physical_crust_domain_id"][i,j]
        d12 = m["triangle_D12_admitted"].astype(bool)
        known = np.isfinite(z) & np.isfinite(h) & (h>0)
        admitted = d12 & known
        ocean_floor = ~shore & np.isfinite(z) & ~f["unknown_total_ocean_elevation_mask"][i,j]
        owners = np.full(len(z),3,dtype=np.int8)
        owners[kind==2] = 2
        owners[admitted & (kind==1)] = 0
        owners[admitted & (kind>=3)] = 1
        # An unsupported triangle never receives a PRE material density.
        volume = np.full(len(z),np.nan)
        valid = owners<2
        volume[valid] = omega[valid]*shell(r+z[valid],r+z[valid]-h[valid])
        if np.any(~np.isfinite(z[shore])):
            raise ValueError("UNKNOWN_CANON_LAND_DATUM")
        left,right = float(z[ocean_floor].max()),float(z[shore].min())
        levels = []
        if left<right:
            levels = [left+.01*(right-left), right-.01*(right-left)]
            if left<0<right:
                levels.insert(1,0.)
        records = {}
        for ix,name in enumerate(("oceanic_crust","continental_crust","transitional_reserve","unknown_reserve")):
            take = owners==ix
            record = dict(triangles=int(take.sum()),area_m2=float(omega[take].sum()*r*r))
            if ix<2:
                v = float(volume[take].sum())
                den = density[name]["sensitivity_range"]
                record.update(thickness_m=[float(h[take].min()),float(h[take].max())], volume_m3=v,
                              density_kg_m3=den,mass_kg_bounds=[v*x for x in den])
            else:
                record.update(thickness_m=None,volume_m3=None,density_kg_m3=None,mass_kg_bounds=None)
            records[name] = record
        ocean = records["oceanic_crust"]
        weight = np.array(ocean["mass_kg_bounds"])/ocean["area_m2"]
        reserve = {name:(weight*records[name]["area_m2"]).tolist()
                   for name in ("transitional_reserve","unknown_reserve")}
        water = []
        for height in levels:
            wet = z[ocean_floor]
            vol = float(np.dot(omega[ocean_floor],shell(r+height,r+wet)))
            water.append(dict(sea_level_m=height,volume_m3=vol,max_depth_m=height-float(wet.min()),
                       mass_kg=[vol*x for x in density["seawater"]["range"]]))
        output.mkdir()
        np.savez_compressed(output/"triangle_ledger.npz",parent_cell=parent,triangle_node_id=m["triangle_node_id"],
             solid_angle_sr=omega,rock_top_elevation_m=z,crust_thickness_m=h,solid_crust_volume_m3=volume,
             crust_owner=owners,PRE_D12=d12,land=shore,ocean_elevation_known=ocean_floor)
    scope = shell_geometry(surface,mesh,source/NAMES[2],partition,pre,r)
    data = dict(radius_m=r,gravity_m_s2=g,newtonian_mass_kg=g*r*r/G,gravity_ratified=False,
        support=records,crust_supported_minimum_mass_kg=sum(records[n]["mass_kg_bounds"][0]
                for n in ("oceanic_crust","continental_crust")),
        provisional_reserve_mass_boxes_kg=reserve,reserve_provenance="oceanic supported equivalent column only; UNKNOWN physical thickness/density remain null",
        maximum_sampling_area_for_unknown_ocean_m2=float(np.sum(omega[(~shore)&(~ocean_floor)])*r*r),
        shoreline_interval_m=[left,right],shoreline_interval_open=True,sea_cases=water,
        integral="solid angle times (r_free^3-r_floor^3)/3, evaluated via stable factored expression",
        GDH1_load="already water loaded, no displacement or correction applied; alternate fluid loads require separate authority",
        thermal_PRE=scope["PRE_conductive_continental_columns"],provenance=dict(SOURCE=PIN["SOURCE"],pre=digest(source/NAMES[1]),
            surface_closure=digest(closure),surface=digest(surface),geography=digest(partition),G43=digest(mesh),
            triangle_ledger=digest(output/"triangle_ledger.npz")),material_admission=False)
    (output/"geography.json").write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    build(*(Path(v) for v in sys.argv[1:]))
