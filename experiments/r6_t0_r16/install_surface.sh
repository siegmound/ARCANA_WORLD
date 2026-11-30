#!/usr/bin/env bash
set -euo pipefail
pin="$(dirname "$0")/surface_runtime.json"
folder="$1"
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
mkdir "$folder"
for package in fastscapelib gflex; do
    url=$(jq -r --arg p "$package" '.[$p].url' "$pin")
    sha=$(jq -r --arg p "$package" '.[$p].sha256' "$pin")
    wheel="$folder/${url##*/}"
    if copy=$(find /home/jlpfritas/.cache/pip -name "${url##*/}" -print -quit) && [[ -n "$copy" ]]; then
        cp "$copy" "$wheel"
    else
        curl -fLsS --max-time 45 "$url" -o "$wheel"
    fi
    printf '%s  %s\n' "$sha" "$wheel" | sha256sum -c -
    "$py" -m pip install --no-deps --no-index --disable-pip-version-check --target "$folder/install" "$wheel"
done
