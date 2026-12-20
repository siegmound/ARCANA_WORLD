set -eu
export PYTHONPATH=$PWD/experiments/r6_thermo_provider_pilot_v1:$PWD/src:$PWD PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mapfile -t tests < experiments/r6_t0_r46i/regression.txt
python -m pytest -q -p no:cacheprovider --basetemp "$1" "${tests[@]}"
