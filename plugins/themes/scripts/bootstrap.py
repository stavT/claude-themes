"""Put the vendored package, or the marketplace checkout, on sys.path."""

import os
import sys
from pathlib import Path


def _is_checkout(path: Path) -> bool:
    return (path / "src" / "themes_cli").is_dir() and (path / "pack").is_dir()


def _marketplace_checkout() -> Path | None:
    homes = [Path.home()]
    themed = os.environ.get("THEMES_HOME")
    if themed:
        homes.append(Path(themed))
    seen = set()
    for home in homes:
        key = str(home)
        if key in seen:
            continue
        seen.add(key)
        market = home / ".claude" / "plugins" / "marketplaces"
        named = market / "claude-themes"
        if _is_checkout(named):
            return named
        if not market.is_dir():
            continue
        for child in sorted(market.iterdir()):
            if child.is_dir() and _is_checkout(child):
                return child
    return None


def prepare() -> None:
    plugin_root = Path(__file__).resolve().parents[1]
    vendor = plugin_root / "vendor"
    if (vendor / "themes_cli").is_dir() and (vendor / "pack" / "spock" / "theme.json").is_file():
        sys.path.insert(0, str(vendor))
        os.environ.setdefault("THEMES_PACK", str(vendor / "pack"))
        os.environ.setdefault("THEMES_SHADERS", str(vendor / "shaders"))
        return
    for parent in Path(__file__).resolve().parents:
        if _is_checkout(parent):
            root = parent
            break
    else:
        root = _marketplace_checkout()
    if root is None:
        raise SystemExit(
            "Could not find the theme files. Update the plugin with: "
            "claude plugin marketplace update claude-themes && "
            "claude plugin update theme@claude-themes"
        )
    sys.path.insert(0, str(root / "src"))
    os.environ.setdefault("THEMES_PACK", str(root / "pack"))
    shaders = root / "shaders"
    if shaders.is_dir():
        os.environ.setdefault("THEMES_SHADERS", str(shaders))
