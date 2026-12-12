"""Run the immutable R29 transfer polynomial after an isolated loader preflight."""
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys

from identity import CODE, PARENT, read, require, sha, write

sys.path.insert(0,str(CODE.parent/"r6_t0_r29"))
from aspect_native import container

BUILD=PARENT/"work/aspect_build_transfer_recovery"
FAILURE=PARENT/"work/aspect_native_transfer_1"
ENV=os.environ|{"PROOT_NO_SECCOMP":"1"}


def stage(case):
    pin=read(BUILD/"identity.json")
    assert pin["binary_sha256"]=="3da1d5e9aa039087d292a0515da2463111bf666ca5b8ba9be5825671135fc704"
    assert sha(CODE.parent/"r6_t0_r29/transfer_coupon.cc")==pin["source_sha256"]
    executable=case/"coupon"
    shutil.copy2(BUILD/"build/coupon",executable)
    assert os.access(executable,os.X_OK) and sha(executable)==pin["binary_sha256"]
    assert not (FAILURE/"coupon").stat().st_mode & 0o111 and sha(FAILURE/"coupon")==pin["binary_sha256"]
    return pin, executable


def preflight(case):
    pin,executable=stage(case)
    elf=subprocess.check_output(["readelf","-h","-l",executable],text=True)
    interpreter=re.search(r"Requesting program interpreter: ([^\]]+)",elf)[1]
    result=subprocess.check_output(container(case,[
        f"test -x /mnt/coupon && test -x {interpreter} && command -v mpirun && mpirun --version && ldd /mnt/coupon"
    ]),text=True,env=ENV)
    assert "not found" not in result and "Open MPI" in result
    (case/"elf.txt").write_text(elf)
    (case/"loader.txt").write_text(result)
    write(case/"preflight.json",{"verdict":"PASS","binary":pin,"interpreter":interpreter,
        "executable_mode":oct(stat.S_IMODE(executable.stat().st_mode)),
        "failed_R29_launch_sha256":sha(FAILURE/"RUN_EXIT.json"),"native_coupon_invocations":0})


def run(case):
    contract=require(case.parent,"WP2")
    pin,executable=stage(case)
    checked=read(case.parent/"transfer_loader_preflight/preflight.json")
    assert checked["verdict"]=="PASS" and checked["binary"]==pin
    assert checked["executable_mode"]==oct(stat.S_IMODE(executable.stat().st_mode))
    raw=subprocess.check_output(container(case,["mpirun --bind-to none -np 1 /mnt/coupon"]),text=True,env=ENV)
    (case/"native.txt").write_text(raw)
    n,du,dp,dg,iu,ip=map(float,raw.split())
    expected=(13/12,3/4)
    threshold=contract["gates"]["coupon_absolute"]
    passed=n==36 and max(du,dp,dg,abs(iu-expected[0]),abs(ip-expected[1]))<=threshold
    write(case/"report.json",{"verdict":"PASS_EXACT_MANUFACTURED_TRANSFER" if passed else "FAIL",
        "cells":[8,int(n)],"max_Q2_error":du,"max_Q1_error":dp,"max_Q1_constant_shift_defect":dg,
        "Q5_integrals":[iu,ip],"independent_exact_integrals":list(expected),"absolute_threshold":threshold,
        "build":pin,"R29_attempt":"FAIL_BEFORE_NATIVE_ENTRY_EXECUTABLE_MODE",
        "scope":"Exact spaces on a unit cube; nodal interpolation and gauge defect; Q5 moments."})


if __name__=="__main__":
    (preflight if sys.argv[1]=="preflight" else run)(Path.cwd())
