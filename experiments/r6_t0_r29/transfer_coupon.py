"""Bound the separate exact-polynomial deal.II transfer fixture."""
import os
from pathlib import Path
import shutil
import subprocess
import sys

from baseline import HERE,sha,write,read
from aspect_native import container


def build(case):
    shutil.copyfile(HERE/"transfer_coupon.cc",case/"coupon.cc")
    (case/"CMakeLists.txt").write_text("""cmake_minimum_required(VERSION 3.13)
find_package(deal.II 9.6 REQUIRED)
deal_ii_initialize_cached_variables()
project(arcana_r29_transfer LANGUAGES CXX)
add_executable(coupon coupon.cc)
deal_ii_setup_target(coupon RELEASE)
""")
    subprocess.run(container(case,["cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build --parallel 1"]),
        env=os.environ|{"PROOT_NO_SECCOMP":"1"},check=True)
    write(case/"identity.json",{"binary_sha256":sha(case/"build/coupon"),"source_sha256":sha(case/"coupon.cc")})


def run(case):
    parent=case.parent/"aspect_build_transfer_recovery"
    pin=read(parent/"identity.json")
    assert pin["binary_sha256"]==sha(parent/"build/coupon")
    shutil.copy2(parent/"build/coupon",case/"coupon")
    raw=subprocess.check_output(container(case,["mpirun --bind-to none -np 1 ./coupon"]),
         text=True,env=os.environ|{"PROOT_NO_SECCOMP":"1"})
    n,du,dp,dg,iu,ip=map(float,raw.split())
    expected=(13/12,3/4)
    threshold=1e-12
    passed=n==36 and max(du,dp,dg,abs(iu-expected[0]),abs(ip-expected[1]))<=threshold
    write(case/"report.json",{"verdict":"PASS_EXACT_MANUFACTURED_TRANSFER" if passed else "FAIL",
        "cells":[8,int(n)],"max_Q2_error":du,"max_Q1_error":dp,"max_Q1_constant_shift_defect":dg,
        "Q5_integrals":[iu,ip],"independent_exact_integrals":list(expected),"absolute_threshold":threshold,
        "scope":"Two exact polynomial spaces on the unit cube. Physical fields and geological conservation remain separate.",
        "build":pin})


if __name__=="__main__":
    (build if sys.argv[1]=="build" else run)(Path.cwd())
