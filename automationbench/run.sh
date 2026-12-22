#!/bin/bash
# Run AutomationBench public tasks with a Sarvam-hosted model.
#   ./run.sh <model> [repeat] [tasks]     e.g. ./run.sh glm5.3
#                                              ./run.sh deepseekv4.1-flash-1017 2
#                                              ./run.sh glm5.3 test sales.calendly_buffer_enforcement
#   EFFORT=high ./run.sh sarvam-105b            -> runs/sarvam-105b-high/ (Sarvam's default for this model is low)
# No repeat -> r1. No tasks -> all 30. Output: runs/<model>/r<repeat>.json. An interrupted run resumes from its .ckpt.
set -e
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODEL=$1; REP=${2:-1}; TASKS=$3
OUT=$MODEL${EFFORT:+-$EFFORT}
MAXTOK=32768; [ "$MODEL" = sarvam-105b ] && MAXTOK=16384   # Sarvam caps output at 2,048 tokens unless a request sets a limit
export OPENAI_API_KEY=$(grep '^sarvam_token_factory=' "$DIR/../.env" | cut -d= -f2-)
mkdir -p "$DIR/runs/$OUT" "$DIR/logs"; cd "$DIR/AutomationBench"
exec uv run auto-bench --model "$MODEL" --base-url https://api.sarvam.ai/v2 --api chat_completions \
  --toolset api --max-steps 50 --max-concurrent "${CONCURRENCY:-10}" \
  --extra-body "{\"max_tokens\":$MAXTOK${EFFORT:+,\"reasoning_effort\":\"$EFFORT\"}}" ${TASKS:+--tasks "$TASKS"} \
  --export-json "$DIR/runs/$OUT/r$REP.json"
