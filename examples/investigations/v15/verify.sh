#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -B author.py
python3 -B receiver.py
node --test statement.test.mjs
for suite in receiver premise impact measures; do
  sed "s@'\./measures.mjs'@'../v11/measures.mjs'@g;s@'\./impact.mjs'@'../v11/impact.mjs'@g" "../v11/$suite.test.mjs" | node --input-type=module -
done
python3 -B topology.py
node scope.mjs
