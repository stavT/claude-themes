import json
import re
import shutil
from pathlib import Path

class ConfigError(Exception):
    pass


def read_json_object(path: Path):
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text())
    except json.JSONDecodeError as exc:
        raise ConfigError(str(path)) from exc
    if not isinstance(data, dict):
        raise ConfigError(str(path))
    return data


def atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(text)
    temporary.replace(path)


def backup_once(path: Path) -> None:
    if not path.exists():
        return
    backup = Path(str(path) + ".themes-bak")
    if backup.exists():
        return
    shutil.copy2(path, backup)


def apply_status_line(doc, block):
    current = {} if doc is None else dict(doc)
    status = current.get("statusLine")
    command = status.get("command", "") if isinstance(status, dict) else ""
    if status is None:
        current["statusLine"] = block
        return current, "set"
    if ".themes/statusline" in str(command):
        current["statusLine"] = block
        return current, "updated"
    return current, "foreign"


_THEME_LINE = re.compile(r"^\s*theme\s*=")


def set_theme_line(text: str, theme_id: str) -> str:
    lines = text.splitlines()
    replaced = False
    output = []
    for line in lines:
        if not replaced and not line.lstrip().startswith("#") and _THEME_LINE.match(line):
            output.append(f"theme = {theme_id}")
            replaced = True
        else:
            output.append(line)
    if not replaced:
        output.append(f"theme = {theme_id}")
    return "\n".join(output) + "\n"
