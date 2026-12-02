---
description: List themes or switch the active one
argument-hint: "[id|full|compact|minimal|restore]"
allowed-tools: Bash(python3 *)
---

<!-- themes-cli-command -->

The user wants the active theme changed. Arguments: $ARGUMENTS

Run exactly one command and show its output. Do not call a `themes` binary.

- No arguments: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/theme_set.py"`
- `full`, `compact`, or `minimal`: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/theme_set.py"` with that word
- `restore`: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/theme_set.py" restore`
- Any other argument: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/theme_set.py"` with that theme id

The script installs the theme files if they are missing. Show the restart line it prints. Leave persona off unless the user asks for it. Do not add any marketplace other than stavT/claude-themes.
