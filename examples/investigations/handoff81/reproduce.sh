#!/bin/sh
# Rebuild the study from submitted data. No reruns of model judgments.
set -eu
cd "$(dirname "$0")"
out=${1:?Pass an absolute path to a new directory}
case "$out" in /*) ;; *) echo "Output path must be absolute" >&2; exit 2;; esac
mkdir "$out"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export PYTHONDONTWRITEBYTECODE=1
python3 freeze.py
python3 prepare.py "$tmp/authors"
python3 dispatch.py "$tmp"
python3 dispatch.py "$tmp" --release
python3 brief.py "$tmp/plain" "$out"
python3 score.py "$out"
python3 -c "from prepare import check,here;check(here/'results/controls')"
node controls.mjs "$tmp" "$out" --score
python3 inspection.py "$tmp" "$out"
python3 workshop.py "$out/human"
python3 validate.py "$out"
python3 freeze.py
