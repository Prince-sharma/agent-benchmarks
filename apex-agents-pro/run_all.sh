#!/bin/bash
# Every task in tasks.txt, in order, with one model. Finished runs are skipped, so it can be stopped and restarted.
# tasks.txt starts with one task per field, then one for every world not yet seen, then the rest.
#   ./run_all.sh                                       newest DeepSeek, all 100 tasks
#   MODEL=deepseekv4.1-flash-1017 TASKS="7f3af5ee" ./run_all.sh
#   LANES=4 APP_LANES=2    tasks at once: file-only worlds, and heavier worlds that run business apps
cd "$(dirname "$0")"; mkdir -p logs/claims
MODEL=${MODEL:-deepseekv4.1-flash-1214}; TASKS=${TASKS:-$(cut -c6-13 tasks.txt)}; MAX_GIB=${MAX_GIB:-5.6}
[ -n "$ADD" ] || rm -rf logs/claims/*__"$MODEL"   # ADD=1 adds lanes to a queue that is already running
rm -f logs/STOP
has_apps(){ python3 -c "import json,sys;sys.exit(not json.load(open('notes/worlds.json'))['$1']['apps'])"; }
room(){ docker stats --no-stream --format '{{.MemUsage}}' | awk -v m="$MAX_GIB" '{v=$1; if(v~/GiB/)s+=v; else if(v~/MiB/)s+=v/1024} END{exit !(s<m)}'; }
lane(){ # $1: apps or files
  for t in $TASKS; do
    if has_apps "$t"; then k=apps; else k=files; fi; [ $k = "$1" ] || continue
    run="${t}__$MODEL"
    ls jobs/"$run"/task-*/verifier/reward.json >/dev/null 2>&1 && continue
    pgrep -f "job-name $run " >/dev/null && continue
    [ -f logs/STOP ] && return
    mkdir "logs/claims/$run" 2>/dev/null || continue
    until room; do sleep 20; done
    [ -d "jobs/$run" ] && mv "jobs/$run" "jobs/$run.incomplete-$(date +%s)"
    from=$(($(wc -l < logs/usage.jsonl 2>/dev/null || echo 0) + 1))
    ./run.sh "$t" "$MODEL" > "logs/$run.log" 2>&1
    if tail -n +$from logs/usage.jsonl | grep "\"run\": \"$run\"" | grep -q '"status": 402'; then # out of credits: not a result. Stop every lane.
      touch logs/STOP; mv "jobs/$run" "jobs/$run.incomplete-credits-$(date +%s)"; echo "$(date +%H:%M) $run OUT OF CREDITS, queue stopped"; return
    fi
    echo "$(date +%H:%M) $run $(cat jobs/"$run"/task-*/verifier/reward.json 2>/dev/null || echo 'NO REWARD')"
  done
}
for ((l=0; l<${LANES:-4}; l++)); do lane files & sleep 3; done
for ((l=0; l<${APP_LANES:-2}; l++)); do lane apps & sleep 3; done; wait
