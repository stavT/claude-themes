import json
import re
import shutil
import time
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


def backup_timestamped(path: Path) -> None:
    if not path.exists():
        return
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    backup = Path(str(path) + f".themes-bak.{stamp}")
    if backup.exists():
        return
    shutil.copy2(path, backup)


def snapshot_config(path: Path) -> None:
    backup_once(path)
    backup_timestamped(path)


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


def set_theme_line(text: str, theme_id: str) -> str:
    return set_assignment(text, "theme", theme_id)


def set_assignment(text: str, key: str, value: str) -> str:
    pattern = re.compile(rf"^\s*{re.escape(key)}\s*=")
    lines = text.splitlines()
    replaced = False
    output = []
    for line in lines:
        if not replaced and not line.lstrip().startswith("#") and pattern.match(line):
            output.append(f"{key} = {value}")
            replaced = True
        else:
            output.append(line)
    if not replaced:
        output.append(f"{key} = {value}")
    return "\n".join(output) + "\n"
