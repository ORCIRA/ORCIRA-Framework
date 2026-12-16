#!/bin/sh
set -eu
cd "$(dirname "$0")"
umask 077
python3 -B -m unittest test_archive
if [ "$#" = 0 ]; then exit 0; fi
if [ "$#" != 1 ]; then echo 'Supply the absolute path of the private historical study.' >&2; exit 2; fi
python3 -B interim.py "$1"
python3 -B evaluate.py "$1"
python3 -B conflict.py "$1" Conflicts1 51 52
python3 -B conflict.py "$1" Conflicts2 53
python3 -B conflict.py "$1" Conflicts3 54
python3 -B conflict.py "$1" Conflicts4 55
python3 -B findings.py "$1"
python3 -B wording.py "$1"
cd ..
python3 -B -m unittest test_progressive test_gate test_qualification
