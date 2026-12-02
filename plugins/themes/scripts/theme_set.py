#!/usr/bin/env python3
"""Switch a theme from the plugin checkout. No separate CLI install."""

import os
import sys
from pathlib import Path


def _repo_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "src" / "themes_cli").is_dir() and (parent / "pack").is_dir():
            return parent
    raise SystemExit(
        "Could not find the claude-themes files next to this plugin. "
        "Reinstall with: claude plugin marketplace add stavT/claude-themes"
    )


def main(argv: list[str] | None = None) -> int:
    root = _repo_root()
    sys.path.insert(0, str(root / "src"))
    from themes_cli.cli import main as themes_main

    args = list(sys.argv[1:] if argv is None else argv)
    home = os.environ.get("THEMES_HOME")
    prefix = ["--home", home] if home else []
    if not args:
        return themes_main(prefix + ["list"])
    word = args[0]
    if word in {"full", "compact", "minimal"}:
        return themes_main(prefix + ["banner", word])
    return themes_main(prefix + ["use", word])


if __name__ == "__main__":
    raise SystemExit(main())
