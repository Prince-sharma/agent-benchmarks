#!/bin/bash
# Sample runs: one task from each task family x two Sarvam-hosted models, LANES lanes in parallel (default 2).
#   settle-account-ownership  documents only (no CRM)                 revops   d3
#   size-pipeline-coverage    live CRM + large deal folder           revops   d4
#   run-discovery-and-demo    live CRM + simulated call + late msgs  sales-ae d3
#   [LANES=4] ./run_samples.sh [task:model ...]
cd "$(dirname "$0")"; mkdir -p logs
DS=deepseekv4.1-flash-1017
PAIRS=(${@:-settle-account-ownership:glm5.3 settle-account-ownership:$DS size-pipeline-coverage:glm5.3 size-pipeline-coverage:$DS run-discovery-and-demo:glm5.3 run-discovery-and-demo:$DS})
one(){ t=${1%%:*}; m=${1##*:}
  if grep -qs '"finished_at": "2' "jobs/${t}__${m}/result.json"; then echo "skip $1"; return; fi
  rm -rf "jobs/${t}__${m}"; echo "=== start $1 $(date +%T)"
  ./run.sh "$t" "$m" > "logs/${t}__${m}.log" 2>&1
  echo "=== done  $1 $(date +%T) reward=$(cat jobs/${t}__${m}/*/verifier/reward.txt 2>/dev/null)"; }
lane(){ for p in "$@"; do one "$p"; done; }
N=${LANES:-2}
for ((l=0; l<N; l++)); do L=(); for i in "${!PAIRS[@]}"; do (( i % N == l )) && L+=("${PAIRS[$i]}"); done; [ ${#L[@]} -gt 0 ] && lane "${L[@]}" & done; wait
