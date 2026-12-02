import json
import sys
import time
from pathlib import Path

from themes_cli.files import ConfigError, atomic_write, backup_once, read_json_object, set_theme_line
from themes_cli.terminal_theme import ghostty_body, iterm_profile, osc_payload
from themes_cli.theme import failing_contrast, load_pack


def use_theme(home: Path, pack: Path, theme_id: str, stdout, is_tty: bool) -> int:
    themes = load_pack(pack)
    by_id = {theme.id: theme for theme in themes}
    if theme_id not in by_id:
        print("\n".join(theme.id for theme in themes), file=sys.stderr)
        return 1
    theme = by_id[theme_id]
    failures = failing_contrast(theme)
    if failures:
        for name, color, background, ratio in failures:
            print(f"{theme.id} {name} {color} on {background} contrast {ratio:.2f}", file=sys.stderr)
        return 1
    ambiance_config = home / ".ambiance" / "config.json"
    claude_settings = home / ".claude" / "settings.json"
    try:
        ambiance_doc = read_json_object(ambiance_config)
        claude_doc = read_json_object(claude_settings)
    except ConfigError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    now = int(time.time() * 1000)
    terminal = theme.raw["terminal"]
    colors = theme.raw["colors"]
    active = {
        "id": theme.id,
        "name": theme.name,
        "emoji": theme.emoji,
        "idle": theme.raw["status"]["idle"],
        "working": theme.raw["status"]["working"],
        "accent": colors["accent"],
        "secondary": colors["secondary"],
        "muted": colors["muted"],
        "foreground": terminal["foreground"],
        "background": terminal["background"],
        "at": now,
    }
    atomic_write(home / ".themes" / "active.json", json.dumps(active, indent=2) + "\n")
    ambiance = {} if ambiance_doc is None else dict(ambiance_doc)
    ambiance["defaultTheme"] = theme.id
    if ambiance_config.exists():
        backup_once(ambiance_config)
    atomic_write(ambiance_config, json.dumps(ambiance, indent=2) + "\n")
    sessions = home / ".ambiance" / "sessions"
    if sessions.is_dir():
        for session in sessions.iterdir():
            if session.is_file():
                atomic_write(
                    home / ".ambiance" / "assign" / f"{session.stem}.json",
                    json.dumps({"theme": theme.id, "at": now}, indent=2) + "\n",
                )
    claude = {} if claude_doc is None else dict(claude_doc)
    claude["theme"] = f"custom:{theme.id}"
    if claude_settings.exists():
        backup_once(claude_settings)
    atomic_write(claude_settings, json.dumps(claude, indent=2) + "\n")
    for item in themes:
        atomic_write(home / ".themes" / "terminals" / "ghostty" / item.id, ghostty_body(item))
        atomic_write(
            home / ".themes" / "terminals" / "iterm" / f"{item.id}.json",
            json.dumps(iterm_profile(item), indent=2) + "\n",
        )
    ghostty_dir = home / ".config" / "ghostty"
    if ghostty_dir.is_dir():
        atomic_write(ghostty_dir / "themes" / theme.id, ghostty_body(theme))
        config = ghostty_dir / "config"
        current = config.read_text() if config.exists() else ""
        if config.exists():
            backup_once(config)
        atomic_write(config, set_theme_line(current, theme.id))
    iterm_dir = home / "Library" / "Application Support" / "iTerm2"
    if iterm_dir.is_dir():
        profiles = [iterm_profile(item) for item in themes]
        atomic_write(
            iterm_dir / "DynamicProfiles" / "themes.json",
            json.dumps({"Profiles": profiles}, indent=2) + "\n",
        )
    if is_tty:
        stdout.write(osc_payload(theme))
    return 0
