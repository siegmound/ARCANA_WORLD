"""Audit NEMO source semantics and exercise a standalone manufactured mass ledger."""
from dataclasses import dataclass, replace
import hashlib
import json
from pathlib import Path
import sys

import gsw

from baseline import HERE,PARENT,sha,read


@dataclass(frozen=True)
class Posting:
    transfer_id: str
    species: str
    donor: str
    recipient: str
    level: int
    phase: tuple
    applied_kg: float


def observer(state, donor, postings, contract, pressure):
    bound=contract["support"]
    if tuple(pressure)!=tuple(contract["declared_absolute_Pa_by_layer"]):
        raise ValueError("EOS_REFERENCE")
    if len({(p.transfer_id,p.species) for p in postings})!=len(postings):
        raise ValueError("DUPLICATE_SOURCE")
    if {p.species for p in postings}!={"water","reference_dissolved"}:
        raise ValueError("OMITTED_SPECIES")
    next_state=[dict(layer) for layer in state]
    next_donor=dict(donor)
    for p in postings:
        if p.recipient!=bound["physical_owner"] or p.donor!="weighed-boundary-reservoir" or p.level!=bound["top_level"]:
            raise ValueError("WRONG_OWNER")
        if p.phase!=tuple(bound["phase_s"]):
            raise ValueError("MISMATCHED_PHASE")
        if not 0<=p.applied_kg<=next_donor[p.species]:
            raise ValueError("REVERSED_OR_UNAVAILABLE_SOURCE")
        next_state[p.level][p.species]+=p.applied_kg
        next_donor[p.species]-=p.applied_kg

    thermodynamic=[]
    for layer,p in zip(next_state,pressure,strict=True):
        if any(m<0 for m in layer.values()):
            raise ValueError("NEGATIVE_COMPONENT")
        kg=sum(layer.values())
        sa=1000*layer["reference_dissolved"]/kg
        t=contract["temperature_C"]
        sea=(p-101325)/10000
        rho=float(gsw.rho_t_exact(sa,t,sea))
        v=float(gsw.gibbs(0,0,1,sa,t,sea))
        if abs(rho*v-1)>contract["EOS_specific_volume_relative_tolerance"]:
            raise ValueError("EOS_INCONSISTENT")
        thermodynamic.append({"mass_kg":kg,"SA_reference_g_kg":sa,"absolute_Pa":p,"density_kg_m3":rho,
                              "physical_solution_volume_m3":kg*v,"nominal_geometric_volume_m3":125.})
    return next_state,next_donor,thermodynamic


def audit():
    configuration=read(HERE/"contract_b.json")
    nemo=PARENT/"work/nemo_build/nemo/src/OCE"
    anchors={"DYN/sshwzv.F90":("zcoef = 0.5_wp * r1_rho0","emp_b(ji,jj) + emp(ji,jj)"),
             "TRA/trasbc.F90":("r1_rho0     * sfx(ji,jj)","pts(ji,jj,jk,jp_sal,Krhs)"),
             "TRA/traatf.F90":("ztc_a  = pt(ji,jj,jk,jn,Kaa) * ze3t_a","rn_Dt, 'TRA', pts, sbc_tsc, sbc_tsc_b"),
             "DOM/domvvl.F90":("SUBROUTINE dom_vvl_sf_update",)}
    identity={}
    for name,pins in anchors.items():
        path=nemo/name
        text=path.read_text()
        if not all(pin in text for pin in pins):
            raise ValueError(f"NEMO native source identity is unbound for {name}")
        identity[name]={"sha256":sha(path),"anchors":list(pins)}
    species=("water","reference_dissolved")
    state=[dict(zip(species,configuration["initial_layer_component_mass_kg"],strict=True)) for _ in range(3)]
    donor_before={"water":100.,"reference_dissolved":4.}
    pressure=configuration["declared_absolute_Pa_by_layer"]
    per_arm={}
    # Manufacturer-specified donor end readings, independent of receiver
    # updates. Analytic expected increments are separately frozen in JSON.
    weighed_donor_after={"zero":(100.,4.),"water":(25.,4.),"solution":(27.625,1.375)}
    for arm, final_weights in weighed_donor_after.items():
        postings=[Posting(arm,k,"weighed-boundary-reservoir","closed-column-25m2",0,(0,60),
                          donor_before[k]-weighed) for k,weighed in zip(species,final_weights,strict=True)]
        after,reservoir,eos=observer(state,donor_before,postings,configuration,pressure)
        received=[after[0][k]-state[0][k] for k in species]
        expected=configuration["expected_receiver_increment_kg"][arm]
        posting_error=[a-b for a,b in zip(received,expected,strict=True)]
        conservation=[sum(a[k] for a in after)+reservoir[k]-sum(a[k] for a in state)-donor_before[k] for k in species]
        if after[1:]!=state[1:] or max(map(abs,posting_error+conservation))>configuration["component_abs_tolerance_kg"]:
            raise ValueError("Manufactured component mass audit failed")
        per_arm[arm]={"before_kg_by_layer":state,"after_kg_by_layer":after,"measured_donor_end_kg":reservoir,
                      "applied_receipts":[p.__dict__ for p in postings],"received_kg":received,
                      "receipt_error_kg":posting_error,"conservation_error_kg":conservation,"EOS":eos}
    p=[Posting("negative",k,"weighed-boundary-reservoir","closed-column-25m2",0,(0,60),amount)
       for k,amount in zip(species,(72.375,2.625),strict=True)]
    negatives={"DUPLICATE_SOURCE":(p+[p[0]],pressure),"REVERSED_OR_UNAVAILABLE_SOURCE":([replace(p[0],applied_kg=-72.375),p[1]],pressure),
               "OMITTED_SPECIES":(p[:1],pressure),"WRONG_OWNER":([replace(p[0],recipient="ghost"),p[1]],pressure),
               "MISMATCHED_PHASE":([replace(p[0],phase=(60,120)),p[1]],pressure),
               "EOS_REFERENCE":(p,[101325,*pressure[1:]])}
    checked=[]
    for error,(postings, ps) in negatives.items():
        try:
            observer(state,donor_before,postings,configuration,ps)
        except ValueError as exc:
            if str(exc)==error:
                checked.append(error)
                continue
            raise
        raise ValueError(f"Missed negative {error}")
    return {"NEMO_Contract_A":"PASS_R27_CONTRACT_A_VOLUME_TRACER_ONLY",
            "NEMO_Contract_B":"BLOCKED_NO_NATIVE_COMPONENT_MASS_OR_MASS_FLUX",
            "standalone":"PASS_MANUFACTURED_DOUBLE_ENTRY_ONLY","native_runs":0,"P3":"BLOCKED", "GSW":gsw.__version__,
            "source":identity,"contract_sha256":sha(HERE/"contract_b.json"),
            "arms":per_arm,"negative_checks":checked,
            "suitability":{"NEMO":"Prognostic variable-volume free surface, conservative temperature and a salinity tracer. Surface source and filtering use reference density, including passive-tracer transport.",
                "diagnostic_density":"TEOS-10 computes physical density from a selected state. Multiplying density by Boussinesq geometry cannot recover an independently evolved conserved mass.",
                "standalone_adapter":"Qualified only for the manufactured double-entry protocol with one aggregate reference-composition dissolved constituent and explicit owner/phase and donor readings.",
                "native_admission_needed":"A solver or governed coupling interface that independently evolves solvent and every relevant actual solute species, with applied mass face/source receipts, time/filter provenance and a validated composition/EOS."}}


if __name__=="__main__":
    with Path(sys.argv[1]).open("x") as stream:
        json.dump(audit(),stream,indent=2,allow_nan=False)
        stream.write("\n")
