"""Executable scoped certificate for the author-ratified spherical reference."""
from decimal import Decimal, localcontext
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
PIN=json.loads((HERE/"contract.json").read_text())
AUTH=Path("docs/arcana/R6_T0_NEWTONIAN_EARTH_LIKE_AUTHOR_SELECTION_20261129.md")
ORIGINAL=Path("experiments/r6_t0_r6/t0_r_d_gate.json")
RAT=Path("experiments/r6_t0_r7/author_ratification.json")
PRE=Path("R6_PRE_ORBDATA_MATERIAL_REFERENCE_COLUMN_V1.json")
WORLD=Path("R6_INITIAL_WORLD_MATERIALIZATION_MANIFEST.json")
R9_PIN=Path("experiments/r6_t0_r9/pin.json")


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle,"sha256").hexdigest()


def load(path):
    return json.loads(path.read_text())


def checked(path,expected):
    value=digest(path)
    if value!=expected:
        raise ValueError(f"IDENTITY:{path.name}")
    return value


def sealed(root,name,manifest_sha256):
    manifest=root/"MANIFEST.json"
    checked(manifest,manifest_sha256)
    p=root/name
    checked(p,load(manifest)["files"][name])
    return p


def source_identity(root,source):
    if subprocess.check_output(["git","-C",str(source),"rev-parse","HEAD"],text=True).strip()!=PIN["source"]:
        raise ValueError("SOURCE_HEAD")
    if subprocess.check_output(["git","-C",str(source),"status","--porcelain"]):
        raise ValueError("SOURCE_DIRTY")
    pins=load(root/R9_PIN)["source_sha256"]
    verified={}
    for name in (PRE,WORLD):
        verified[str(name)]=checked(source/name,pins[str(name)])
        checked(root/name,pins[str(name)])
    world,pre=load(source/WORLD),load(source/PRE)
    for name,ref in pre["authority_sources"].items():
        verified[name]=checked(source/name,ref["sha256"])
    p=world["payload"]
    verified["geography_payload"]=checked(source/p["relative_path"],p["sha256"])
    return world,pre,verified


def certificate(out, root,source,r11,canon):
    verified=dict(author=checked(root/AUTH,PIN["author_file_sha256"]),
         original_gate=checked(root/ORIGINAL,PIN["gate_sha256"]),
         original_ratification=checked(root/RAT,PIN["ratification_R7_sha256"]),
         canon=checked(canon,PIN["canon_sha256"]))
    rat=load(root/RAT)
    if rat["gate_sha256"]!=verified["original_gate"] or rat["decision"]!="APPROVED_CANDIDATE_CONTRACT":
        raise ValueError("ORIGINAL_AUTHORITY")
    if "CANON_R_G_SCOPE" not in load(root/ORIGINAL)["radial_required"]:
        raise ValueError("ORIGINAL_GATE_SCOPE")
    alias=(root/AUTH).read_text()
    if "Selected convention: spherical Newtonian gravitational reference at R=6371000 m, g=9.82 m/s²; rotation accounted separately." not in alias:
        raise ValueError("RATIFIED_NUMERICAL_CONVENTION")
    world,pre,verified["source_members"]=source_identity(root,source)
    w=world["planetary_constants"]
    p=PIN["gravity"]
    r,g,period=p["R"],p["g"],p["period_s"]
    if (w["mean_radius_m"], w["surface_gravity_m_s2"], w["sidereal_rotation_period_s"], w["geometry"])!=(r,g,period,"SPHERE"):
        raise ValueError("SOURCE_CONSTANTS")
    if world["grid"]["radius_m"]!=r or (pre["gravity"]["value"], pre["gravity"]["units"])!=(g,"m s-2"):
        raise ValueError("PRE_GEOMETRY_CONSISTENCY")
    with localcontext() as ctx:
        ctx.prec=45
        R,G,gg=map(lambda x:Decimal(str(x)),(r,PIN["G"]["value"],g))
        mu=gg*R*R
        mass=mu/G
        independent=4*math.pi*(g/(4*math.pi*float(G)))*r*r
        if abs(independent/float(mass)-1)>p["relative_check"] or abs(float(G*mass/R**2)/g-1)>p["relative_check"]:
            raise ValueError("GAUSS_FLUX_OR_INVERSE")
    witness=load(sealed(r11,"history_retry/dossier.json",PIN["R11_manifest"]))
    splits=[]
    for row in witness["cases"]:
        stocks=row["reservoir_mass_kg_kg"]
        fluid=stocks["ocean"]+stocks["atmosphere"]
        condensed=math.fsum(v for k,v in stocks.items() if k not in ("ocean","atmosphere"))
        if abs(fluid+condensed-1)>PIN["LP"]["mass_tol"]:
            raise ValueError("RESERVOIR_MASS_SCOPE")
        splits.append((condensed*float(mass),fluid*float(mass)))
    omega=math.tau/period
    result=dict(schema="arcana-executable-scientific-attestation-v1",gate="CANON_R_G_SCOPE",verdict="PASS",
        authority_hashes=verified,source_commit=PIN["source"],derived_mass_total_kg=float(mass),
        derived_mass_decimal_kg=str(mass),GM_m3_s2=float(mu),g_Newtonian_m_s2=g,R_reference_m=r,
        G_PIN=PIN["G"],mass_sigma_from_G_alone_kg=float(mass)*PIN["G"]["sigma"]/float(G),
        independent_Gaussian_surface_flux_mass_kg=independent,independent_inversion_g_m_s2=float(G*mass/R**2),
        rotation=dict(period_s=period,angular_speed_rad_s=omega,equatorial_centrifugal_m_s2=omega**2*r,
            polar_centrifugal_m_s2=0,equatorial_effective_spherical_diagnostic_m_s2=g-omega**2*r,
            applied_to_gravitating_mass=False,oblateness_admitted=False),
        reservoir_scope=dict(total="mantle + core + crust/reserves + ocean + atmosphere",
          rock_and_metal_mass_including_unqualified_liquid_fraction_kg=[min(x[0] for x in splits),max(x[0] for x in splits)],
          atmospheric_and_ocean_mass_kg=[min(x[1] for x in splits),max(x[1] for x in splits)],
          strictly_solid_phase_mass_kg=None,source="R11 conditional scenarios only"),
        scientific_scope="spherical Newtonian monopole anchored at SOURCE mean radius; derived closure mass, not an independent observation",
        other_gate_admissions=False,planetary_integration_authorized=False)
    with out.open("x") as f:
        json.dump(result,f,indent=2,allow_nan=False)
        f.write("\n")


if __name__=="__main__":
    certificate(*(Path(v) for v in sys.argv[1:]))
