import json
import os
from dataclasses import dataclass
from pathlib import Path

from themes_cli.color import contrast

TEXT_COLORS = ("foreground", "accent", "secondary", "muted", "red", "green", "yellow")


@dataclass(frozen=True)
class Theme:
    id: str
    name: str
    emoji: str
    tagline: str
    raw: dict


def pack_dir() -> Path:
    override = os.environ.get("THEMES_PACK")
    if override:
        return Path(override)
    here = Path(__file__).resolve()
    root = here.parents[2]
    source = root / "pack"
    if (source / "spock" / "theme.json").is_file() and (root / "pyproject.toml").is_file():
        return source
    # Vendored plugin: themes_cli lives in vendor/, and the pack is vendor/pack.
    vendor = here.parents[1] / "pack"
    if (vendor / "spock" / "theme.json").is_file():
        return vendor
    bundled = here.parent / "pack"
    if (bundled / "spock" / "theme.json").is_file():
        return bundled
    return source


def load_theme(path: Path) -> Theme:
    raw = json.loads(path.read_text())
    return Theme(
        id=raw["id"],
        name=raw["name"],
        emoji=raw["emoji"],
        tagline=raw["tagline"],
        raw=raw,
    )


def load_pack(pack: Path) -> list[Theme]:
    themes = [load_theme(path / "theme.json") for path in sorted(pack.iterdir()) if (path / "theme.json").is_file()]
    return themes


def _color(theme: Theme, name: str) -> str:
    if name == "foreground":
        return theme.raw["terminal"]["foreground"]
    if name in {"red", "green", "yellow"}:
        return theme.raw["terminal"][name]
    return theme.raw["colors"][{"accent": "accent", "secondary": "secondary", "muted": "muted"}[name]]


def failing_contrast(theme: Theme) -> list[tuple[str, str, str, float]]:
    background = theme.raw["terminal"]["background"]
    failures = []
    for name in TEXT_COLORS:
        color = _color(theme, name)
        ratio = contrast(color, background)
        if ratio < 4.5:
            failures.append((name, color, background, ratio))
    return failures
