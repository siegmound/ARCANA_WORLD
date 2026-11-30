"""Check the GSW temperature/pressure adapter on archived candidate endpoints."""
import json
from pathlib import Path
import sys

import gsw

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r12"))
from gravity import digest,load,sealed
R16="649fb382d8d37f60a156091a1da2b5a055241e2c6a5fd0881c1c7ae7c68fe235"
WHEEL="a67daf2fe608a8fbcc88b5aef962d1f6afe79a1af2d763e29f6bbfef051b096b"


def run(r16,wheel):
    if gsw.__version__!="3.6.23" or digest(wheel)!=WHEEL:
        raise ValueError("GSW_RUNTIME")
    data=load(sealed(r16,"bindings_final/gsw/result.json",R16))
    samples=[]
    for row in data["cases"]:
        sa=row["reference_SA_g_kg"]
        endpoint=row["spherical"]
        surface=endpoint["dry_air_at_sea_Pa"]
        for pressure in (101325.,surface,endpoint["deep_Pa"]):
            p=(pressure-101325.)/10000.
            t=280.-273.15
            ct=float(gsw.CT_from_t(sa,t,p))
            recovered=float(gsw.t_from_CT(sa,ct,p))
            # Verify density parity after the exact temperature round trip.
            rho_t=float(gsw.rho_t_exact(sa,t,p))
            rho_ct=float(gsw.rho_t_exact(sa,recovered,p))
            if abs(recovered-t)>1e-10 or abs(rho_ct/rho_t-1)>1e-10:
                raise ValueError("GSW_CONVERSION")
            samples.append(dict(dossier=row["case"],SA_g_kg=sa,absolute_Pa=pressure,sea_pressure_dbar=p,
                                CT_C=ct,in_situ_C=t,reconstructed_in_situ_C=recovered,
                                density_in_situ_kg_m3=rho_t,density_via_CT_roundtrip_kg_m3=rho_ct))
    return dict(SHA256=WHEEL, samples=samples, frozen_dossiers=6, GSW_inversions=0, GDH1_reapplied=False,
                domain="Existing R16 static endpoints and GSW conversion fixture at prescribed 280 K",
                thermal_provider_admitted=False)


if __name__=="__main__":
    r16,wheel,out=map(Path,sys.argv[1:])
    report=run(r16,wheel)
    with out.open("x") as stream:
        json.dump(report,stream,indent=2,allow_nan=False)
        stream.write("\n")
