"""Audit fractional owned stocks and applied tendencies in the R34 Fortran fixture."""
from pathlib import Path
import math
import shutil
import subprocess
import sys

import numpy as np

from native_cases import CODE, REPO, read, sha, write
from coastal_exchange import R32

DT = 3600.
RATE = np.array([[2e-6, -1.5e-6], [175., -80.]])


def inputs():
    source = R32/"coastal_support.npz"
    parent = read(R32/"coastal.json")
    assert sha(source) == parent["coastal_support_sha256"]
    with np.load(source) as payload:
        radius = 6371000.
        area = np.column_stack((payload["land_wet_angle"],payload["cell_angle"]))*radius**2
    assert np.max(abs(area[:,:2].sum(axis=1)/area[:,2]-1)) <= 1e-5
    stock = area[:,None,:]*np.array([[.004,2.,18.],[1e5,2e5,1e6]])[None,:,:]
    rate = np.where(area[:,:2,None]>0,RATE.T,0.).transpose(0,2,1)
    return source, area, stock, rate


def marshal(path, area, stock, rate):
    np.column_stack((area,stock.reshape(-1,6),rate.reshape(-1,4),np.full(len(area),DT))).tofile(path)


def observe(work):
    work.mkdir()
    source, area, stock, rate = inputs()
    marshal(work/"input.bin",area,stock,rate)
    compiler = Path(shutil.which("gfortran")).resolve()
    exe = work/"fractional_exchange"
    args = ["-O2","-std=f2008","-fcheck=all","-Wextra",str(CODE/"fractional_exchange.f90"),"-o",str(exe)]
    p = subprocess.run([compiler,*args],text=True,capture_output=True,check=True)
    (work/"compiler.stderr").write_text(p.stderr)
    subprocess.run([exe,work/"input.bin",work/"output.bin"],check=True)
    bad_area = np.array([[0., 1., 1.]])
    marshal(work/"bad.bin",bad_area,np.zeros((1,2,3)),np.ones((1,2,2)))
    bad = subprocess.run([exe,work/"bad.bin",work/"bad-output.bin"],capture_output=True,check=False,text=True)
    (work/"bad.stderr").write_text(bad.stderr)
    assert bad.returncode == 5
    write(work/"runtime.json",{"compiler_sha256":sha(compiler),"compiler_version":subprocess.check_output([compiler,"--version"],text=True).splitlines()[0],
                               "source_sha256":sha(CODE/"fractional_exchange.f90"),"binary_sha256":sha(exe),
                               "negative_absent_owner_exit":bad.returncode,"input_sha256":sha(work/"input.bin"),
                               "output_sha256":sha(work/"output.bin")})


def audit(work):
    source, area, stock, rate = inputs()
    pin = read(work/"runtime.json")
    assert sha(work/"input.bin") == pin["input_sha256"] and sha(work/"output.bin") == pin["output_sha256"]
    assert pin["source_sha256"] == sha(CODE/"fractional_exchange.f90") and pin["negative_absent_owner_exit"] == 5
    raw = np.fromfile(work/"output.bin").reshape(len(area),10)
    final = raw[:,:6].reshape(-1,2,3)
    applied = raw[:,6:].reshape(-1,2,2)
    requested = (rate*area[:,None,:2])*DT
    implied = np.concatenate((-applied,applied.sum(axis=2)[:,:,None]),axis=2)
    scale = np.maximum(1.,np.abs(stock)+np.abs(implied))
    error = float(np.max(np.abs(final-stock-implied)/scale))
    total_scale = np.maximum(1.,stock.sum(axis=2))
    conserved = float(np.max(np.abs((final-stock).sum(axis=2))/total_scale))
    assert error <= 1e-14 and conserved <= 1e-14 and np.all(final>=0)
    assert np.allclose(applied[:,0,0],np.minimum(requested[:,0,0],stock[:,0,0]),rtol=1e-14,atol=0.)
    assert np.allclose(applied[:,0,1],np.maximum(requested[:,0,1],-stock[:,0,2]-applied[:,0,0]),rtol=1e-14,atol=0.)
    assert np.allclose(applied[:,1,0],np.minimum(requested[:,1,0],stock[:,1,0]),rtol=1e-14,atol=0.)
    assert np.allclose(applied[:,1,1],np.maximum(requested[:,1,1],-stock[:,1,2]-applied[:,1,0]),rtol=1e-14,atol=0.)
    # An equal-and-opposite reassignment can close the bulk inventory while
    # violating owner-level closure. Require independent checks on both.
    i = int(np.argmax(np.minimum(area[:,0],area[:,1])))
    shifted = final.copy()
    delta = stock[i,0,1]*.1
    shifted[i,0,:2] += [delta,-delta]
    assert np.max(abs((shifted-final).sum(axis=2))/total_scale) < 1e-14
    assert np.max(abs(shifted-stock-implied)/scale) > 1e-3
    traced = REPO.parent/"ARCANA_R6_T0_R29_DELIVERY_NEW01/work/exo_build_corrected/control"
    r31 = REPO.parent/"ARCANA_R6_T0_R31_DELIVERY_NEW01/fair-fresh-restore/R6_T0_P1R31_20261212_NEW01"
    inherited = read(r31/"climate.json")["native_reused_sources"]
    names = ("landmod.f90","seamod.f90","surfmod.f90")
    for name in names:
        assert sha(traced/name) == inherited[name]
    return {"verdict":"PASS_FRACTIONAL_FORTRAN_EXCHANGE_FIXTURE__NATIVE_EXOPLASIM_BLOCKED",
            "source_map_sha256":sha(source),"native_source_sha256":{n:inherited[n] for n in names},
            "native_surface_route":{"land":"landstep stores soil/snow and uses dls threshold",
             "ocean":"seamod is routed through binary dls; ocean/ice ownership remains one state per native grid cell",
             "atmosphere":"grid-box tendencies need both applied posts and separate radiative/storage terms before a physical run"},
            "source_grid":[64,128],"mixed_cells":int(np.count_nonzero(np.all(area[:,:2]>0,axis=1))),
            "binary_reassigned_m2":float(math.fsum(np.min(area[:,:2],axis=1))),
            "applied_water_kg_heat_J_by_owner":[[math.fsum(row) for row in q.T] for q in applied.transpose(1,0,2)],
            "owner_change_residual_relative":error,"whole_cell_residual_relative":conserved,
            "limited_land_water_posts":int(np.count_nonzero(requested[:,0,0]>applied[:,0,0])),
            "negative_absent_owner":"PASS","negative_owner_reallocation":"PASS",
            "provider_invocations":0,"runtime":pin}


if __name__ == "__main__":
    path = Path(sys.argv[2])
    if sys.argv[1] == "observe":
        observe(path)
    else:
        write(Path(sys.argv[3]),audit(path))
