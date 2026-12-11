"""Instrument a private copy of the exact R20 T21/L10 serial build."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


POINTS = {
    # Anchors use the immutable R24 source map line numbers.
    414: ("after_atmos_read", False), 427: ("after_miscini", False),
    433: ("after_fluxini", False), 439: ("after_radini", False),
    445: ("after_carbonini", False), 451: ("after_rainini", False),
    457: ("after_surfini", False), 618: ("pre_adiabatic", True),
    624: ("after_adiabatic", False), 630: ("after_diabatic", False),
    657: ("after_spectral_filter", False), 658: ("after_accumulator", False),
    696: ("after_output_reset", False), 703: ("after_local_clock", False),
    765: ("before_restart_writer", True), 935: ("after_restart_writer", False),
}
SPECTRAL = ("sp", "sq", "st", "sz", "sd", "spm", "sqm", "stm", "szm", "sdm")
GRID = ("dp", "dq", "dt", "dicec", "diced", "dsnow", "dls", "dcc", "dql", "ysst", "xicec", "xiced", "xsnow")
UPDATES = ("spp", "sqp", "stp", "sdp", "szp", "spt", "sqt", "stt", "szt", "sdt",
           "dtdt", "dqdt", "aprl", "aevap", "aadt")
SHAPES = {key: 1 for key in ("sp", "spm", "dp", "dicec", "diced", "dsnow", "dls", "xicec", "xiced",
                            "xsnow", "spp", "spt", "aprl", "aevap")}
SHAPES.update({key: 2 for key in (*SPECTRAL, *GRID, *UPDATES) if key not in SHAPES})


def trace_source():
    lines = [
        "      subroutine r26_trace(phase)", "      use pumamod",
        "      use oceanmod, only: ysst", "      use icemod, only: xicec,xiced,xsnow",
        "      implicit none", "      character(len=*), intent(in) :: phase",
        "      character(len=32) :: label", "      integer :: io,nrng",
        "      integer, allocatable :: rng(:)",
        "      if (nstep < 23200 .or. nstep > 23201) return",
        "      call random_seed(size=nrng)", "      allocate(rng(nrng))",
        "      call random_seed(get=rng)",
        "      open(newunit=io,file='r26_trace.bin',status='unknown',position='append',access='stream',form='unformatted')",
        "      label=phase",
        "      write(io) label,nstep,nhcstp,nstep1,mstep,naccuout,nrestart,ndatim,nrng",
        "      write(io) rng",
    ]
    for name in (*SPECTRAL, *GRID, *UPDATES):
        lines += [f"      label='{name}'",
                  f"      write(io) label,storage_size({name})/8,{SHAPES[name]},shape({name}),{name}"]
    lines += ["      close(io)", "      end subroutine r26_trace", ""]
    return "\n".join(lines)


def edit_main(source):
    result = []
    anchors = {3248: ("pre_first_physics_tendency", True),
               3881: ("before_spectral_filter", True)}
    hooks = POINTS | anchors
    original = source.splitlines(keepends=True)
    for idx, line in enumerate(original, 1):
        if idx not in hooks:
            result.append(line)
            continue
        name, before = hooks[idx]
        if (idx == 3881 and "if (nkits == 0)" not in line.lower()) or (
                idx != 3881 and "call " not in line.lower() and idx != 703):
            raise ValueError(f"Trace hook no longer matches pinned source line {idx}")
        hook = f"      call r26_trace('{name}')\n"
        result.extend((hook, line) if before else (line, hook))
    return "".join(result) + "\n" + trace_source()


def edit_restart(source):
    # Instrument the successful read and actual write of each native typed
    # restart record, in the same routine and with its actual active shape.
    types = {
        "integer": ("kv", 1, "1,1"), "real": ("kv", 2, "1,1"),
        "array": ("pa(1:k1,:)", 2, "k1,k3"), "seed": ("ka(:)", 1, "n,1"),
    }
    for direction, file, unit in (("get", "r26_reads.bin", "nreaunit"),
                                  ("put", "r26_writes.bin", "nwriunit")):
        for kind, (data, type_id, dims) in types.items():
            pattern = rf"(      subroutine {direction}_restart_{kind}\(.*?      end subroutine {direction}_restart_{kind})"
            match = re.search(pattern, source, flags=re.DOTALL | re.I)
            if not match:
                raise ValueError(f"Missing typed restart hook {direction}/{kind}")
            body = match[0]
            # Read and write are native sequential I/O. Trace is an independent stream.
            if direction == "get":
                lines = [i for i in body.splitlines() if re.search(rf"read\s*\({unit}\)", i, re.I)]
            else:
                lines = [i for i in body.splitlines() if re.search(rf"write\s*\({unit}\)", i, re.I)]
                lines = lines[-1:]
            if len(lines) != 1:
                raise ValueError(f"Ambiguous record I/O {direction}/{kind}")
            body = body.replace("      use restartmod\n", "      use restartmod\n      integer :: r26unit\n"
                                "      character(len=16) :: r26name\n")
            hook = (f"\n      r26name=yn\n"
                    f"      open(newunit=r26unit,file='{file}',status='unknown',position='append', &\n"
                    "           access='stream',form='unformatted')\n"
                    f"      write(r26unit) r26name,{type_id},{dims},storage_size({data})/8,{data}\n"
                    "      close(r26unit)")
            source = source.replace(match[0], body.replace(lines[0], lines[0] + hook))
    return source


def build(dest, resume=False):
    repo = Path(__file__).resolve().parents[2]
    base = repo.parent / "ARCANA_WORLD_EVIDENCE/R6/R6_T0_P1R20_20261130_NEW01"
    parent = base / "private_runtime/exoplasim-3.4.2/exoplasim/plasim/bld"
    names = ("plasim.f90", "restartmod.f90", "plasimmod.f90", "oceanmod.f90", "icemod.f90", "makefile")
    pins = {name: sha(parent / name) for name in names}
    if pins["plasim.f90"] != "04fd8941a51b9b70cf07791b54bcde33d40deebf7e19d0e60c5eb053748b9129":
        raise ValueError("Pin drift for R24 source map")
    runtime = dest / "runtime"
    if not resume:
        shutil.copytree(parent, runtime)
    edits = {"plasim.f90": edit_main, "restartmod.f90": edit_restart}
    for name, patch in edits.items():
        path = runtime / name
        expected = patch((parent / name).read_text())
        if resume:
            if path.read_text() != expected:
                raise ValueError("Instrumented source drift during recovery")
        else:
            path.write_text(expected)
    # The archived T21 serial build used the compiled coupling stub.
    subprocess.run(["make", "-j1", "OCEANCOUP=cpl_stub", "plasim.x"], cwd=runtime, check=True)
    report = {"source_base_sha256": pins,
              "instrumented_source_sha256": {name: sha(runtime / name) for name in edits},
              "binary_sha256": sha(runtime / "plasim.x"),
              "compiler": subprocess.check_output(["gfortran", "-dumpfullversion"], text=True).strip(),
              "trace_endian": "little", "trace_real_bytes": 8, "trace_integer_bytes": 4,
              "phase_fields": [[name, SHAPES[name]] for name in (*SPECTRAL, *GRID, *UPDATES)]}
    (dest / "build_identity.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    build(Path(sys.argv[1]).resolve(), resume=True) if len(sys.argv) > 1 else build(Path.cwd())
