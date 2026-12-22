#!/bin/bash
# All 30 public tasks on each model, models in parallel. ./run_all.sh [repeat] [model ...]
cd "$(dirname "$0")"; mkdir -p logs; REP=${1:-1}; shift || true
MODELS=(${@:-glm5.3 deepseekv4.1-flash-1017 sarvam-105b})
for m in "${MODELS[@]}"; do ( s=$(date +%s); ./run.sh "$m" "$REP" > "logs/${m}_r$REP.log" 2>&1; echo "$m r$REP exit $? in $(( $(date +%s)-s ))s" ) & done; wait
