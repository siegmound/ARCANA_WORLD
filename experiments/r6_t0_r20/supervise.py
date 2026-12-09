"""Run one frozen FAIR provider budget through the qualified supervisor CLI."""
import json
from pathlib import Path
import secrets
import subprocess
import sys

HERE=Path(__file__).resolve().parent
SUP=HERE.parent/"r6_thermo_provider_pilot_v1/arcana_hpc_supervisor.py"


def run(out,budget,argv,extra=None):
    out.mkdir()
    env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONDONTWRITEBYTECODE":"1",
         "OPENBLAS_NUM_THREADS":"1","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1",
         "HOME":str(out),"TMPDIR":str(out)}
    env.update(extra or {})
    path=out/"job.json"
    job=dict(case=str(out),tag=secrets.token_hex(32), argv=["/usr/bin/taskset","-c",str(budget["cpu"]),*argv],
             environment=env,timeout_s=budget["wall_s"],aggregate_pss_abort_bytes=budget["aggregate_pss_bytes"],
             host_available_floor_bytes=budget["host_floor_bytes"],sample_interval_s=.1)
    path.write_text(json.dumps(job,indent=2))
    with (out/"supervisor.log").open("x") as stream:
        subprocess.run(["/usr/bin/python3",str(SUP),"--run",str(path)],check=True,stdout=stream,
                       stderr=subprocess.STDOUT,env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8"})
    return json.loads((out/"RUN_EXIT.json").read_text())


if __name__=="__main__":
    out,budget,*argv=sys.argv[1:]
    run(Path(out).resolve(),json.loads(Path(budget).read_text()),argv)
