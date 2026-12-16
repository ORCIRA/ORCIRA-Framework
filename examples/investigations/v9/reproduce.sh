#!/bin/sh
# Run from the study bundle or framework, with Node 24 and Python 3.11+.
set -eu
if [ "$#" -ne 2 ]; then
  echo 'Usage: sh reproduce.sh NEW-OUTPUT-DIRECTORY INPUT-HISTORIES' >&2
  exit 2
fi
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
history=$(cd "$2" && pwd)
mkdir "$1"
out=$(cd "$1" && pwd)
cd "$(dirname "$0")"
python3 -B author.py --check
node --test ./*.test.mjs
node challenge.mjs --out="$out/checks"
node sweep.mjs "$out/complete" --exchange
python3 -B compact.py "$out/compact"
python3 -B legacy.py "$out/legacy" --expect d1a4a9c456cf8d101e1acef856345e8eaac430d5668b54c5c4bcc29986766372
python3 -B trial/study.py "$out/trial"
python3 -B replay.py "$history" "$out/replay"
node verify.mjs "$out/replay"
python3 -B inventory.py "$out"
