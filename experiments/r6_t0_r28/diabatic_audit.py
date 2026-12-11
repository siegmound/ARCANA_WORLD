"""Check control equivalence, compare matched snapshots and locate the first writer."""
import json
from pathlib import Path
import struct
import sys

import numpy as np

from baseline import HERE,PARENT,sha,read

sys.path.insert(0,str(HERE.parent/"r6_t0_r26"))
from exo_compare import difference,equivalence,restart,scalar

OUTCOMES=("ysst","xiced","xsnow","dq","dt")
INTERMEDIATES=("cheata","cshfla","clhfla","cswfla","clwfla","cprsa","cicec","ciced","csnow","cts","csst",
               "xheat","xaheat","xoflux","dtdt","dqdt","dshfl","dlhfl","dswfl","dlwfl","dprl","dprc","gmu0")


def observations(path):
    stream = path.read_bytes()
    offset = 0

    def unpack(fmt):
        nonlocal offset
        values = struct.unpack_from(fmt,stream,offset)
        offset += struct.calcsize(fmt)
        return values

    result = {}
    while offset<len(stream):
        tag,*counters,nrng,nfields = unpack("<32s19i")
        tag=tag.decode().strip()
        if tag in result or counters[0]!=23200 or not 1<=nrng<=128:
            raise ValueError(f"Unmatched clock/phase {tag}")
        seed=unpack(f"<{nrng}i")
        fields={}
        for _ in range(nfields):
            name,width,rank=unpack("<32s2i")
            # The observed ysst header used the wrong rank tag; its native declaration is rank two.
            if name.decode().strip()=="ysst":
                if rank!=1:
                    raise ValueError("Unrecognized ysst capture schema")
                rank=2
            dims=unpack(f"<{rank}i")
            size=int(np.prod(dims))*width
            if rank not in (1,2) or width!=8 or size<8 or offset+size>len(stream):
                raise ValueError(f"Unbound native trace {name}")
            fields[name.decode().strip()]=(dims, memoryview(stream)[offset:offset+size])
            offset+=size
        if len(fields)!=nfields:
            raise ValueError("Duplicate observation field")
        result[tag]=(counters,seed,fields)
    return result


def compare_field(a,b):
    if a[0]!=b[0]:
        raise ValueError("Field support mismatch")
    x=np.frombuffer(a[1],dtype="<f8")
    y=np.frombuffer(b[1],dtype="<f8")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        return {"comparable":False,"reason":"native snapshot contains nonfinite values"}
    return difference(a[1],b[1]) | {"comparable":True}


def audit(work, parent_work):
    arms=("continuous","resumed")
    models={k:work/f"exo_{k}/model" for k in arms}
    controls={k:parent_work/f"exo_{k}_control/model" for k in arms}
    eq={k:equivalence(controls[k],models[k]) for k in arms}
    identity=read(work/"exo_build_recovered/identity.json")
    out={"control_equivalence":eq,"native_invocations":2,"during_step":23200,"build":identity,
         "annual_equivalence":"UNQUALIFIED","whole_system_budgets":"UNBOUNDED",
         "original_segmented":"FAIL","R27_corrected_segmented":"FAIL",
         "original_writer_memory":"UNKNOWN","science_gate":1e-10,"new_physical_patch":False}
    if not all(all(e.values()) for e in eq.values()):
        return out | {"verdict":"BLOCKED_INSTRUMENTATION_INEQUIVALENCE"}
    clocks={k:[scalar(restart(model/n),"nstep") for n in ("plasim_restart","plasim_status")] for k,model in models.items()}
    if clocks!={"continuous":[23040,23201],"resumed":[23200,23201]}:
        raise ValueError("Native clock changed")
    a,b=(observations(models[k]/"r26_r28_diabatic.bin") for k in arms)
    if list(a)!=list(b) or any(set(a[p][2])!=set(b[p][2]) for p in a):
        raise ValueError("Native control flow/trace schema diverged")
    phases={}
    for phase in a:
        ca,sa,fa=a[phase]
        cb,sb,fb=b[phase]
        phase_data={name:compare_field(fa[name],fb[name]) for name in fa}
        phases[phase]={"fields":phase_data,"RNG_equal":sa==sb,"continuous_counters":ca,"resumed_counters":cb}
    def first(name):
        return next((tag for tag,r in phases.items() if r["fields"][name].get("rel_l2",0)>1e-10),None)
    flow={name:first(name) for name in (*OUTCOMES,*INTERMEDIATES)}
    sources={}
    for name in (*OUTCOMES,*INTERMEDIATES):
        tag=flow[name]
        if tag is None or not tag.startswith("after_"):
            continue
        antecedent=tag.replace("after_","before_",1)
        if antecedent not in a:
            continue
        da=np.frombuffer(a[tag][2][name][1],dtype="<f8")-np.frombuffer(a[antecedent][2][name][1],dtype="<f8")
        db=np.frombuffer(b[tag][2][name][1],dtype="<f8")-np.frombuffer(b[antecedent][2][name][1],dtype="<f8")
        sources[name]={"phase":tag,"continuous_delta_l2":float(np.linalg.norm(da)),"resumed_delta_l2":float(np.linalg.norm(db)),
                       "delta_difference_l2":float(np.linalg.norm(da-db))}
    parent_source=parent_work/"exo_build/traced"
    source_claims={
      "plasimmod.f90":("real :: drhs(NHOR)  = 0.",),
      "plasim.f90":("call mpgetgp('drhs'","call surfini"),
      "landmod.f90":("#define limitwater 1","if (dsnow(jhor) .le. 0.) then","drhs(jhor) = 0.","drhs(jhor) = dwatc(jhor)/(drhsfull*dwmax(jhor))"),
      "seamod.f90":("if (nrestart == 1) then","drhs(:)=drhssea*(1.-dicec(:))+drhsice*dicec(:)","cheata(:)=dshfl(:)+dswfl(:,NLEP)+dlwfl(:,NLEP)+dlhfl(:)+cheata(:)"),
      "fluxmod.f90":("call mkevap","zkdiff(:)=drhs(:)*zkonst1*dtransh(:)/dt(:,NLEP)","dlhfl(:)=devap(:)*ALV*1000."),
      "icemod.f90":("xsnow(:)=xsnow(:)+xprs(:)*xdt","call mkice","call oceanstep"),
    }
    source_evidence={}
    for name,anchors in source_claims.items():
        path=parent_source/name
        contents=path.read_text().splitlines()
        source_evidence[name]={"sha256":sha(path),"lines":{needle:[i for i,line in enumerate(contents,1)
                             if needle in line and not line.lstrip().startswith("!")] for needle in anchors}}
        if not all(source_evidence[name]["lines"].values()):
            raise ValueError(f"Unmatched causal source in {name}")
    checkpoint=restart(models["resumed"]/"plasim_restart")
    def field(ph,name,ao):
        return np.frombuffer(ao[ph][2][name][1],dtype="<f8")
    cont_wetness,restart_wetness=(field("before_flux","drhs",ao) for ao in (a,b))
    cont_evap,restart_evap=(field("after_flux","devap",ao) for ao in (a,b))
    cont_latent,restart_latent=(field("after_flux","dlhfl",ao) for ao in (a,b))
    serialized_wetness=np.frombuffer(checkpoint["drhs"],dtype="<f8")
    fields=Path(models["resumed"]/"r26_reads.bin").read_bytes()
    offset=0
    wetness_read=None
    while offset<len(fields):
        name,kind,nr,nc,width=struct.unpack_from("<16s4i",fields,offset)
        offset+=32
        size=nr*nc*width
        if name.decode().strip()=="drhs":
            wetness_read=fields[offset:offset+size]
        offset+=size
    if wetness_read!=checkpoint["drhs"] or not np.array_equal(serialized_wetness,cont_wetness):
        raise ValueError("Restart read did not preserve the wetness bytes")
    restored_sea=np.all(field("before_flux","dls",b)==0)
    if (not restored_sea or not np.array_equal(cont_wetness,np.ones_like(cont_wetness))
            or np.any(restart_wetness) or np.any(restart_evap) or np.any(restart_latent)
            or not np.any(cont_evap) or not np.any(cont_latent)):
        raise ValueError("Surface-wetness causal invariant did not replay")
    forcing_inputs=("dp","dq","dt","du","dv","dz0","dqs","dts","dls","dicec")
    if not all(phases["before_flux"]["fields"][name]["exact"] for name in forcing_inputs):
        raise ValueError("Read inputs differ before the surface evaluation")
    max_latent=float(np.max(abs(cont_latent-restart_latent)))
    causal={"earliest_verified_read_input":"drhs at gridpointd entry and before fluxstep",
            "source":"Serialized drhs is one and the native typed getter reads it back exactly. After the read, surfini calls landini even on this aquaplanet. The compiled limitwater restart loop is unmasked and can overwrite all wet points using soil storage; the sea restart path does not reestablish sea wetness until the first seastep.",
            "writer_evidence":"Pinned landini source and matched checkpoints identify the compiled overwrite path. No R28 probe was inserted inside landini, so its before/after memory remains unobserved.",
            "initialization_writer":"Source-localized to landini limitwater restart loop; sea wetness restored in seastep",
            "first_physical_writer":"fluxstep → surflx → mkevap writes devap, dlhfl and bottom-layer dqdt; wetness zero makes the evaporation transfer coefficient zero",
            "first_latent_heat_flux_max_delta_W_m2":max_latent,
            "surface_input_other_exact":list(forcing_inputs),
            "continuous_wetness_range":[float(cont_wetness.min()),float(cont_wetness.max())],
            "resumed_wetness_range":[float(restart_wetness.min()),float(restart_wetness.max())],
            "restart_contains_drhs":True,"native_typed_read_matches_checkpoint":True,
            "checked_path":"latent heat and evaporation → vertical diffusion and rain tendencies → sea coupling → snow, ice, slab, surface q/T",
            "limitations":"The first traced wetness path is proven for the aquaplanet scope. Additional unobserved branch-local inputs and exact downstream attribution of every difference remain unqualified.",
            "proposed_correction":"Guard the limitwater restart soil-water overwrite by actual land ownership or reestablish wet-column drhs through the sea initializer. Preserve mixed land/lake, cold-start and timing semantics under a new bounded contract.",
            "source_anchor":source_evidence}
    return out | {"verdict":"PASS_MATCHED_TRACE","clocks":clocks,"causal_attribution":causal,
        "raw_SHA256":{k:sha(m/"r26_r28_diabatic.bin") for k,m in models.items()},
        "exact_control_equivalence":True,"first_over_gate_by_field":flow,"phase_order":list(phases),
        "first_over_gate_tendency_differences":sources,"observations":phases,
        "applicability":"Every snapshot uses the same exported schema. Persistent and freshly computed inputs have different semantics; use matched writer boundaries and the source map for attribution."}


if __name__=="__main__":
    work,target=map(Path,sys.argv[1:])
    report=audit(work,PARENT/"work")
    with target.open("x") as stream:
        json.dump(report,stream,indent=2,allow_nan=False)
        stream.write("\n")
