#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
python3 -B author.py
python3 -B receiver.py
python3 -B -m unittest test_opening
out=$(mktemp -d)
mkdir "$out/base"
trap 'for d in "$out/base" "$out"; do rm -f "$d/structure.json" "$d/witnesses.json" "$d/links.json" "$d/misses.json"; rmdir "$d"; done' EXIT
node ../qualification3000/paths.mjs "$out/base" >/dev/null
sed 's@../v11/@../v13/@g' ../qualification3000/paths.mjs | node --input-type=module - "$out"
python3 -B - "$out" <<'PY'
import sys,json
from pathlib import Path
from opening import DIGEST
dest=Path(sys.argv[1])
structure=json.loads((dest/'structure.json').read_bytes())
if structure['pin']!=DIGEST or structure['contexts']!=532 or structure['edges']!=1404 or json.loads((dest/'misses.json').read_bytes()):raise ValueError('structural failure')
for k in ('witnesses','links','misses'):
    if json.loads((dest/(k+'.json')).read_bytes())!=json.loads((dest/'base'/(k+'.json')).read_bytes()):raise ValueError('structural difference in '+k)
print('Identical structural results for both versions')
PY
# Run the parent tests against the local version, including all guard checks.
for suite in receiver premise; do
  sed "s@'\./measures.mjs'@'../v11/measures.mjs'@g" "../v11/$suite.test.mjs" | node --input-type=module -
done
