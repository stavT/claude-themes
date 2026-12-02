#!/usr/bin/env python3
import sys

import bootstrap

try:
    bootstrap.prepare()
    from themes_cli.turn import main
except (Exception, SystemExit):
    raise SystemExit(0)

raise SystemExit(main())
