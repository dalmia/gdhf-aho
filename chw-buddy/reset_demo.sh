#!/usr/bin/env bash
# Put CHW Buddy back to the start-of-demo prompts (v0).
set -euo pipefail
cd "$(dirname "$0")"
: "${CALIBRATE_API_KEY:?set CALIBRATE_API_KEY}"
: "${CALIBRATE_AGENT_UUID:?set CALIBRATE_AGENT_UUID}"
cp versions/v0/system_prompt.md versions/v0/knowledge_base.md prompts/
python3 deploy.py --dir versions/v0
cat <<'EOF'
CHW Buddy is on v0. Still to do in the Calibrate app (see RUNBOOK.md):
- unlink Clinical accuracy, Safety, Simple language, Language match from CHW Buddy
- delete the demo tests and the labelling task
- set Simple language back to v1 as the live version
EOF
