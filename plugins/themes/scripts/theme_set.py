#!/usr/bin/env python3
"""Switch a theme from the plugin. No separate CLI install."""

import os
import sys

import bootstrap


def main(argv: list[str] | None = None) -> int:
    bootstrap.prepare()
    from themes_cli.cli import main as themes_main

    args = list(sys.argv[1:] if argv is None else argv)
    home = os.environ.get("THEMES_HOME")
    prefix = ["--home", home] if home else []
    if not args:
        return themes_main(prefix + ["list"])
    word = args[0]
    if word == "restore":
        return themes_main(prefix + ["restore"])
    if word in {"full", "compact", "minimal"}:
        return themes_main(prefix + ["banner", word])
    return themes_main(prefix + ["use", word])


if __name__ == "__main__":
    raise SystemExit(main())
