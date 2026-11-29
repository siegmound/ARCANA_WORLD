"""Audit checksummed numerical source data without fitting a substitute EOS."""
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

import numpy as np

def file_hash(path, method="sha256"):
    with path.open("rb") as source:
        return hashlib.file_digest(source, method).hexdigest()

def files(metadata, root):
    for entry in metadata["files"]:
        path = root / entry["key"]
        if path.stat().st_size != entry["size"] or file_hash(path, "md5") != entry["checksum"][4:]:
            raise ValueError("SOURCE_CHECKSUM:" + entry["key"])
        yield path

def finickel(metadata, root):
    report = {}
    for archive in files(metadata,root):
        if archive.suffix!=".zip":
            continue
        phases = {}
        with zipfile.ZipFile(archive) as source:
            for member in source.namelist():
                if not member.endswith(".csv"):
                    continue
                phase, pressure, temperature, *_ = member.split("/")
                rows = list(csv.DictReader(io.StringIO(source.read(member).decode("utf-8-sig"))))
                for row in rows:
                    record = (int(pressure[1:]),int(temperature[1:]),
                              float(row["x_Ni_in_nucleus_%"]),float(row["delta_mu_meV"]),
                              float(row["rho_l_A-3"]),float(row["rho_s_A-3"]))
                    if not all(np.isfinite(record)) or min(record[-2:])<=0:
                        raise ValueError("INVALID_NUCLEATION_RECORD")
                    phases.setdefault(phase,[]).append(record)
        report[archive.name] = {name:dict(rows=len(rows),pressures_GPa=sorted({v[0] for v in rows}),
                  temperatures_K=sorted({v[1] for v in rows}), ranges=np.stack([np.min(rows,axis=0),
                  np.max(rows,axis=0)]).tolist()) for name,rows in phases.items()}
    return dict(files=report,columns=["P_GPa","T_K","nucleus_atpct_Ni","driving_meV_atom","rho_liq_atom_A3",
                  "rho_solid_atom_A3"],energy_reference="relative driving force of metastable phases",
                K14_energy_bridge=None,full_path_admitted=False)

def rtpress(metadata, root):
    wanted = {"density_melt","heat_capacity_melt","thermal_exp_melt","adiabat_temp_grad_melt"}
    m = dict(metadata,files=[v for v in metadata["files"] if Path(v["key"]).stem in wanted])
    reports, data = {}, {}
    for path in files(m,root):
        raw = np.loadtxt(path)
        grid = raw.reshape(1000,1000,3)
        reports[path.name]=dict(sha256=file_hash(path),rows=len(raw),sentinels=int(np.sum(raw[:,2]<=1e-15)))
        data[path.stem] = grid
    density = data["density_melt"]
    if any(not np.array_equal(grid[:,:,:2], density[:,:,:2]) for grid in data.values()):
        raise ValueError("RT_PRESS_GRID")
    p,t = density[:,:,0],density[:,:,1]
    in_domain = (25e9<=p)&(p<=140e9)&(4000<=t)&(t<=6000)
    good = in_domain & np.logical_and.reduce([grid[:,:,2]>1e-15 for grid in data.values()])
    rho,cp,alpha,gradient = (data[name][:,:,2] for name in (
                                "density_melt","heat_capacity_melt","thermal_exp_melt","adiabat_temp_grad_melt"))
    drdp = np.diff(rho,axis=0)/np.diff(p,axis=0)
    negative = int(np.sum((drdp<=0)&good[1:]&good[:-1]))
    expected = alpha[good]*t[good]/(rho[good]*cp[good])
    delta = float(np.max(np.abs(expected/gradient[good]-1)))
    return dict(tables=reports,domain_rows=int(np.sum(in_domain)),valid_rows=int(np.sum(good)),
                nonpositive_density_derivatives=negative,max_adiabat_identity_relative=delta,
                passes_local_table_gate=bool(delta<=1e-4 and negative==0 and np.all(good[in_domain])),
                density_range_kg_m3=[float(min(rho[good])),float(max(rho[good]))],
                multicomponent_or_solidus_authority=False)

def run(out, data):
    src=out.parent
    # Fe archives and RTpress tables have a common retrieval root, plus the README.
    fe=finickel(json.loads((src/"zenodo.json").read_text()),data)
    liquid=rtpress(json.loads((src/"rtpress.json").read_text()),data)
    with out.open("x") as report:
        json.dump(dict(FeNi=fe,RTpress=liquid),report,indent=2,allow_nan=False)
        report.write("\n")

if __name__=="__main__":
    run(Path(sys.argv[1]),Path(sys.argv[2]))
