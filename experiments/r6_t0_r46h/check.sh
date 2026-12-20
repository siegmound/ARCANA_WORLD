set -eu
tag=$1
export PYTHONPATH=$PWD/experiments/r6_t0_r45c:$PWD/experiments/r6_t0_r44:$PYTHONPATH
bash experiments/r6_t0_r45c/check.sh "$tag"
python -m pytest -q -p no:cacheprovider experiments/r6_t0_r45c/test_pack.py --basetemp "$W/format-$tag" > "$W/format-$tag.log"
python experiments/r6_t0_r45c/view.py >"$W/view-$tag.log" 2>&1
