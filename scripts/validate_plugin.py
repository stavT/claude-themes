#!/usr/bin/env python3
"""Check marketplace.json and the themes plugin against the documented shape."""

import json
import re
import sys
from pathlib import Path

NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
ROOT = Path(__file__).resolve().parents[1]


def fail(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def main() -> int:
    marketplace = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
    if not NAME.match(marketplace.get("name", "")):
        fail("marketplace name is missing or invalid")
    owner = marketplace.get("owner") or {}
    if not owner.get("name"):
        fail("marketplace owner.name is required")
    plugins = marketplace.get("plugins") or []
    if len(plugins) != 1:
        fail("expected one plugin entry")
    entry = plugins[0]
    if not NAME.match(entry.get("name", "")):
        fail("plugin name is missing or invalid")
    source = entry.get("source")
    if not isinstance(source, str) or not source.startswith("./"):
        fail("plugin source must be a relative path starting with ./")
    plugin_root = (ROOT / source).resolve()
    manifest_path = plugin_root / ".claude-plugin" / "plugin.json"
    if not manifest_path.is_file():
        fail("plugin.json is missing")
    manifest = json.loads(manifest_path.read_text())
    if manifest.get("name") != entry["name"]:
        fail("plugin.json name must match the marketplace entry")
    command = plugin_root / "commands" / "theme.md"
    if not command.is_file() or "themes-cli-command" not in command.read_text():
        fail("slash command theme.md is missing")
    hooks = json.loads((plugin_root / "hooks" / "hooks.json").read_text())
    events = hooks.get("hooks") or {}
    for event in ("PostToolUse", "PostToolUseFailure", "Stop"):
        if event not in events:
            fail(f"hooks.json is missing {event}")
    for script in ("mood.py", "turn.py"):
        if not (plugin_root / "scripts" / script).is_file():
            fail(f"plugin script {script} is missing")
    print(f"{entry['name']}@{marketplace['name']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
