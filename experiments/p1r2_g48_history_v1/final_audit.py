"""Verify retained operators, exact checkpoint recovery, and immutable parents."""
from common import CON, EV, OLD, ROOTS, CODE, bounded, sha, write
bounded()
import json
import subprocess
import sys
import numpy as np
from g48_geometry import mesh, basis, constraints
from history_store import Store, StoreError, digest

b = ROOTS["B"]
a = ROOTS["A"]
c = ROOTS["C"]
report = []
for i, size in enumerate([6,6,13,13,20,20],1):
    with np.load(b/"attempt01"/f"operator_{i:02}.npz") as z:
        D, H, T, w = (z[k] for k in ["D","H","T","wf"])
        perm = np.random.default_rng(i).permutation(len(w))
        # Same mathematical operator, partitioned face records in reordered chunks.
        assembled = sum(T[j].T @ (w[j,None]*H[j]) for j in np.array_split(perm,4))
        lift = np.linalg.norm(assembled-D)/max(np.linalg.norm(D),1.)
        state = z["state"]
        nv = len(z["A"])
        pressure = state[nv:nv+len(z["B"])]
        mult = state[nv+len(z["B"]):]
        gauge = z["B"].T@np.ones_like(pressure)+D.T@np.ones_like(mult)
        gauge_error = np.linalg.norm(gauge)/max(np.linalg.norm(z["K"]),1.)
        report.append({"operator":i,"cells":size,"reordered_partition_lift_relative":lift,
                       "joint_gauge_relative":gauge_error,"pass":max(lift,gauge_error)<=1e-10})
oriented = []
for size in [6,13,20]:
    cells = mesh(size)
    errors = []
    for i, first in enumerate(cells):
        for axis in range(3):
            for sign in [-1,1]:
                z = np.array([.271,-.413,.297])
                z[axis] = sign
                X,J = first.map(z[None,:])
                n = np.linalg.inv(J[0])[axis]*sign
                n /= np.linalg.norm(n)
                for j, other in enumerate(cells):
                    if i == j:
                        continue
                    u = other.inverse(X[0])
                    if u is None:
                        continue
                    edge = np.argmax(abs(u))
                    if abs(abs(u[edge])-1)>1e-9:
                        continue
                    _,JJ = other.map(u[None,:])
                    m = np.linalg.inv(JJ[0])[edge]*np.sign(u[edge])
                    m /= np.linalg.norm(m)
                    errors.append(np.linalg.norm(n+m))
                    break
    oriented.append({"cells":size,"paired_face_samples":len(errors),
                     "opposite_normal_defect":max(errors),
                     "pass":max(errors)<=1e-10})
write(b/"LIFT_AND_NORMAL_AUDIT.json",{"operators":report,"faces":oriented,
      "pass":all(x["pass"] for x in report+oriented),"MPI_invocations":0})

# Reuse the already committed stores and validate their original manifests.
for folder in sorted((c/"benchmark01").iterdir()):
    if not (folder/"catalog.sqlite").exists():
        continue
    s = Store(folder)
    m = json.loads(s.db.execute("SELECT meta FROM commits WHERE id='G15_checkpoint'").fetchone()[0])
    for name,h in m["source_manifest"]["files"].items():
        assert digest(s.get(m["entries"][name])[0])==h
    assert digest(s.get(m["entries"]["MANIFEST.json"])[0])==m["source_manifest_sha256"]
    s.db.close()
sys.path.insert(0,str(CODE.parent/"r6_thermo_provider_pilot_v1"))
import arcana_g47_archive as archive
pins = {**CON["parent_manifests"],"R6_G15R_CORRECTED_REGIONAL_20261128_NEW01":CON["G15R_manifest"]}
parents = []
for name,pin in pins.items():
    assert sha(EV/name/"MANIFEST.json")==pin
    parents.append(archive.verify(EV/name))
    print("PARENT_REVERIFIED",name,flush=True)
base = EV.parents[1]
assert sha(next(base.glob("ARCANA_UNIVERSE_CANON_v0_3_73*.zip")))==CON["canon_zip_sha256"]
source = base/"ARCANA_WORLD_R6_C11A_VERIFY.a7voPe"
assert subprocess.check_output(["git","-C",source,"rev-parse","HEAD"],text=True).strip()=="901cbb4a38916190df6a881bb561b6558dd997dd"
assert not subprocess.check_output(["git","-C",source,"status","--porcelain"])
for root in ROOTS.values():
    write(root/"POSTFLIGHT.json",{"parents":parents,"canon_zip_verified":True,
                                "frozen_SOURCE_clean":True,"native_ASPECT_calls":0,
                                "M01_calls":0,"regional_calls":0,"history_years_advanced":0})
