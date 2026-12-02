import argparse
import sys
from pathlib import Path

from themes_cli.install import install
from themes_cli.preview import preview_text
from themes_cli.switch import use_theme
from themes_cli.theme import load_pack, pack_dir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="themes")
    parser.add_argument("--home", type=Path, default=Path.home())
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    sub.add_parser("install")
    use = sub.add_parser("use")
    use.add_argument("id")
    preview = sub.add_parser("preview")
    preview.add_argument("id")
    args = parser.parse_args(argv)
    pack = pack_dir()
    if args.command == "list":
        for theme in load_pack(pack):
            print(f"{theme.emoji} {theme.id} {theme.name} — {theme.tagline}")
        return 0
    if args.command == "install":
        return install(args.home, pack)
    if args.command == "use":
        return use_theme(args.home, pack, args.id, sys.stdout, sys.stdout.isatty())
    themes = {theme.id: theme for theme in load_pack(pack)}
    if args.id not in themes:
        print("\n".join(themes), file=sys.stderr)
        return 1
    print(preview_text(themes[args.id]))
    return 0
