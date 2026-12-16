#!/bin/sh
set -eu
if [ "$#" -ne 5 ]; then
    echo "Supply the expansion, premises, opening, reconciliation and holds folders"
    exit 2
fi
cd "$(dirname "$0")"
umask 077
python3 -B -m unittest test_expansion test_results
python3 -B freeze.py "$1" "$2/intake" "$3"
python3 -B origins.py "$1" "$2/intake" "$4" "$5"
python3 -B resolve.py "$1" "$2/intake" "$4" verify
python3 -B reference.py "$1" verify
python3 -B review.py "$1" "$1" 21 22 23 24 25
python3 -B measures.py "$1" "$2/intake" "$4" "$5"
python3 -B diagnose.py "$1"
python3 -B gaps.py "$1" verify
python3 -B probe.py "$1" verify
