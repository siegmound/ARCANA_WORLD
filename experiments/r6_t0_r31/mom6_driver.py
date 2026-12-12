"""Use the standalone USER driver to stage two independently prescribed channels."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile

from geometry import ENV, container
from identity import CODE, FAIR, REPO, read, require, sha, write

FMS="2bccfd999178ad51e9e353bb10ab035e2486da68"
FMS_SHA="500c0bdfd9f14b06ed3254b308921a5a875579fb309d5f70f8b22c5d8fd3659b"
MOM="0400ee402bd428c4b91a802801c1ee6973c059ff"
MOM29=REPO.parent/"ARCANA_R6_T0_R29_DELIVERY_NEW01/work/mom6-source"
RUNTIME=REPO.parent/"ARCANA_WORLD_EVIDENCE/R6/R6_T0_P1R21_20261209_NEW01/private_runtime"
USER=Path("config_src/drivers/solo_driver/user_surface_forcing.F90")


def iso(case,shell,extras=()):
    cmd=container(case,[shell])
    idx=cmd.index("-w")
    cmd[idx:idx]=["-b",f"{RUNTIME}:/runtime"]
    for path,at in extras:
        cmd[idx:idx]=["-b",f"{path}:{at}"]
    return subprocess.check_output(cmd,env=ENV,text=True)


def dependencies(case):
    require(case.parent,"WP2")
    fms=case.parent/"fms-source/FMS-2bccfd.tar.gz"
    assert sha(fms)==FMS_SHA
    historical=read(CODE.parent/"r6_t0_r26/receipt.json")["NEMO"]["artifact_sha256"]
    paths={"netcdf_C":RUNTIME/"nc_install/lib/libnetcdf.so.19",
           "netcdf_Fortran":RUNTIME/"ncf_install/lib/libnetcdff.so.7.1.0"}
    for k,path in paths.items():
        assert sha(path)==historical[k]
    with tarfile.open(fms) as t:
        t.extractall(case,filter="data")
    script=f"""
export LD_LIBRARY_PATH=/runtime/ncf_install/lib:/runtime/nc_install/lib
gfortran --version | head -1
mpifort --showme:version
cmake -S FMS-{FMS} -B fms-build -DCMAKE_Fortran_COMPILER=mpifort -DCMAKE_C_COMPILER=mpicc -D32BIT=OFF -D64BIT=ON \
  -DNetCDF_Fortran_CONFIG_EXECUTABLE=/bin/false -DNetCDF_C_CONFIG_EXECUTABLE=/bin/false \
  -DNetCDF_Fortran_INCLUDE_FILE=/runtime/ncf_install/include/netcdf.mod \
  -DNetCDF_C_INCLUDE_FILE=/runtime/nc_install/include/netcdf.h \
  -DNetCDF_Fortran_LIBRARY=/runtime/ncf_install/lib/libnetcdff.so \
  -DNetCDF_C_LIBRARY=/runtime/nc_install/lib/libnetcdf.so -DCMAKE_BUILD_TYPE=Release
cmake --build fms-build --parallel 12
"""
    # Forward progress diagnostics instead of deferring them in memory.
    cmd=container(case,[script])
    idx=cmd.index("-w")
    cmd[idx:idx]=["-b",f"{RUNTIME}:/runtime"]
    subprocess.run(cmd,env=ENV,check=True)
    lib=case/"fms-build/libfms_r8.a"
    mods=case/"fms-build/include_r8/fms_mod.mod"
    assert lib.is_file() and mods.is_file()
    write(case/"identity.json",{"FMS_commit":FMS,"FMS_source_sha256":FMS_SHA,"FMS_archive_sha256":sha(lib),
        "FMS_module_sha256":sha(mods),"netcdf":{k:sha(path) for k,path in paths.items()},
        "compiler_identity":iso(case,"gfortran --version | head -1 && mpifort --showme:version").splitlines()})


def patch_driver(path):
    old=path.read_text()
    start=old.index("  ! Local variables",old.index("subroutine USER_buoyancy_forcing("))
    end=old.index("end subroutine USER_buoyancy_forcing",start)
    body="""  real :: rates(2)
  integer :: input_unit, output_unit, ios, i, j
  integer :: isd, ied, jsd, jed

  if (.not.CS%use_temperature .or. CS%restorebuoy) &
    call MOM_error(FATAL, "R31 USER requires thermodynamic, non-restoring source")
  open(newunit=input_unit,file='source_request.txt',status='old',action='read',iostat=ios)
  if (ios/=0) call MOM_error(FATAL, "R31 USER source file is missing")
  read(input_unit,*,iostat=ios) rates
  close(input_unit)
  if (ios/=0 .or. any(rates < 0.)) call MOM_error(FATAL, "R31 USER source values invalid")
  isd=G%isd ; ied=G%ied ; jsd=G%jsd ; jed=G%jed
  call safe_alloc_ptr(fluxes%evap,isd,ied,jsd,jed)
  call safe_alloc_ptr(fluxes%lprec,isd,ied,jsd,jed)
  call safe_alloc_ptr(fluxes%fprec,isd,ied,jsd,jed)
  call safe_alloc_ptr(fluxes%lrunoff,isd,ied,jsd,jed)
  call safe_alloc_ptr(fluxes%frunoff,isd,ied,jsd,jed)
  call safe_alloc_ptr(fluxes%vprec,isd,ied,jsd,jed)
  call safe_alloc_ptr(fluxes%sw,isd,ied,jsd,jed)
  call safe_alloc_ptr(fluxes%lw,isd,ied,jsd,jed)
  call safe_alloc_ptr(fluxes%latent,isd,ied,jsd,jed)
  call safe_alloc_ptr(fluxes%sens,isd,ied,jsd,jed)
  call safe_alloc_ptr(fluxes%salt_flux,isd,ied,jsd,jed)
  fluxes%evap=0. ; fluxes%fprec=0. ; fluxes%lrunoff=0. ; fluxes%frunoff=0. ; fluxes%vprec=0.
  fluxes%sw=0. ; fluxes%lw=0. ; fluxes%latent=0. ; fluxes%sens=0.
  fluxes%lprec=0. ; fluxes%salt_flux=0.
  open(newunit=output_unit,file='r31_user_source.txt',status='unknown',position='append',action='write')
  do j=G%jsc,G%jec ; do i=G%isc,G%iec
    fluxes%lprec(i,j)=rates(1)*US%kg_m2s_to_RZ_T*G%mask2dT(i,j)
    fluxes%salt_flux(i,j)=rates(2)*US%kg_m2s_to_RZ_T*G%mask2dT(i,j)
    write(output_unit,'(2I5,7ES26.17)') i,j,G%mask2dT(i,j),G%areaT(i,j)*US%L_to_m**2, &
         dt*US%T_to_s,fluxes%lprec(i,j)*US%RZ_T_to_kg_m2s,fluxes%salt_flux(i,j)*US%RZ_T_to_kg_m2s, &
         G%mask2dCu(i-1,j)+G%mask2dCu(i,j),G%mask2dCv(i,j-1)+G%mask2dCv(i,j)
  enddo ; enddo
  close(output_unit)
"""
    path.write_text(old[:start]+body+old[end:])
    return old


def build(case, continuation=False):
    require(case.parent,"WP2")
    old=read(FAIR/"mom6.json")
    archive=MOM29/"MOM6-source.tar.gz"
    assert sha(archive)==old["source_archive_sha256"] and old["source_revision"]==MOM
    deps=case.parent/"build_mom6_dependencies_bound"
    pin=read(deps/"identity.json")
    assert pin["FMS_commit"]==FMS
    if not continuation:
        with tarfile.open(archive) as t:
            t.extractall(case,filter="data")
    source=case/f"MOM6-{MOM}"
    path=source/USER
    before=old["source_paths"][str(USER)]["sha256"]
    if not continuation:
        assert sha(path)==before
        patch_driver(path)
    else:
        assert case.name=="build_mom6" and "r31_user_source.txt" in path.read_text()
    script=f"""
export LD_LIBRARY_PATH=/runtime/ncf_install/lib:/runtime/nc_install/lib
fms=/dependencies/fms-build
# MOM6 Autoconf expects the upstream Autotools library spelling.
test -r "$fms/libfms_r8.a" && test -r "$fms/include_r8/fms_mod.mod"
mkdir -p mom-link
test -e mom-link/libFMS.a || ln -s "$fms/libfms_r8.a" mom-link/libFMS.a
(cd MOM6-{MOM}/ac && autoreconf -I m4)
mkdir -p mom-build
cd mom-build
FC=mpifort FCFLAGS="-O1 -g0 -I$fms/include_r8 -I/runtime/ncf_install/include" \
LDFLAGS="-L/mnt/mom-link -L/runtime/ncf_install/lib -L/runtime/nc_install/lib" \
  ../MOM6-{MOM}/ac/configure --srcdir=../MOM6-{MOM} --with-driver=solo_driver
make -j12 all
"""
    cmd=container(case,[script])
    idx=cmd.index("-w")
    cmd[idx:idx]=["-b",f"{RUNTIME}:/runtime","-b",f"{deps}:/dependencies"]
    subprocess.run(cmd,env=ENV,check=True)
    candidates=[f for f in (case/"mom-build").glob("MOM6*") if f.is_file() and os.access(f,os.X_OK)]
    assert len(candidates)==1
    write(case/"identity.json",{"MOM6_commit":MOM,"MOM6_binary_sha256":sha(candidates[0]),
        "MOM6_binary_name":candidates[0].name,"USER_before_sha256":before,"USER_after_sha256":sha(path),
        "dependencies":pin,"core_untouched":True})


if __name__=="__main__":
    action=sys.argv[1]
    if action=="dependencies":
        dependencies(Path.cwd())
    elif action=="continue":
        build(Path(sys.argv[2]),continuation=True)
    else:
        build(Path.cwd())
