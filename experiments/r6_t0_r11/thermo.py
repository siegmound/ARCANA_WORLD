"""Licensed external data metadata and conservative shallow domain screens."""
import csv
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile
import hashlib

import numpy as np

from geography import digest, load, sealed, AUTHORITIES
from dossier import mantle_gate

HERE=Path(__file__).resolve().parent
PIN=load(HERE/"thermo_pin.json")


def read_new(raw):
    pin=PIN["liquid_independent"]
    for name in ("fig_data.zip","source-code.tar.gz"):
        with (raw/name).open("rb") as stream:
            if hashlib.file_digest(stream,"md5").hexdigest()!=pin[name+"_md5"]:
                raise ValueError("DATASET_IDENTITY")
    with ZipFile(raw/"fig_data.zip") as archive:
        rows=list(csv.DictReader(io.TextIOWrapper(archive.open("Fig03_Source_Data.csv"),encoding="utf-8-sig")))
    pieces={}
    for row in rows:
        if row["panel"]=="d":
            pieces.setdefault(row["series"],{})[float(row["x"])]=float(row["y"])
    comparisons=[]
    for x in pieces["FTI"]:
        terms=[pieces[k][x] for k in ("FTI","Fmass","FPV")]
        final=pieces["G(Fe1-xNix)-G(Fe)"][x]
        error=abs(sum(terms)-final)
        if error>1e-12:
            raise ValueError("ATI_CLOSURE")
        comparisons.append(dict(x_Ni=x,G_liquid_minus_pure_Fe_liquid_eV_atom=final,
                                contributions_eV_atom=terms,absolute_closure_error=error))
    return dict(values=comparisons,figure="3D, source CSV rather than digitization",
                archive_sha256=digest(raw/"fig_data.zip"),code_sha256=digest(raw/"source-code.tar.gz"),
                scope="article text benchmark at 6000 K/323 GPa for x=0.1; Fig 3 A-C explicitly captioned at 6400 K; do not combine data across panels",
                pure_Ni_endpoint_available=False,pure_Fe_liquid_reference_only=True,solid_Gibbs_available=False,
                original_data_verified=True,atomistic_executed=0,doi=pin["ref"])


def shallow(g43, mass_dossier):
    g=float(mass_dossier["geography"]["gravity_m_s2"])
    overhead=max(x["deepest_known_rock_surface_Pa"] for x in mass_dossier["cases"] if x["feasible"])
    mesh=sealed(g43,"T0_THERMAL_SOURCE_PACKET.npz",AUTHORITIES["G43_manifest"])
    with np.load(mesh) as z:
        v=dict(zip(z["pre_fields"],z["pre_records"].T,strict=True))
        depth=z["depth_m"][:,None]
        h=v["crust_thickness_m"][None,:]
        mantle=depth>h
        T=z["numeric_column_temperature_K"]
        D12=z["D12_node_support"]=="ALL_ADMITTED"
        density=z["pre_records"][:,list(z["pre_fields"]).index("mantle_density_kg_m3")]
        rho_c=v["crust_density_kg_m3"]
        P=(g*(h*rho_c+np.maximum(depth-h,0)*density))/1e9
        # The lower pressure omits atmospheric and water load conservatively in
        # the monotone dry solidus domain. The upper pressure covers all cases.
        Ptop=P+overhead/1e9
        p_max=PIN["mantle"]["range_GPa"][1]
        compare=mantle&D12&np.isfinite(T)&np.isfinite(P)&(P>=0)&(Ptop<=p_max)
        a,b,c=PIN["mantle"]["coeff_degC"]
        low_dry=a+b*P+c*P*P+273.15-PIN["mantle"]["margin_K"]
        below=compare&(T<low_dry)
        strata=[dict(depth_m=float(d),candidate_points=int(c.sum()),below_dry_analogue_with_margin=int(s.sum()))
                for d,c,s in zip(z["depth_m"],compare,below,strict=True)]
        return dict(G43_sha256=digest(mesh),scenarios=len(mass_dossier["cases"]),
                    mantle_candidate_points=int(compare.sum()),below_dry_analogue_with_margin=int(below.sum()),
                    requiring_melt_or_composition_discrimination=int(compare.sum()-below.sum()),
                    excluded_mantle_points=int(mantle.sum()-compare.sum()),blank_pressure_beyond_GPa=p_max,
                    strata=strata,solid_admitted=False,
                    application="reservoir H has no depth partition or water activity; dry test does not certify actual local phase",
                    no_pure_liquid_as_mixture=True)


def run(output,raw,g43,dossier,r8,r10):
    comparison=read_new(raw)
    result=dict(Wei_R10_unchanged_sha256=digest(sealed(r10,"wei_adjudication_extrema.json",
                       "7d033ba70fdf039f4f351ca0e848390e52b03058456ca99999f7629406495d87")),
                published_liquid_ATI=comparison,separate_providers=["K14","Wei 2025","Zhai 2026","Dorogokupets","Wei ATI 2026"],
                core_all_path=False,mantle_shallow=shallow(g43,load(dossier)),mantle_deep=mantle_gate(r8),
                blocker="Require same-reference pure Fe/Ni hcp/bcc/fcc/liquid endpoints and phase-specific mixing free energies; ATI liquid point only",
                alternative="First obtain numerical pure endpoints and common PAW corrections, then qualify binary solid/liquid chemical potentials on the shared P/T grid; use separate Fe–light-element datasets only with verified common reference")
    output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")

if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:]))
