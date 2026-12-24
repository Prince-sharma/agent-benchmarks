#!/bin/bash
# Sample runs (one environment container at a time), then rebuild viewer data.
cd "$(dirname "$0")"
mkdir -p logs
run(){ echo "=== $1 $2 ==="; ./run.sh "$1" "$2" > "logs/$1_$2.log" 2>&1; grep -E "^\[[0-9:]+\] (Agent status|FINAL SCORE|ERROR|Done)" "logs/$1_$2.log"; }
if [ $# -gt 0 ]; then for pair in "$@"; do run ${pair%%:*} ${pair##*:}; done
else
  run 368 glm5.3
  run 16 sarvam-105b
  run 229 deepseekv4.1-flash-1017
fi
(cd archipelago/grading && uv run python ../../viewer/build.py 2>&1 | grep viewer)
