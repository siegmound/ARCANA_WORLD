"""Prepare and run the authorized NEMO Contract A on an isolated owned column."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys

from aspect_build import REPO, ROOT, TOOLS

HERE = Path(__file__).resolve().parent
R21 = REPO.parent / "ARCANA_WORLD_EVIDENCE/R6/R6_T0_P1R21_20261209_NEW01/private_runtime"
SRC = R21 / "nemo"
COMMIT = "5cf0c3d61b751a102fe9de9c8ffe61a7216946cc"
TOP = "tests/C1D_ASICS"
CFG = f"{TOP}/EXP00"
RHO0 = 1026.
ARMS = {"zero": (0., 0.), "water": (.05, 0.), "solution": (.05, .035)}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def proot(case, extra=()):
    return [str(TOOLS / "bin/proot-x86_64-4_8_0"), "-r", str(ROOT), "-b", "/dev", "-b", "/proc",
            "-b", f"{R21}:/mnt", "-b", f"{case}:/tmp", *extra, "-w", "/tmp"]


def run_proot(args):
    env = os.environ | {"PROOT_NO_SECCOMP": "1"}
    subprocess.run(args, env=env, check=True)


def smoke(case):
    r26 = json.loads((HERE.parent / "r6_t0_r26/receipt.json").read_text())["NEMO"]["artifact_sha256"]
    paths = {"nemo": SRC / "cfgs/PAPA_R21/BLD/bin/nemo.exe", "xios": R21 / "xios2/bin/xios_server.exe",
             "netcdf_C": R21 / "nc_install/lib/libnetcdf.so.19",
             "netcdf_Fortran": R21 / "ncf_install/lib/libnetcdff.so.7.1.0"}
    if any(digest(path) != r26[key] for key, path in paths.items()):
        raise ValueError("R26 historical runtime drift")
    shutil.copyfile(REPO / "experiments/r6_t0_r21/xios_abi.f90", case / "xios_abi.f90")
    run_proot(proot(case) + ["/bin/bash", "-ec", """
export LD_LIBRARY_PATH=/mnt/ncf_install/lib:/mnt/nc_install/lib
ldd /mnt/nemo/cfgs/PAPA_R21/BLD/bin/nemo.exe > nemo.loader
ldd /mnt/xios2/bin/xios_server.exe > xios.loader
if grep -q 'not found' nemo.loader xios.loader; then exit 6; fi
mpif90 -I/mnt/xios2/inc xios_abi.f90 -L/mnt/xios2/lib -lxios -L/mnt/nc_install/lib -lnetcdf -lstdc++ -o xios_abi
./xios_abi
"""])
    (case / "identity.json").write_text(json.dumps({"loader_abi": "PASS", "artifact_sha256": {
        key: digest(path) for key, path in paths.items()}, "native_model_launched": False}, indent=2) + "\n")


def replace(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"NEMO source anchor not unique: {old}")
    return text.replace(old, new)


def build(case):
    tree = case / "nemo"
    subprocess.run(["git", "clone", "--no-hardlinks", "--quiet", SRC, tree], check=True)
    subprocess.run(["git", "-C", tree, "checkout", "--detach", "--quiet", COMMIT], check=True)
    my = tree / TOP / "MY_SRC"
    path = my / "usrdef_nam.F90"
    text = path.read_text()
    for old, new in (("kpi = 1", "kpi = 3"), ("kpj = 1", "kpj = 3"), ("kpk = 75", "kpk = 4"),
                     ("ldIperio =  .TRUE.   ;   ldJperio = .TRUE.", "ldIperio = .FALSE. ; ldJperio = .FALSE.")):
        text = replace(text, old, new)
    path.write_text(text)
    path = my / "usrdef_hgr.F90"
    path.write_text(re.sub(r"= 100\.", "= 5._wp", path.read_text()))
    path = my / "usrdef_zgr.F90"
    text = path.read_text()
    i, j = text.index("      ! Build the vertical coordinate system"), text.index("   END SUBROUTINE usr_def_zgr")
    text = text[:i] + """      ! Three wet 5 m layers inside a dry closed collar.
      ld_zco = .TRUE.
      ld_zps = .FALSE.
      k_top = 1
      k_bot = 0
      k_bot((SIZE(k_bot,1)+1)/2,(SIZE(k_bot,2)+1)/2) = 3
      DO jk = 1, jpk
         pdepw_1d(jk) = 5._wp * (jk-1)
         pdept_1d(jk) = pdepw_1d(jk) + 2.5_wp
         pdepw(:,:,jk) = pdepw_1d(jk)
         pdept(:,:,jk) = pdept_1d(jk)
      END DO
      pe3t_1d = 5._wp
      pe3w_1d = 5._wp
      pe3t = 5._wp
      pe3u = 5._wp
      pe3v = 5._wp
      pe3f = 5._wp
      pe3w = 5._wp
      pe3uw = 5._wp
      pe3vw = 5._wp
""" + text[j:]
    path.write_text(text)
    usr = tree / "src/OCE/USR"
    text = (usr / "usrdef_istate.F90").read_text()
    i, j = text.index("      DO_3D("), text.index("   END SUBROUTINE usr_def_istate")
    (my / "usrdef_istate.F90").write_text(text[:i] + """      pts(:,:,:,jp_tem) = 10._wp * ptmask
      pts(:,:,:,jp_sal) = 34._wp * ptmask
""" + text[j:])
    text = (usr / "usrdef_sbc.F90").read_text()
    i, j = text.index("      INTEGER  ::   ji, jj"), text.index("   END SUBROUTINE usrdef_sbc_oce")
    (my / "usrdef_sbc.F90").write_text(text[:i] + """      INTEGER :: source_unit
      REAL(wp) :: total_flux, salt_fraction
      utau = 0._wp
      vtau = 0._wp
      taum = 0._wp
      wndm = 0._wp
      qns = 0._wp
      qsr = 0._wp
      emp = 0._wp
      sfx = 0._wp
      IF (kt == nit000) THEN
         OPEN(NEWUNIT=source_unit, FILE='forcing.bin', ACCESS='STREAM', FORM='UNFORMATTED', STATUS='OLD')
         READ(source_unit) total_flux, salt_fraction
         CLOSE(source_unit)
         ! Native published conventions: outward total solution mass
         ! equivalent and a separately prescribed inward solute flux in g.
         emp = -total_flux * ssmask
         sfx = 1000._wp * total_flux * salt_fraction * ssmask
      ENDIF
""" + text[j:])
    text = (tree / "src/OCE/step.F90").read_text()
    for label, anchor in ((0, "CALL ssh_nxt"), (1, "CALL tra_atf"),
                          (2, "IF(.NOT.ln_linssh) CALL dom_vvl_sf_update")):
        lines = [line for line in text.splitlines() if anchor in line]
        if len(lines) != 1:
            raise ValueError(f"Native phase anchor {anchor}")
        addition = f"      CALL r27_observe( kstp, Nbb, Nnn, Naa, {label} )"
        text = replace(text, lines[0], lines[0] + "\n" + addition if label == 2 else addition + "\n" + lines[0])
    idx = text.upper().rindex("END MODULE")
    text = text[:idx] + """
   SUBROUTINE r27_observe(kstep, kb, kn, ka, mark)
      USE oce, ONLY: ts, ssh, uu, vv
      USE par_oce, ONLY: jp_sal
      USE dom_oce, ONLY: e1e2t, e3t, tmask, umask, vmask
      USE sbc_oce, ONLY: emp, emp_b, sfx
      USE phycst, ONLY: rho0
      INTEGER, INTENT(IN) :: kstep, kb, kn, ka, mark
      INTEGER :: iu
      OPEN(NEWUNIT=iu, FILE='native.bin', ACCESS='STREAM', FORM='UNFORMATTED', STATUS='UNKNOWN', POSITION='APPEND')
      WRITE(iu) kstep, kb, kn, ka, mark, SHAPE(tmask), STORAGE_SIZE(rho0)/8
      WRITE(iu) rho0, e1e2t, tmask, umask, vmask, emp, emp_b, sfx
      WRITE(iu) ssh(:,:,kb), ssh(:,:,kn), ssh(:,:,ka)
      WRITE(iu) e3t(:,:,:,kb), e3t(:,:,:,kn), e3t(:,:,:,ka)
      WRITE(iu) ts(:,:,:,jp_sal,kb), ts(:,:,:,jp_sal,kn), ts(:,:,:,jp_sal,ka)
      WRITE(iu) uu(:,:,:,kn), vv(:,:,:,kn)
      CLOSE(iu)
   END SUBROUTINE r27_observe

""" + text[idx:]
    (my / "step.F90").write_text(text)
    shutil.copyfile(SRC / "arch/arch-arcana_r21.fcm", tree / "arch/arch-arcana_r27.fcm")
    finish_build(case, resume=False)


def finish_build(case, resume):
    tree = case / "nemo"
    if resume:
        first = tree / TOP / "MY_SRC/step.F90"
        updated = first.read_text()
        if "USE oce, ONLY: ts, ssh, jp_sal, uu, vv" in updated:
            updated = replace(updated, "USE oce, ONLY: ts, ssh, jp_sal, uu, vv",
                              "USE oce, ONLY: ts, ssh, uu, vv\n      USE par_oce, ONLY: jp_sal")
            first.write_text(updated)
        (tree / "tests/R27A/MY_SRC/step.F90").write_text(updated)
    my = tree / TOP / "MY_SRC"
    pin_files = {p.name: digest(p) for p in sorted(my.glob("*.F90"))}
    jobs = proot(case, ["-b", f"{tree}:/mnt/nemo"])
    selected = "./makenemo -a C1D_ASICS -n R27A -m arcana_r27 -j 16 del_key 'key_linssh'"
    run_proot(jobs + ["/bin/bash", "-ec",
        "export PERL5LIB=/mnt/fcm_perl; export LD_LIBRARY_PATH=/mnt/ncf_install/lib:/mnt/nc_install/lib;"
        "cd /mnt/nemo; " + selected])
    candidates = list(tree.glob("*/R27A/BLD/bin/nemo.exe"))
    if len(candidates) != 1:
        raise ValueError("Missing or ambiguous R27 NEMO binary")
    result = {"source_commit": COMMIT, "binary": str(candidates[0].relative_to(case)),
              "binary_sha256": digest(candidates[0]), "configuration_source_sha256": pin_files,
              "native_volume_only": True}
    (case / "identity.json").write_text(json.dumps(result, indent=2) + "\n")



def namelists(work):
    cfg = SRC / CFG
    values = {"nn_itend": "2", "nn_stock": "2", "nn_write": "2", "rn_bathy": "15.",
              "ln_linssh": ".false.", "rn_Dt": "60.", "ln_c1d": ".false.", "ln_tsd_init": ".false.",
              "ln_TEOS10": ".true.", "ln_EOS80": ".false.", "ln_SEOS": ".false.",
              "ln_glo_trd": ".false.", "nn_fsbc": "1", "ln_usr": ".true.", "ln_flx": ".false.",
              "ln_blk": ".false.", "nn_ice": "0", "nn_fwb": "0", "ln_ssr": ".false.",
              "ln_rnf": ".false.", "ln_dynspg_ts": ".false.", "ln_dynspg_exp": ".true.",
              "ln_hpg_sco": ".true.", "ln_hpg_zco": ".false.", "ln_zdfiwm": ".false.", "ln_traqsr": ".false.",
              "ln_bdy": ".false.", "ln_1st_euler": ".true."}
    body = (cfg / "namelist_cfg").read_text()
    ref = (cfg / "namelist_ref").read_text()
    for key, val in values.items():
        pattern = rf"(?im)^(\s*{key}\s*=)[^!\n/]+"
        body, count = re.subn(pattern, rf"\g<1> {val} ", body)
        if count == 0:
            ref, count = re.subn(pattern, rf"\g<1> {val} ", ref)
        if count != 1:
            raise ValueError(f"Ambiguous namelist option {key}")
    body = re.sub(r"(?ms)^&namzdf_iwm\b.*?^/[^\n]*\n", "", body)
    (work / "namelist_cfg").write_text(body)
    (work / "namelist_ref").write_text(ref)
    for path in cfg.glob("*.xml"):
        text = path.read_text()
        if path.name == "iodef.xml":
            text = text.replace('type="bool">true</variable>', 'type="bool">false</variable>', 1)
        if path.name == "file_def_nemo-oce.xml":
            text = re.sub(r'enabled="(?:\.TRUE\.|true)"', 'enabled=".FALSE."', text)
        (work / path.name).write_text(text)


def run(arm, work):
    build_root = work.parent / "nemo_build"
    pin = json.loads((build_root / "identity.json").read_text())
    path = build_root / pin["binary"]
    if digest(path) != pin["binary_sha256"]:
        raise ValueError("R27 NEMO identity drift")
    gate = json.loads((work.parent / "nemo_prelaunch_recovery.json").read_text())
    if gate["native_build_sha256"] != pin["binary_sha256"] or gate["verdict"] != "PASS_R27_CONTRACT_A_PRE_RUN_ONLY":
        raise ValueError("Missing or divergent prelaunch contract")
    namelists(work)
    if any(digest(work/name) != sha for name, sha in gate["namelists_sha256"].items()):
        raise ValueError("Native configuration changed after preflight")
    flux, fraction = ARMS[arm]
    (work / "forcing.bin").write_bytes(struct.pack("<2d", flux, fraction))
    cmd = proot(work, ["-b", f"{build_root / 'nemo'}:/mnt/nemo"]) + ["/bin/bash", "-ec",
        'export LD_LIBRARY_PATH=/mnt/ncf_install/lib:/mnt/nc_install/lib; '
        'exec mpirun --bind-to none --mca pml ob1 --mca btl self,vader '
        '--mca btl_vader_single_copy_mechanism none -np 1 "$1"', "r27",
        "/mnt/nemo/" + str(path.relative_to(build_root / "nemo"))]
    run_proot(cmd)
    if not (work / "native.bin").is_file() or (work / "ocean.output").read_text().count("E R R O R") > 0:
        raise ValueError("Native NEMO did not complete diagnostic phases")


if __name__ == "__main__":
    action = sys.argv[1]
    if action == "smoke":
        smoke(Path.cwd())
    elif action == "build":
        build(Path.cwd())
    elif action == "resume_build":
        finish_build(Path(sys.argv[2]).resolve(), resume=True)
    elif action == "preflight":
        namelists(Path.cwd())
    elif action in ARMS:
        run(action, Path.cwd())
    else:
        raise ValueError("Unknown NEMO action")
