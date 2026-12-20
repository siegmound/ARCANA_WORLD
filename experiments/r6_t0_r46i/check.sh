set -eu
dest=$1
mkdir "$dest"
bash ../ARCANA_R6_T0_R40_CONTINUATION_NEW01/work/regress.sh "$dest/suite" >"$dest/suite.log" 2>&1
grep '156 passed' "$dest/suite.log"
for test in tests/test_r44_restart_writer.py experiments/r6_t0_r45c/test_pack.py experiments/r6_t0_r46h/test_history.py;do
 name=$(basename "$test")
 python -m pytest -q -p no:cacheprovider --basetemp "$dest/$name" "$test" > "$dest/$name.log"
 tail -1 "$dest/$name.log"
done
python experiments/r6_t0_r44/verify_grouped_events.py "$F/guard-transfer" "$F" "$dest/events.json"
python experiments/r6_t0_r45c/view.py >"$dest/view.log" 2>&1
diff <(grep -E '^(R43V|R44_READY) ' "$H/view-before.log") <(grep -E '^(R43V|R44_READY) ' "$dest/view.log")
test "$(grep -Ec '^(R43V|R44_READY) ' "$dest/view.log")" = 18
echo PASS
