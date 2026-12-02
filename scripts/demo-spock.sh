#!/bin/bash
# Recorded by scripts/spock.tape. Uses the caller's HOME.
set -u
echo "$ themes use spock"
themes use spock
echo "$ themes banner minimal"
themes banner minimal
echo "--- premise failed ---"
themes mood angry </dev/null
printf '%s' '{"cwd":"/tmp","context_window":{"used_percentage":12},"model":{"display_name":"Opus"}}' | "$HOME/.themes/statusline"
echo
echo "--- result matches ---"
themes mood proud </dev/null
printf '%s' '{"cwd":"/tmp","context_window":{"used_percentage":12},"model":{"display_name":"Opus"}}' | "$HOME/.themes/statusline"
echo
echo "$ themes use jungle"
themes use jungle
