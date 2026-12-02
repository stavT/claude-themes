import json
import sys
import time
from pathlib import Path

from themes_cli.assets import install_shader, install_terminal_wallpaper, install_wallpaper
from themes_cli.claude_theme import claude_document
from themes_cli.terminal_app import apply_terminal_app
from themes_cli.install import install
from themes_cli.files import (
    ConfigError,
    atomic_write,
    backup_once,
    read_json_object,
    set_assignment,
    set_theme_line,
    snapshot_config,
)
from themes_cli.terminal_theme import ghostty_body, iterm_profile, osc_payload, terminal_app_plist, with_wallpaper
from themes_cli.theme import failing_contrast, load_pack, load_theme


def _artifacts_ready(home: Path, theme_id: str) -> bool:
    return (
        (home / ".claude" / "themes" / f"{theme_id}.json").is_file()
        and (home / ".themes" / "statusline").is_file()
        and (home / ".claude" / "commands" / "theme-set.md").is_file()
    )


def _payloads_match(home: Path, pack: Path) -> bool:
    """False when a previous install left an older status line or theme file."""
    source = Path(__file__).resolve().parent / "statusline.py"
    status = home / ".themes" / "statusline"
    if not status.is_file() or status.read_bytes() != source.read_bytes():
        return False
    for theme_dir in sorted(pack.iterdir()):
        theme_json = theme_dir / "theme.json"
        if not theme_json.is_file():
            continue
        theme = load_theme(theme_json)
        claude_path = home / ".claude" / "themes" / f"{theme.id}.json"
        expected = json.dumps(claude_document(theme), indent=2) + "\n"
        if not claude_path.is_file() or claude_path.read_text() != expected:
            return False
        installed = home / ".ambiance" / "themes" / theme.id / "theme.json"
        if not installed.is_file() or installed.read_bytes() != theme_json.read_bytes():
            return False
    return True


def _report(stdout, home: Path, theme_id: str, theme_name: str, terminal_applied: bool) -> int:
    theme_path = home / ".claude" / "themes" / f"{theme_id}.json"
    if not theme_path.is_file():
        print(f"theme file is missing: {theme_path}", file=sys.stderr)
        return 1
    settings = home / ".claude" / "settings.json"
    status = home / ".themes" / "statusline"
    terminal = home / ".themes" / "terminals" / "terminal" / f"{theme_id}.terminal"
    stdout.write(f"Theme switched to {theme_id}.\n")
    stdout.write(f"Wrote {theme_path} and set \"theme\" to custom:{theme_id} in {settings}.\n")
    if status.is_file():
        stdout.write(f"Status line: {status}.\n")
    stdout.write("Restart Claude Code to see colors/status line.\n")
    if terminal_applied:
        stdout.write(
            f'Terminal.app profile "Claude · {theme_name}" is now the default. Open a new window to see it.\n'
        )
    else:
        stdout.write(
            "terminal wallpaper: run `open "
            f"{terminal}` for Terminal.app, or Ghostty config was updated.\n"
        )
    return 0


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
    if not _artifacts_ready(home, theme.id) or not _payloads_match(home, pack):
        code = install(home, pack)
        if code != 0:
            return code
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
        "banner": "full",
        "bannerAt": now,
        "at": now,
    }
    if theme.raw.get("glyph"):
        active["glyph"] = theme.raw["glyph"]
    if theme.raw.get("presentation") == "window":
        active["chrome"] = "window"
        activities = (theme.raw.get("status") or {}).get("activities")
        if activities:
            active["activities"] = activities
    snapshot_config(ambiance_config)
    snapshot_config(claude_settings)
    snapshot_config(home / ".config" / "ghostty" / "config")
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
    verbs = theme.raw.get("spinnerVerbs")
    if isinstance(verbs, list) and verbs:
        claude["spinnerVerbs"] = {"mode": "replace", "verbs": verbs}
    if claude_settings.exists():
        backup_once(claude_settings)
    atomic_write(claude_settings, json.dumps(claude, indent=2) + "\n")
    for item in themes:
        wallpaper = install_wallpaper(home, item.id)
        profile = iterm_profile(item)
        if wallpaper is not None:
            profile = with_wallpaper(profile, str(wallpaper))
        atomic_write(home / ".themes" / "terminals" / "ghostty" / item.id, ghostty_body(item))
        atomic_write(
            home / ".themes" / "terminals" / "iterm" / f"{item.id}.json",
            json.dumps(profile, indent=2) + "\n",
        )
        terminal_wallpaper = install_terminal_wallpaper(home, item.id)
        atomic_write(
            home / ".themes" / "terminals" / "terminal" / f"{item.id}.terminal",
            terminal_app_plist(item, str(terminal_wallpaper) if terminal_wallpaper else None),
        )
        install_shader(home, item.id)
    ghostty_dir = home / ".config" / "ghostty"
    if ghostty_dir.is_dir():
        atomic_write(ghostty_dir / "themes" / theme.id, ghostty_body(theme))
        config = ghostty_dir / "config"
        current = config.read_text() if config.exists() else ""
        if config.exists():
            backup_once(config)
        updated = set_theme_line(current, theme.id)
        shader = home / ".themes" / "shaders" / f"{theme.id}.glsl"
        if shader.is_file():
            updated = set_assignment(updated, "custom-shader", str(shader))
        wallpaper = home / ".themes" / "wallpapers" / f"{theme.id}.jpg"
        if wallpaper.is_file():
            updated = set_assignment(updated, "background-image", str(wallpaper))
            updated = set_assignment(updated, "background-image-opacity", "1")
            updated = set_assignment(updated, "background-image-fit", "cover")
        atomic_write(config, updated)
    else:
        print("Ghostty config directory is absent; skipped the live Ghostty file", file=sys.stderr)
    iterm_dir = home / "Library" / "Application Support" / "iTerm2"
    if iterm_dir.is_dir():
        profiles = []
        for item in themes:
            profile = iterm_profile(item)
            wallpaper = home / ".themes" / "wallpapers" / f"{item.id}.jpg"
            if wallpaper.is_file():
                profile = with_wallpaper(profile, str(wallpaper))
            profiles.append(profile)
        atomic_write(
            iterm_dir / "DynamicProfiles" / "themes.json",
            json.dumps({"Profiles": profiles}, indent=2) + "\n",
        )
    else:
        print("iTerm2 support directory is absent; skipped the live iTerm2 file", file=sys.stderr)
    if is_tty:
        stdout.write(osc_payload(theme))
    terminal_wallpaper = home / ".themes" / "wallpapers" / f"{theme.id}-terminal.jpg"
    try:
        applied = apply_terminal_app(home, theme, terminal_wallpaper)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return _report(stdout, home, theme.id, theme.name, applied)
