"""Instrument the paired R27-corrected diabatic window without changing evolution."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

from baseline import HERE, PARENT, read, sha

sys.path.insert(0, str(HERE.parent/"r6_t0_r27"))
from exo_correction import PARENT as SOURCE, R20, REPO, native, payload

PUMA_ONE = ("dp dmld dls dicec diced dsnow dsmelt dsndch dshfl dlhfl dshdt dlhdt "
            "devap dprl dprc dprs drunoff dtaux dtauy dust3 dz0 dalb drhs").split()
PUMA_TWO = ("dq dt du dv gtdt gqdt gudt gvdt dtdt dqdt dudt dvdt dswfl dlwfl dftu dftd "
            "dflux dcc dql dqsat dsalb st sq stp sqp stm sqm").split()
MODULES = {
    "radmod": {1: "gmu0 gmu1", 2: "dftu0 dftd0"},
    "seamod": {1: "dts dsst dqs cheata cpmea cprsa croffa ctauxa ctauya cust3a cshfla cshdta clhfla clhdta cswfla clwfla cts csst cmld cicec ciced csnow csmelt csndch"},
    "oceanmod": {1: "ysst"},
    "icemod": {1: "xicec xiced xsnow xsst xheat xaheat xoflux"},
}
INTS = "nstep nhcstp nstep1 naccuout nrestart naccua ncpl_atmos_ice nkits nrad nqspec".split()

# Call-site anchors are restricted to the named routines on the pinned sources.
HOOKS = {
    "plasim.f90": {
        "gridpointd": [("invlegd", "invlegd"), ("miscstep", "misc"), ("fluxstep", "flux"),
                       ("radstep", "radiation"), ("rainstep", "rain"), ("surfstep", "surface"),
                       ("carbonstep", "carbon"), ("hurricanestep", "hurricane")],
    },
    "surfmod.f90": {"surfstep": [("landstep", "land"), ("glacierstep", "glacier"), ("seastep", "sea")]},
    "seamod.f90": {"seastep": [("icestep", "ice")]},
    "icemod.f90": {"icestep": [("iceget", "iceget"), ("mkcflux", "ice_heat_flux"), ("mkice", "ice_thickness"),
                               ("mkicec", "ice_fraction"), ("oceanstep", "slab_ocean")]},
}


def trace_source():
    lines = ["      subroutine r28_trace(phase)", "      use pumamod",
             "      use seamod, only: naccua,ncpl_atmos_ice"]
    fields = {name: 1 for name in PUMA_ONE} | {name: 2 for name in PUMA_TWO}
    for module, ranked in MODULES.items():
        for rank, names in ranked.items():
            for name in names.split():
                lines.append(f"      use {module}, only: {name}")
                fields[name] = rank
    lines += ["      implicit none", "      character(len=*), intent(in) :: phase",
              "      character(len=32) :: label", "      integer :: io,nrng",
              "      integer, allocatable :: rng(:)", "      if (nstep /= 23200) return",
              "      call random_seed(size=nrng)", "      allocate(rng(nrng))",
              "      call random_seed(get=rng)",
              "      open(newunit=io,file='r26_r28_diabatic.bin',status='unknown',position='append', &",
              "           access='stream',form='unformatted')",
              "      label=phase", "      write(io) label, " + ",".join(INTS) + ", &",
              "           ndatim,nrng,"+str(len(fields)), "      write(io) rng"]
    for name, rank in fields.items():
        lines += [f"      label='{name}'",
                  f"      write(io) label,storage_size({name})/8,{rank},shape({name}),{name}"]
    return "\n".join(lines + ["      close(io)", "      end subroutine r28_trace", ""])


def instrument(code, routines):
    spans = {}
    lines = code.splitlines(keepends=True)
    for name, calls in routines.items():
        [start] = [i for i,line in enumerate(lines) if re.match(rf"\s*subroutine {name}\b", line, re.I)]
        stop = next(i for i in range(start+1,len(lines)) if re.match(r"\s*end(?:\s+subroutine\b|\s*$)", lines[i], re.I))
        for call, tag in calls:
            candidates = [i for i in range(start,stop) if re.search(rf"\bcall {call}\b", lines[i].split("!")[0], re.I)]
            if len(candidates) != 1:
                raise ValueError(f"{name}/{call} has {len(candidates)} source matches")
            [i] = candidates
            end = i
            while lines[end].split("!")[0].rstrip().endswith("&"):
                end += 1
            spans[i] = (end, tag)
    result = []
    i = 0
    while i < len(lines):
        if i not in spans:
            result.append(lines[i])
        else:
            end, tag = spans[i]
            result += [f"      call r28_trace('before_{tag}')\n", *lines[i:end+1],
                       f"      call r28_trace('after_{tag}')\n"]
            i = end
        i += 1
    return "".join(result)


def build(case):
    parent = PARENT/"work/exo_build"
    identity = read(parent/"build_identity.json")
    pins = identity["variants"]["traced"]
    if sha(parent/"traced/plasim.x") != pins["binary_sha256"] or any(
            sha(parent/"traced"/name) != digest for name,digest in pins["edited_source_sha256"].items()):
        raise ValueError("R27 source/binary identity mismatch")
    if subprocess.check_output(["gfortran","-dumpfullversion"], text=True).strip() != identity["compiler"]:
        raise ValueError("R27 compiler drift")
    tree = case/"traced"
    shutil.copytree(parent/"traced", tree)
    edits = {}
    for filename, routines in HOOKS.items():
        source = tree/filename
        before = sha(source)
        text = instrument(source.read_text(), routines)
        if filename == "plasim.f90":
            text = text.replace("         call gridpointd\n", "      call r28_trace('before_gridpointd')\n"
                "         call gridpointd\n      call r28_trace('after_gridpointd')\n")
            text += "\n" + trace_source()
        source.write_text(text)
        edits[filename] = {"before_sha256":before, "after_sha256":sha(source)}
    subprocess.run(["make","-j1","OCEANCOUP=cpl_stub","plasim.x"], cwd=tree, check=True)
    (case/"identity.json").write_text(json.dumps({"before":pins["binary_sha256"],"after":sha(tree/"plasim.x"),
        "physical_source_patch":pins["edited_source_sha256"]["glaciermod.f90"], "observation_edits":edits,
        "clock":23200, "call_hooks":HOOKS},indent=2)+"\n")


def run(case, arm):
    assert read(case.parent/"baseline.json")["R28_contract_sha256"] == sha(HERE/"contract.json")
    assert arm in ("continuous","resumed")
    parent = PARENT/"work"
    report = read(parent/"exo.json")
    build_root = case.parent/"exo_build_recovered"
    exe = build_root/"traced/plasim.x"
    if report["instrumentation"] != "PASS" or sha(exe) != read(build_root/"identity.json")["after"]:
        raise ValueError("Unbound corrected control or trace runtime")
    config = R20/"exo_native_NEW01/MOST_EXP_crashed"
    contract = read(HERE.parent/"r6_t0_r21/exo_contract.json")
    manifest = REPO.parent/"ARCANA_R6_T0_R20_DELIVERY_NEW01/extracted/R6_T0_P1R20_20261130_NEW01"
    if sha(manifest/"MANIFEST.json") != contract["parent_manifest_sha256"]:
        raise ValueError("R20 parent changed")
    payload(config,manifest,exe)
    restart = config/"MOST_REST.00000" if arm == "continuous" else parent/"exo_split_control/model/plasim_status"
    control = parent/f"exo_{arm}_control/model"
    if sha(restart) != sha(control/"plasim_restart"):
        raise ValueError("R27 control uses a different restart")
    native(case/"model",config,restart,exe,161 if arm=="continuous" else 1)


if __name__ == "__main__":
    if sys.argv[1] == "build":
        build(Path.cwd())
    else:
        run(Path.cwd(), sys.argv[1])
