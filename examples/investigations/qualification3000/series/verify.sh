#!/bin/sh
set -eu
umask 077
cd "$(dirname "$0")"
end="${1:-150}"
python3 -B ../evidence/test_desk.py
python3 -B ../../v16/trial/test_support.py
if [ "$#" = 2 ]; then
  test "$(basename "$2")" = "core-$end"
  python3 -B series.py finish "$2"
  python3 -B audit_series.py "$2"
  python3 -B adjudicate.py "$2"
  python3 -B comparisons.py "$end"
  if [ "$end" -ge 175 ]; then
    python3 -B surfaced.py "$2"
    python3 -B routes.py "$2"
    if [ "$end" -ge 200 ]; then python3 -B paired_answers.py "$2"; fi
    if [ "$end" -ge 250 ]; then python3 -B question_path.py "$2"; fi
    if [ "$end" -ge 225 ]; then
      python3 -B proof_work.py "$2"
      python3 -B result_tables.py "$end" --create
    fi
    if [ "$end" -ge 225 ]; then python3 -B proof_work.py "$2"; fi
  fi
fi
python3 -B test_replay.py "$end"
if [ "$end" -ge 200 ]; then python3 -B test_pairs.py; fi
if [ "$end" -ge 225 ]; then
  python3 -B test_proof_work.py
  python3 -B result_tables.py "$end"
fi
if [ -f "$end/test_interval.py" ]; then python3 -B "$end/test_interval.py"; fi
for test_file in "$end"/*.test.mjs; do
  if [ -f "$test_file" ]; then node "$test_file"; fi
done
(cd .. && python3 -B -m unittest test_gate test_qualification test_progressive)
