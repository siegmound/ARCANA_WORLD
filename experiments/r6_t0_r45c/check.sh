set -eu
tag=$1
bash ../ARCANA_R6_T0_R40_CONTINUATION_NEW01/work/regress.sh "$W/tests-$tag" >"$W/regression-$tag.log" 2>&1
python -m pytest -q -p no:cacheprovider --basetemp "$W/writer-$tag" tests/test_r44_restart_writer.py >"$W/writer-$tag.log"
python experiments/r6_t0_r44/verify_grouped_events.py "$F/guard-transfer" "$F" "$W/events-$tag.json"
python experiments/r6_t0_r44/verify_latest_cached.py "$F/guard-transfer" "$F/launch_contract_v7.json" "$F/guard_audit.json" "$W/replay-$tag.json"
