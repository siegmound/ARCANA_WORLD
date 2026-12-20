#!/usr/bin/env bash
# From the root of a clean checkout, with a new scratch directory.
set -eu
dest=$1
mkdir "$dest"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$PWD/experiments/r6_thermo_provider_pilot_v1:$PWD/src:$PWD"
for phase in 31 33 34 35 36 37 38 39 40 40_continuation 41 42 43s 44 45c 46h; do
    export PYTHONPATH="$PWD/experiments/r6_t0_r$phase:$PYTHONPATH"
done
for test in tests/test_r44_restart_writer.py experiments/r6_t0_r45c/test_pack.py experiments/r6_t0_r46h/test_history.py experiments/r6_t0_r46i/test_index.py; do
    name=$(basename "$test")
    python -m pytest -q -p no:cacheprovider --basetemp "$dest/$name" "$test" > "$dest/$name.log"
    tail -1 "$dest/$name.log"
done
bash experiments/r6_t0_r46i/portable.sh "$dest/suite" > "$dest/suite.log"
grep '156 passed' "$dest/suite.log"
