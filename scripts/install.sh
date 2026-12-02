#!/bin/sh
# Install the themes CLI for the current user.
# This script only installs the Python package and then runs `themes install`.
# It does not register a Claude Code marketplace. Those two commands are in the README.
# Read it before you pipe it to a shell.
set -eu

if [ "$(id -u)" -eq 0 ]; then
  echo "Run this as your user, not root." >&2
  exit 1
fi

echo "Installing stavT/claude-themes"

if [ "${THEMES_SKIP_TOOL_INSTALL:-}" = "1" ]; then
  echo "Skipping tool install because THEMES_SKIP_TOOL_INSTALL=1"
else
  if command -v uv >/dev/null 2>&1; then
    uv tool install "git+https://github.com/stavT/claude-themes@feat/cli-themes"
  elif command -v pipx >/dev/null 2>&1; then
    pipx install "git+https://github.com/stavT/claude-themes@feat/cli-themes"
  else
    echo "Install uv or pipx, then re-run this script." >&2
    echo "  curl -LsSf https://astral.sh/uv/install.sh | sh" >&2
    echo "  uv tool install git+https://github.com/stavT/claude-themes@feat/cli-themes" >&2
    exit 1
  fi
fi

if ! command -v themes >/dev/null 2>&1; then
  echo "themes is not on PATH after install." >&2
  exit 1
fi

themes install
echo "Next, in Claude Code:"
echo "  claude plugin marketplace add stavT/claude-themes"
echo "  claude plugin install themes@claude-themes"
echo "  /themes:theme jungle"
