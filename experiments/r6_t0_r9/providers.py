"""Model-specific anchors with strict region/quantity semantics."""
import json
from pathlib import Path
import shutil
import sys
from zipfile import ZipFile

import numpy as np
from layers import digest

HERE=Path(__file__).resolve().parent
P=json.loads((HERE/"core_pin.json").read_text())

def wei(phase,x,p,t):
    lo,hi=P["Fe_rich_x_Ni"]
    if not (lo<=x<=hi and p==P["Wei_anchor_P_Pa"] and t==P["Wei_anchor_T_K"]):
        raise ValueError("WEI_ANCHOR_DOMAIN")
    series=P["mixing_enthalpy_coefficients_meV_atom"][phase]
    return x*(1-x)*sum(float(k)*(1-2*x)**int(n) for n,k in series.items())

def run(out,raw,r8):
    ea=raw/"Fe-Ni.eam.fs"
    if digest(ea)!=P["EAM_sha256"]: raise ValueError("EAM_IDENTITY")
    with ea.open() as f:
        first=[next(f).strip() for _ in range(5)]
    if first[3].split()!=["2","Fe","Ni"]: raise ValueError("EAM_ELEMENTS")
    w=raw/"Wei2025_supplement.zip"
    with ZipFile(w) as z:
        if z.testzip() or "sciadv.adu1998_sm.pdf" not in z.namelist():
            raise ValueError("WEI_SUPPLEMENT")
    verified=json.loads((r8/"MANIFEST.json").read_text())["files"]
    mask=r8/"RTpress_domain.npz"
    if digest(mask)!=verified[mask.name]: raise ValueError("RTPRESS_IDENTITY")
    with np.load(mask) as z:
        coverage={"total":int(z["interpolation_cells"].size),"valid":int(z["interpolation_cells"].sum())}
    cases=[dict(x=x,enthalpy={k:wei(k,x,323e9,6000.) for k in P["mixing_enthalpy_coefficients_meV_atom"]})
           for x in (0.,.05,.10,.15,.2)]
    difference=cases[2]["enthalpy"]["hcp"]-cases[2]["enthalpy"]["bcc"]
    data=dict(Wei=dict(sha256_archive=digest(w),sha256_supplement=digest(raw/"Wei2025_supplement.pdf"),
                      scope="mixing enthalpy anchor 323 GPa/6000 K, without complete Gibbs/P-T derivatives",
                      hcp_minus_bcc_meV_at_10atpct=difference,passes_anchor_17_meV=abs(difference-17)<2,
                      cases=cases),
              EAM=dict(revision=P["EAM_revision"],sha256=digest(ea),source=P["EAM_source"],grid=first[4].split(),
                       licence=P["EAM_license"],installed=shutil.which("lmp"),
                       read_only_acquisition=True,execution_count=0,
                       identity_relative_to_Zhai="independent Sun 2024, different revision"),
              full_hot_core_EOS=False,
              mantle=dict(RTpress_cells=coverage,sha256=digest(mask),phase_classifier="UNKNOWN across unmatched composition",
                          join_status="blocked: missing common Gibbs/endmembers and saturated volatile composition",
                          use_invalid_cell_as_phase=False),
              previous_K14_Zhai_controls_reexecuted=0)
    with out.open("x") as f: json.dump(data,f,indent=2,allow_nan=False);f.write("\n")
if __name__=="__main__":
    run(*(Path(x) for x in sys.argv[1:]))
