set -eu
run_pair() {
    taskset -c "$1" /usr/bin/time -v python "$E/replay.py" "$W/msrs_v2" "$2" "$W/successor-$2.json" >"$W/successor-$2.log" 2>&1
}
run_pair 0-23 0 & first=$!
run_pair 32-55 3 & second=$!
status=0
wait "$first" || status=1
wait "$second" || status=1
run_pair 0-23 24 & third=$!
run_pair 32-55 42 & fourth=$!
wait "$third" || status=1
wait "$fourth" || status=1
exit "$status"
