#!/bin/bash
# Run an APEX-Agents task with a Sarvam model. See run_task.py for args.
set -e
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR/archipelago/agents"
exec uv run python "$DIR/run_task.py" "$@"
