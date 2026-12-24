#!/bin/bash
# Run one APEX-Agents-Pro task with a Sarvam-hosted model, using the benchmark's own agent and grader.
#   ./run.sh 7f3af5ee deepseekv4.1-flash-1214 [job suffix] [extra harbor options...]
# The relay must be running:  python3 tools/relay.py &
set -e
cd "$(dirname "$0")"
T=$(cd dataset && ls -d task-"$1"* | head -1); MODEL=$2; SUFFIX=$3; shift $(( $# < 3 ? $# : 3 ))
[ -n "$T" ] && [ -n "$MODEL" ] || { echo "usage: ./run.sh <task prefix> <model> [suffix] [harbor options]"; exit 1; }
curl -sf http://127.0.0.1:8791/ >/dev/null || { echo "start the relay first: python3 tools/relay.py &"; exit 1; }
RUN="${T#task-}"; RUN="${RUN:0:8}__${MODEL}${SUFFIX}"
BASE=http://host.docker.internal:8791
export OPENAI_API_KEY=relay OPENAI_API_BASE="$BASE/agent/$RUN/v2" OPENAI_BASE_URL="$BASE/agent/$RUN/v2"
PYTHONPATH=dataset/agents exec harbor run -p "dataset/$T" \
  --agent-import-path react_toolbelt_harbor.agent:ReactToolbeltAgent \
  -m "openai/$MODEL" \
  --ak 'orchestrator_extra_args={"max_tokens": 131072}' \
  --ak 'agent_config={"context_window_tokens": 1048576}' \
  --agent-timeout-multiplier 2 \
  --ve OPENROUTER_API_KEY=relay --ve "OPENROUTER_API_BASE=$BASE/judge/$RUN/v2" \
  -o jobs --job-name "$RUN" -n 1 -y "$@"
