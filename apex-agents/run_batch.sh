#!/bin/bash
# The 10-task varied sample with 3 models: one lane per model, each with its own container.
# Finished runs are skipped, so it can be stopped and started again.
#   ./run_batch.sh                                  all tasks, all models
#   TASKS="434 66" MODELS="glm5.3" ./run_batch.sh   a subset
cd "$(dirname "$0")"; mkdir -p logs
TASKS=${TASKS:-"434 156 378 318 418 474 177 66 354 389"}
MODELS=${MODELS:-"glm5.3 deepseekv4.1-flash-1214 deepseekv4.1-flash-1017"}
lane(){ # model port
  for t in $TASKS; do
    log="logs/${t}_$1.log"
    grep -q '\] Done ->' "$log" 2>/dev/null && continue
    ./run.sh "$t" "$1" --port "$2" > "$log" 2>&1
    echo "#$t $1: $(grep -E '^\[[0-9:]+\] (Agent status|FINAL SCORE|Skipping)' "$log" | cut -c12- | tr '\n' ' ')"
  done
}
port=8081
for m in $MODELS; do lane "$m" $port & port=$((port+1)); done
wait
