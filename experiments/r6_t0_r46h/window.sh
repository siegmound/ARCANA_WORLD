set -eu
root=$1
target=$2
dest=$3
mkdir "$dest"
core=0
pids=()
for m in nominal lower_viscosity upper_viscosity;do
 taskset -c "$core-$((core+7))" python experiments/r6_t0_r46h/sparse_query.py "$root" "$target" "$m" >"$dest/$m.log" 2>&1 &
 pids+=("$!")
 core=$((core+8))
done
for pid in "${pids[@]}";do wait "$pid";done
