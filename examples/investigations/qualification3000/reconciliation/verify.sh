#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c *.sha256
python3 -B audit16.py
python3 -B -m unittest test_review16
sh ../distinction/verify.sh
