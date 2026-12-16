#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -B author.py
python3 -B receiver.py
node --test leads.test.mjs
sed "s@'./statement.mjs'@'../v15/statement.mjs'@g" ../v15/statement.test.mjs | node --input-type=module -
for suite in disclosure/claim custody/attachment reliability/timing; do
  sed "s@../../v15/@./@g;s@../../v9/@../v9/@g;s@../../v11/@../v11/@g;s@../../v10/@../v10/@g" "../qualification3000/$suite.test.mjs" | node --input-type=module -
done
for suite in receiver premise impact measures; do
  sed "s@'\./measures.mjs'@'../v11/measures.mjs'@g;s@'\./impact.mjs'@'../v11/impact.mjs'@g" "../v11/$suite.test.mjs" | node --input-type=module -
done
python3 -B topology.py
node scope.mjs
python3 -B trial/test_desk.py
