import argparse
import json
import os
import sys
import time
from pathlib import Path

from themes_cli.files import atomic_write
from themes_cli.install import install, uninstall
from themes_cli.mood import main as mood_main
from themes_cli.persona import persona_disable, persona_enable, persona_status
from themes_cli.preview import preview_text
from themes_cli.statusline import installed_theme, render_banner
from themes_cli.switch import use_theme
from themes_cli.terminal_app import restore_terminal_app
from themes_cli.theme import load_pack, pack_dir


def _write_project(theme_id: str, directory: Path) -> None:
    path = directory / ".claude-theme.json"
    doc = {"id": theme_id, "banner": "full"}
    if path.is_file():
        try:
            current = json.loads(path.read_text())
        except json.JSONDecodeError:
            current = None
        if isinstance(current, dict):
            current["id"] = theme_id
            current.setdefault("banner", "full")
            doc = current
    path.write_text(json.dumps(doc, indent=2) + "\n")


def _play_banner(theme_id: str) -> None:
    path = pack_dir() / theme_id / "theme.json"
    if not path.is_file():
        return
    theme = json.loads(path.read_text())
    frames = (theme.get("pixelArt") or {}).get("frames") or []
    fps = (theme.get("pixelArt") or {}).get("fps") or 4
    if not frames:
        return
    delay = 1 / fps
    for step in range(3 * len(frames)):
        text = render_banner(theme, "full", now=step / fps)
        if step:
            sys.stdout.write(f"\033[{text.count(chr(10)) + 1}A")
        sys.stdout.write(text + "\n")
        sys.stdout.flush()
        time.sleep(delay)
    settled = render_banner(theme, "full", now=10_000, banner_at=0)
    if settled:
        sys.stdout.write(f"\033[{settled.count(chr(10)) + 1}A")
        sys.stdout.write(settled + "\n")
        sys.stdout.flush()


def _banner(home: Path, style: str | None) -> int:
    path = home / ".themes" / "active.json"
    if not path.is_file():
        print("no active theme", file=sys.stderr)
        return 1
    active = json.loads(path.read_text())
    if style:
        active["banner"] = style
        atomic_write(path, json.dumps(active, indent=2) + "\n")
    chosen = active.get("banner", "full")
    theme = installed_theme(home, active.get("id", ""))
    if theme is None:
        folder = pack_dir() / active.get("id", "") / "theme.json"
        if folder.is_file():
            theme = json.loads(folder.read_text())
    if not theme:
        print(chosen)
        return 0
    text = render_banner(theme, chosen)
    if text:
        print(text)
    else:
        print(chosen)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="themes")
    parser.add_argument("--home", type=Path, default=Path.home())
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    sub.add_parser("install")
    sub.add_parser("uninstall")
    sub.add_parser("restore")
    use = sub.add_parser("use")
    use.add_argument("id")
    use.add_argument("--project", action="store_true")
    preview = sub.add_parser("preview")
    preview.add_argument("id")
    banner = sub.add_parser("banner")
    banner.add_argument("style", nargs="?", choices=("full", "compact", "minimal"))
    persona = sub.add_parser("persona")
    persona.add_argument("action", choices=("enable", "disable", "status"))
    persona.add_argument("id", nargs="?")
    mood = sub.add_parser("mood")
    mood.add_argument("kind", choices=("proud", "angry", "clear"))
    args = parser.parse_args(argv)
    pack = pack_dir()
    if args.command == "list":
        for theme in load_pack(pack):
            print(f"{theme.emoji} {theme.id} {theme.name} — {theme.tagline}")
        return 0
    if args.command == "install":
        return install(args.home, pack)
    if args.command == "uninstall":
        return uninstall(args.home)
    if args.command == "restore":
        try:
            name = restore_terminal_app(args.home)
        except RuntimeError as exc:
            print(str(exc), file=sys.stderr)
            return 1
        print(f"Restored Terminal.app default to {name}.")
        return 0
    if args.command == "use":
        code = use_theme(args.home, pack, args.id, sys.stdout, sys.stdout.isatty())
        if code == 0 and sys.stdout.isatty():
            _play_banner(args.id)
        if code == 0 and args.project:
            _write_project(args.id, Path.cwd())
        return code
    if args.command == "banner":
        return _banner(args.home, args.style)
    if args.command == "persona":
        if args.action == "status":
            return persona_status(args.home)
        if args.action == "disable":
            return persona_disable(args.home)
        return persona_enable(args.home, pack, args.id)
    if args.command == "mood":
        os.environ["THEMES_HOME"] = str(args.home)
        return mood_main([args.kind])
    themes = {theme.id: theme for theme in load_pack(pack)}
    if args.id not in themes:
        print("\n".join(themes), file=sys.stderr)
        return 1
    print(preview_text(themes[args.id]))
    return 0
