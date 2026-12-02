import json
import sys
from pathlib import Path

from themes_cli.files import ConfigError, atomic_write, read_json_object, snapshot_config
from themes_cli.theme import load_pack

STYLE_NAME = "theme-persona"


def _active_id(home: Path, explicit: str | None) -> str | None:
    if explicit:
        return explicit
    path = home / ".themes" / "active.json"
    if not path.is_file():
        return None
    try:
        doc = json.loads(path.read_text())
    except json.JSONDecodeError:
        return None
    if isinstance(doc, dict):
        return doc.get("id")
    return None


def persona_status(home: Path) -> int:
    settings = home / ".claude" / "settings.json"
    try:
        doc = read_json_object(settings)
    except ConfigError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    enabled = isinstance(doc, dict) and doc.get("outputStyle") == STYLE_NAME
    print("enabled" if enabled else "off")
    return 0


def persona_disable(home: Path) -> int:
    settings = home / ".claude" / "settings.json"
    try:
        doc = read_json_object(settings)
    except ConfigError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    if isinstance(doc, dict) and doc.get("outputStyle") == STYLE_NAME:
        snapshot_config(settings)
        doc.pop("outputStyle", None)
        atomic_write(settings, json.dumps(doc, indent=2) + "\n")
    style = home / ".claude" / "output-styles" / f"{STYLE_NAME}.md"
    if style.is_file():
        style.unlink()
    print("off")
    return 0


def persona_enable(home: Path, pack: Path, theme_id: str | None) -> int:
    chosen = _active_id(home, theme_id)
    themes = {theme.id: theme for theme in load_pack(pack)}
    if chosen not in themes:
        print("\n".join(themes), file=sys.stderr)
        return 1
    persona = themes[chosen].raw.get("persona") or []
    sentence = persona[0] if persona else ""
    body = (
        f"---\nname: {STYLE_NAME}\n---\n\n"
        f"{sentence}\n\n"
        "Persona is optional. Speak in this tone only while this output style is selected.\n"
    )
    style = home / ".claude" / "output-styles" / f"{STYLE_NAME}.md"
    atomic_write(style, body)
    settings = home / ".claude" / "settings.json"
    try:
        doc = read_json_object(settings)
    except ConfigError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    snapshot_config(settings)
    updated = {} if doc is None else dict(doc)
    updated["outputStyle"] = STYLE_NAME
    atomic_write(settings, json.dumps(updated, indent=2) + "\n")
    print("enabled")
    return 0
