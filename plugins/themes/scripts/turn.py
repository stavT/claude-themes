#!/usr/bin/env python3
import sys

try:
    from themes_cli.turn import main
except Exception:
    raise SystemExit(0)

raise SystemExit(main())
