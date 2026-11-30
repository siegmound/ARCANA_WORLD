#!/usr/bin/env bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
suite="$repo/experiments/r6_t0_r19"
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
out=$(realpath -m "$1")
r13=$(realpath "$4")
export PROOT_NO_SECCOMP=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
unset DISPLAY
"$py" "$suite/prepare_mpi.py" "$@"
state=$(realpath "$repo/../ARCANA_ASPECT_TOOLS/udocker-state")
container=$(realpath "$state/containers/arcana-aspect-v310")/ROOT
sha256sum -c "$r13/wip/pc_retry/runtime.sha" > "$out/runtime.log"
launcher=("$state/bin/proot-x86_64-4_8_0" -r "$container" -b /proc -b /dev -b "$out/src:/tmp" -w /tmp)
timeout -k 5 120 taskset -c 4,8,12,16 "${launcher[@]}" /usr/bin/cmake -S /tmp -B /tmp/build -DAspect_DIR=/home/dealii/aspect/build > "$out/configure.log" 2>&1
timeout -k 5 600 taskset -c 4,8,12,16 "${launcher[@]}" /usr/bin/cmake --build /tmp/build --parallel 4 > "$out/build.log" 2>&1
for cells in 62 496; do
    for rank in 1 2 4 8; do
        if [[ "$cells/$rank" == 496/4 ]]; then continue; fi
        casepath="$out/${cells}_${rank}"
        mkdir "$casepath"
        "$py" - "$casepath" "$suite/mpi_contract.json" "$out/$cells" "$rank" "${launcher[@]}" <<'PY'
import json,secrets,sys
from pathlib import Path
out,pin,inputs=map(Path,sys.argv[1:4])
rank=int(sys.argv[4])
cfg=json.loads(pin.read_text())
dims=json.loads((inputs/"layout.json").read_text())
env=dict(PROOT_NO_SECCOMP="1",DISPLAY="",ARCANA_GAMG_MODES="6",ARCANA_PRIVATE_MODE_FILE="/mnt/modes.txt",
         ARCANA_N=str(dims["n"]),ARCANA_NV=str(dims["nv"]),ARCANA_NP=str(dims["np"]),ARCANA_RANKS=str(rank),
         OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1",
         OMPI_MCA_pml="ob1",OMPI_MCA_btl="self,vader",OMPI_MCA_btl_vader_single_copy_mechanism="none")
argv=["/usr/bin/taskset","-c",",".join(map(str,cfg["ranks_cpu"][:rank])),*sys.argv[5:],
      "-b",f"{inputs}:/mnt","-b",f"{out}:/results","/usr/bin/mpiexec","--bind-to","core",
      "--nooversubscribe","-np",str(rank),"/tmp/build/arcana_g49_solver","bounded_exact","/results/fgmres","solve"]
(out/"job.json").write_text(json.dumps(dict(case=str(out),tag=secrets.token_hex(32),argv=argv,environment=env,
    timeout_s=cfg["wall_s_per_run"],aggregate_pss_abort_bytes=cfg["aggregate_pss_bytes"],
    host_available_floor_bytes=cfg["host_floor_bytes"],sample_interval_s=.2)))
PY
        /usr/bin/python3 "$repo/experiments/r6_thermo_provider_pilot_v1/arcana_hpc_supervisor.py" --run "$casepath/job.json" > "$casepath/supervisor.log" 2>&1 || true
    done
done
