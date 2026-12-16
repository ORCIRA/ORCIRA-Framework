#!/bin/sh
set -eu
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
if [ "$#" -ne 1 ]; then echo 'Pass one fresh output directory' >&2; exit 2; fi
mkdir "$1"
out=$(cd "$1" && pwd)
cd "$(dirname "$0")"
python3 -B author.py --check
node --test ./*.test.mjs
python3 -B trial/test_replay.py
python3 -B trial/score.py "$out"
node trial/crosscheck.mjs "$out/study.json"
