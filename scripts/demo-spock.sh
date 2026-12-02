#!/bin/bash
# Recorded by scripts/spock.tape. Uses the caller's HOME.
set -u
themes use spock
python3 - << 'PY'
import json
import os
from pathlib import Path
path = Path(os.environ["HOME"]) / ".themes" / "active.json"
doc = json.loads(path.read_text())
doc["banner"] = "minimal"
path.write_text(json.dumps(doc, indent=2) + "\n")
PY
printf '\n> How does the scanner sweep land?\n'
sleep 0.4
printf '✶  Considering the variables\n'
sleep 0.45
printf '✶  Checking the premise\n'
sleep 0.45
printf '✶  Sweeping the scanner\n'
sleep 0.35
printf 'pytest -q\n'
themes mood angry </dev/null
printf '%s' '{"cwd":"/tmp","context_window":{"used_percentage":12},"model":{"display_name":"Opus"}}' | "$HOME/.themes/statusline"
echo
sleep 0.6
printf 'The trace was one pixel off. Fixed.\n'
themes mood proud </dev/null
printf '%s' '{"cwd":"/tmp","context_window":{"used_percentage":12},"model":{"display_name":"Opus"}}' | "$HOME/.themes/statusline"
echo
