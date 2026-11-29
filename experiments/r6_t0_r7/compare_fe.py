"""Cross-source pure hcp Fe comparison, with original phases left intact."""
import csv
import io
import json
from pathlib import Path
import sys
import zipfile

from r7_science import k14
from admission import load

PIN=load(Path(__file__).with_name("phase_comparison_pin.json"))["Fe_Zhai_K14"]

def run(archive,dest):
    observations={}
    with zipfile.ZipFile(archive) as source:
        for name in source.namelist():
            if not name.startswith("hcp/") or not name.endswith(".csv"):
                continue
            phase,p,t,*_=name.split("/")
            for r in csv.DictReader(io.StringIO(source.read(name).decode("utf-8-sig"))):
                observations.setdefault(int(t[1:]),[]).append(float(r["delta_mu_meV"]))
    assert 0<len(observations)<=PIN["max_temperatures"]
    comparison=[]
    for temp,source in sorted(observations.items()):
        p=PIN["pressure_GPa"]*1e9
        got=(k14.gibbs("Fe_liq",p,temp,"cold_ratio",40)
             -k14.gibbs("hcp",p,temp,"cold_ratio",40))/96.48533212
        average=sum(source)/len(source)
        error=abs(got/average-1.)
        comparison.append(dict(T_K=temp,simulated_range_meV_atom=[min(source),max(source)],
                               K14_meV_atom=got,relative_to_simulation_mean=error,
                               passes=bool(error<=PIN["relative_agreement_gate"])))
    with dest.open("x") as output:
        json.dump(dict(pure_Fe_hcp=comparison,bcc_comparable=False,alloy_bridge=False),output,indent=2)
        output.write("\n")

if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:]))
