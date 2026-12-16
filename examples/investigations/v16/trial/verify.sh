#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -B test_desk.py
python3 -B test_support.py
if [ "$#" -eq 1 ]; then
  python3 -B scoring.py finish "$1"
  python3 -B diagnostics.py "$1"
  python3 -B support.py "$1"
  python3 -B disputes.py "$1"
fi
python3 -B test_replay.py
