#!/bin/bash
# Re-grade a finished documents-only trial (no CRM, no message service) from its saved /app/output,
# using the task's own tests/ and the task's own image. Writes verifier/grading_report.json + reward.txt
# (the previous ones are kept as *.orig).
#   tools/regrade_docs.sh jobs/<job>/<trial> [judge-model]
set -e
TRIAL=$(cd "$1" && pwd); JUDGE=${2:-glm5.3}
DIR="$(cd "$(dirname "$0")/.." && pwd)"
TASK=$(basename "$TRIAL"); TASK=${TASK%%__*}
KEY=$(grep '^sarvam_token_factory=' "$DIR/../.env" | cut -d= -f2-)
IMG=$(docker --context colima images --format '{{.Repository}}' | grep "^${TASK}__.*env-main$" | head -1)
[ -n "$IMG" ] || { echo "no image for $TASK"; exit 1; }
V="$TRIAL/verifier"; mkdir -p "$V"
for f in grading_report.json reward.txt; do [ -f "$V/$f" ] && [ ! -f "$V/$f.orig" ] && cp "$V/$f" "$V/$f.orig"; done
docker --context colima run --rm --entrypoint python3 \
  -v "$DIR/RevBench/tasks/$TASK/tests:/tests:ro" \
  -v "$TRIAL/artifacts/app/output:/app/output:ro" \
  -v "$V:/logs/verifier" \
  -e JUDGE_API_KEY="$KEY" -e JUDGE_BASE_URL=http://host.lima.internal:8790/v2 -e JUDGE_MODEL="$JUDGE" \
  "$IMG" /tests/grader.py | tail -20
echo "reward: $(cat "$V/reward.txt")"
