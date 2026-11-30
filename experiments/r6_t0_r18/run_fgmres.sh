#!/usr/bin/env bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
suite="$repo/experiments/r6_t0_r18"
python=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
out=$(realpath -m "$1")
mkdir "$out"
saved=$("$python" "$suite/prepare_fgmres.py" "$out/src" "$2" "$3" "$4" "$5" "$6")
state=$(realpath "$repo/../ARCANA_ASPECT_TOOLS/udocker-state")
container=$(realpath "$state/containers/arcana-aspect-v310")/ROOT
sha256sum -c "$saved/runtime.sha" > "$out/runtime.log"
export PROOT_NO_SECCOMP=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sandbox=("$state/bin/proot-x86_64-4_8_0" -r "$container" -b /proc -b /dev -b "$out/src:/tmp" -b "$saved:/mnt" -b "$out:/results" -w /tmp)
timeout -k 5 120 taskset -c 4,20,36,52 "${sandbox[@]}" /usr/bin/cmake -S /tmp -B /tmp/build -DAspect_DIR=/home/dealii/aspect/build > "$out/configure.log" 2>&1
timeout -k 5 600 taskset -c 4,20,36,52 "${sandbox[@]}" /usr/bin/cmake --build /tmp/build --parallel 4 > "$out/build.log" 2>&1
"$python" - "$out" "$suite/solver_contract.json" "${sandbox[@]}" <<'PY'
import json,secrets,sys
from pathlib import Path
out,contract=map(Path,sys.argv[1:3])
pin=json.loads(contract.read_text())
environment=dict(PROOT_NO_SECCOMP="1", DISPLAY="", ARCANA_GAMG_MODES="6", ARCANA_PRIVATE_MODE_FILE="/tmp/modes.txt",
    OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1",
    OMPI_MCA_pml="ob1", OMPI_MCA_btl="self,vader", OMPI_MCA_btl_vader_single_copy_mechanism="none")
argv=["/usr/bin/taskset","-c","4,20,36,52",*sys.argv[3:],"/usr/bin/mpiexec",
      "--bind-to","none","--nooversubscribe","-np",str(pin["ranks"]),
      "/tmp/build/arcana_g49_solver","bounded_exact","/results/fgmres","solve"]
(out/"job.json").write_text(json.dumps(dict(case=str(out),tag=secrets.token_hex(32),argv=argv,
    environment=environment,timeout_s=pin["wall_s"],aggregate_pss_abort_bytes=pin["aggregate_pss_bytes"],
    host_available_floor_bytes=pin["minimum_host_available_bytes"],sample_interval_s=.2),indent=2))
PY
/usr/bin/python3 "$repo/experiments/r6_thermo_provider_pilot_v1/arcana_hpc_supervisor.py" --run "$out/job.json" > "$out/supervisor.log" 2>&1
