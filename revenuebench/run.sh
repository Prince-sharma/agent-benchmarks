#!/bin/bash
# Run RevBench task(s) with a Sarvam-hosted model through Harbor's terminus-2 agent.
#   ./run.sh <task> [model] [judge]      e.g. ./run.sh size-pipeline-coverage glm5.3
# Agent model talks to https://api.sarvam.ai/v2 (OpenAI-compatible). The judge (gpt-5.5 upstream)
# is replaced by a Sarvam model through the grader's JUDGE_BASE_URL / JUDGE_MODEL(S) hooks, reached through
# tools/judge_proxy.py (must be running on :8790; it only adds an output-token limit).
set -e
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TASK=$1; MODEL=${2:-glm5.3}; JUDGE=${3:-glm5.3}
KEY=$(grep '^sarvam_token_factory=' "$DIR/../.env" | cut -d= -f2-)
export OPENAI_API_KEY=$KEY JUDGE_API_KEY=$KEY JUDGE_BASE_URL=http://host.lima.internal:8790/v2 JUDGE_MODEL=$JUDGE
cd "$DIR"
DOCKER_CONTEXT=colima exec harbor run -c revbench_sarvam.yaml -p "RevBench/tasks/$TASK" \
  -a terminus-2 -m "openai/$MODEL" \
  --ak api_base=https://api.sarvam.ai/v2 \
  --ak 'model_info={"max_input_tokens":131072,"max_output_tokens":32768,"input_cost_per_token":0,"output_cost_per_token":0}' \
  --ak 'llm_call_kwargs={"max_tokens":32768}' \
  --ak store_all_messages=true \
  --ve "JUDGE_MODELS=@openai/$JUDGE" \
  --allow-agent-host api.sarvam.ai \
  -o jobs --job-name "${TASK}__${MODEL}" -n 1 -y "${@:4}"
