"""Numerical external slices, source licenses and a separated phase-gauge audit."""
from env import CON,Path,save
from iron import PHASES
import hashlib
import json
import sys
import numpy as np


def digest(path,algorithm):
    with path.open("rb") as f:
        return hashlib.file_digest(f,algorithm).hexdigest()


def paleos(path):
    md5=digest(path,"md5")
    if md5!="3b1db2ff38afa94c1f27ef1e98cd4e3f":
        raise ValueError("PALEOS_MD5")
    columns=np.dtype([(k,"f8") for k in ("P","T","rho","u","s","cp","cv","alpha","adiabat")]+[("phase","U22")])
    table=np.loadtxt(path,dtype=columns)
    p=np.unique(table["P"])
    t=np.unique(table["T"])
    table=table.reshape(len(p),len(t))
    reports=[]
    selected=[]
    for pref in (125e9,300e9,328.9e9,330e9):
        i=int(np.argmin(abs(p-pref)))
        j=int(np.argmin(abs(t-5200)))
        for ix in range(i-1,i+2):
            for jx in range(j-1,j+2):
                selected.append(table[ix,jx].item())
        row=table[i,j]
        ids=[table[i-1,j],table[i+1,j],table[i,j-1],table[i,j+1],row]
        same=len({x["phase"] for x in ids})==1 and row["phase"]!="unknown"
        def g(x):
            return x["u"]+x["P"]/x["rho"]-x["T"]*x["s"]
        def v(x):
            return 1/x["rho"]
        wp,ep,l,u,_=ids
        diagnostics={}
        if same:
            dp=ep["P"]-wp["P"]
            dt=u["T"]-l["T"]
            dgdP=(g(ep)-g(wp))/dp
            dgdT=(g(u)-g(l))/dt
            alpha=(v(u)-v(l))/dt/v(row)
            m=(v(u)-v(l))/dt
            n=(wp["s"]-ep["s"])/dp
            diagnostics=dict(V_relative=abs(dgdP/v(row)-1),entropy_relative=abs(-dgdT/row["s"]-1),
                             alpha_relative=abs(alpha/row["alpha"]-1),
                             Maxwell_relative=abs(m-n)/max(abs(m),abs(n),1e-20))
        transitions=[]
        for a,b in zip(table[i],table[i,1:]):
            if 2000<=a["T"]<=8000 and a["phase"]!=b["phase"]:
                T=.5*(a["T"]+b["T"])
                gap=(g(b)-b["s"]*(T-b["T"]))-(g(a)-a["s"]*(T-a["T"]))
                transitions.append(dict(bracket_K=[a["T"],b["T"]],phases=[a["phase"],b["phase"]],
                                        midpoint_taylor_gap_J_kg=gap,entropy_jump_J_kgK=b["s"]-a["s"]))
        reports.append(dict(P_Pa=p[i],T_K=row["T"],phase=row["phase"],rho=row["rho"],
                            same_phase=same,derivatives=diagnostics,phase_changes=transitions))
    return dict(md5=md5,sha256=digest(path,"sha256"),grid=[len(p),len(t)],
                actual_phase_labels=list(np.unique(table["phase"])),license="CC BY 4.0",
                selected_rows=selected,reports=reports,admitted_common_cross_phase_provider=False)


def li_scandolo():
    # Table S3 DP and DFT−DP pairs at unambiguous matched rows.
    nodes=[(300,6000,[-4468.9409,-4468.9548,-4468.9395],[.0025,-.0006,.0001]),
           (400,7000,[-4465.6895,-4465.7023,-4465.7018],[.0032,-.0021,-.0033])]
    out=[]
    for p,t,dp,df in nodes:
        corrected=np.array(dp)+df
        out.append(dict(P_GPa=p,T_K=t,phase_order=["fcc","hcp","liq"],
                        Gibbs_relative_hcp_J_mol=((corrected-corrected[1])*96485.33212).tolist()))
    return dict(source="10.5281/zenodo.13225019 Table S3",license="CC BY 4.0",rows=out,
                published_ICB_melting_K=6450,published_ICB_uncertainty_K=25,
                scope="reference contrasts only; sparse matched states cannot provide derivatives or new continuous Gibbs EOS")


def prepare_workbooks(src,dest):
    from openpyxl import load_workbook
    t=5881.504440065413
    p=328.9e9
    for i,(name,f) in enumerate(PHASES.items(),2):
        book=load_workbook(src/f"srep41863-s{i}.xlsx")
        sheet=book["PRESSURE calculation"]
        sheet["A18"]=t
        sheet["B18"]=f.state(p,t)["V"]*1e6
        book.save(dest/(name+".xlsx"))


def read_workbooks(dest):
    from openpyxl import load_workbook
    t=5881.504440065413
    p=328.9e9
    output={}
    for name,f in PHASES.items():
        sheet=load_workbook(dest/(name+".xlsx"),data_only=True)["PRESSURE calculation"]
        g,pbar=sheet["M18"].value,sheet["R18"].value
        if not isinstance(g,(int,float)) or not isinstance(pbar,(int,float)):
            output[name]={"status":"WORKSHEET_EVALUATION_FAILED","cached_G":g,"cached_Pbar":pbar}
            continue
        output[name]=dict(G_sheet_J_mol=g,G_code_J_mol=f.state(p,t)["G"],
                          relative_pressure_error=abs(pbar*1e5/p-1),
                          difference_J_mol=g-f.state(p,t)["G"])
    return output


if __name__=="__main__":
    action=sys.argv[1]
    if action=="prepare":
        prepare_workbooks(Path(sys.argv[2]),Path(sys.argv[3]))
    if action=="check":
        save(Path(sys.argv[3]),read_workbooks(Path(sys.argv[2])))
    if action=="tables":
        save(Path(sys.argv[3]),{"PALEOS":paleos(Path(sys.argv[2])),"Li_Scandolo":li_scandolo(),
                               "Wu_2025":{"source":"10.1063/5.0240471","melting_range_330GPa_K":[5965,6258],
                               "basis":"Bayesian recalibration of Dorogokupets formulation with hcp energy reference",
                               "posterior_and_redistribution_unverified":True,"provider_admitted":False}})
