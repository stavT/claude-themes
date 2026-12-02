---
description: List themes or switch the active one
argument-hint: "[id|full|compact|minimal]"
allowed-tools: Bash(themes *)
---

<!-- themes-cli-command -->

The user wants the active CLI theme changed. Arguments: $ARGUMENTS

Run exactly one command and show its output:

- No arguments: `themes list`
- `full`, `compact`, or `minimal`: `themes banner` with that word
- Any other argument: `themes use` with that id

Leave persona off unless the user asks for it. Do not add any marketplace other than stavT/claude-themes.
