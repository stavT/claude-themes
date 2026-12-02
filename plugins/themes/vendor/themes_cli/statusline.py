#!/usr/bin/env python3
import json
import os
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

SEPARATOR = "  ·  "


def visible_width(text: str) -> int:
    width = 0
    for char in text:
        code = ord(char)
        if unicodedata.combining(char) or 0xFE00 <= code <= 0xFE0F:
            continue
        if unicodedata.east_asian_width(char) in {"W", "F"} or code >= 0x1F300 or code == 0x2728:
            width += 2
        else:
            width += 1
    return width


def _rgb_of(hex_color: str) -> tuple[int, int, int]:
    raw = hex_color.lstrip("#")
    return tuple(int(raw[i : i + 2], 16) for i in (0, 2, 4))


def _paint(text: str, hex_color: str, background: str | None = None) -> str:
    red, green, blue = _rgb_of(hex_color)
    painted = f"\033[38;2;{red};{green};{blue}m{text}"
    if background:
        back_red, back_green, back_blue = _rgb_of(background)
        painted = f"\033[48;2;{back_red};{back_green};{back_blue}m" + painted
    return painted + "\033[0m"


def _nerd(active) -> bool:
    return os.environ.get("THEMES_NERD") == "1" or bool(active.get("nerd")) or os.environ.get("THEMES_POWERLINE") == "1"


PROUD_FG, PROUD_BG = "#042018", "#7DCEA0"
ANGRY_FG, ANGRY_BG = "#2A1408", "#E6C36A"
LEFT_CAP, RIGHT_CAP = "\ue0b6", "\ue0b4"


def _mood_colors(active) -> tuple[str, str]:
    mark = active.get("moodMark")
    name = active.get("moodName")
    if name == "proud" or mark == "✓":
        return PROUD_FG, PROUD_BG
    if name == "angry" or mark == "✗":
        return ANGRY_FG, ANGRY_BG
    return active.get("secondary", "#C4A574"), "#1C2A40"


def _pill(text: str, foreground: str, background: str, nerd: bool) -> str:
    inner = _paint(f" {text} ", foreground, background)
    if not nerd:
        return inner
    return _paint(LEFT_CAP, background) + inner + _paint(RIGHT_CAP, background)


def _trim(text: str, width: int) -> str:
    if visible_width(text) <= width:
        return text
    trimmed = text
    while trimmed and visible_width(trimmed) + 1 > width:
        trimmed = trimmed[:-1]
    return trimmed.rstrip() + "…"


def _window_line(active, columns):
    # The mark is the theme emoji (🖖 for Spock). Ghostty on macOS falls back to
    # Apple Color Emoji for it, and to a symbol face for ✻. No private-use icons.
    emoji = active.get("emoji") or ""
    name = active.get("name") or ""
    phrase = active.get("idle") or ""
    activities = active.get("activities") or []
    mood = active.get("moodName")
    if mood == "angry":
        color = "#E6C36A"
    elif mood == "proud":
        color = "#7DCEA0"
    else:
        color = active.get("accent") or "#7EB6D9"
        if activities:
            phrase = activities[int(time.time()) % len(activities)]
    left = f"{emoji} {name} · {phrase}".strip()
    right = f"{emoji} {name}".strip()
    width = 80 if not columns or columns > 80 else columns
    accent = active.get("accent") or color
    if visible_width(left) + 1 + visible_width(right) <= width:
        gap = width - visible_width(left) - visible_width(right)
        return _paint(left, color) + (" " * gap) + _paint(right, accent)
    return _paint(_trim(left, width), color)


def render_line(active, directory, branch, percent, columns):
    if active.get("chrome") == "window":
        return _window_line(active, columns)
    nerd = _nerd(active)
    secondary_sep = "  \ue0b1  " if nerd else SEPARATOR
    parts = [("emoji", active["emoji"]), ("mark", active["name"])]
    if active.get("glyph"):
        parts.append(("glyph", str(active["glyph"])))
    if active.get("session"):
        parts.append(("session", str(active["session"])))
    phrase = str(active["idle"])
    if active.get("moodMark"):
        phrase = f"{active['moodMark']} {phrase}"
    parts.append(("phrase", phrase))
    tail = []
    if active.get("model"):
        tail.append(("model", str(active["model"])))
    if directory and Path(directory).name:
        folder = Path(directory).name
        if nerd:
            folder = f"\uf07b {folder}"
        tail.append(("folder", folder))
    if branch:
        shown = f"\ue0a0 {branch}" if nerd else branch
        tail.append(("branch", shown))
    if percent is not None:
        tail.append(("percent", f"{percent}%"))

    def plain() -> str:
        body = " ".join(part[1] for part in parts)
        extra = secondary_sep.join(part[1] for part in tail)
        return body if not extra else f"{body}{secondary_sep}{extra}"

    if columns is not None:
        limit = columns - 4
        while tail and visible_width(plain()) > limit:
            tail.pop()
    chunks = []
    for kind, text in parts:
        if kind == "emoji":
            chunks.append(_paint(text, active["accent"]))
        elif kind == "mark":
            chunks.append(_pill(text, "#0B1020", active["accent"], nerd))
        elif kind == "session":
            chunks.append(_pill(text, "#0B1020", active["accent"], nerd))
        elif kind == "phrase":
            foreground, background = _mood_colors(active)
            chunks.append(_pill(text, foreground, background, nerd))
        else:
            chunks.append(_paint(text, active["accent"]))
        chunks.append(_paint(" ", active["muted"]))
    if tail:
        chunks.append(_paint(secondary_sep + secondary_sep.join(part[1] for part in tail), active["muted"]))
    return "".join(chunks)


def session_bits(payload: dict):
    workspace = payload.get("workspace") or {}
    directory = workspace.get("current_dir") or payload.get("cwd")
    used = (payload.get("context_window") or {}).get("used_percentage")
    percent = None if used is None else int(round(float(used)))
    return directory, percent


def git_branch(directory: str):
    try:
        proc = subprocess.run(
            ["git", "-C", directory, "branch", "--show-current"],
            capture_output=True,
            text=True,
            timeout=0.5,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0:
        return None
    name = proc.stdout.strip()
    return name or None


def _rgb(hex_color: str) -> tuple[int, int, int]:
    raw = hex_color.lstrip("#")
    return tuple(int(raw[i : i + 2], 16) for i in (0, 2, 4))


def _half_block(upper: tuple[int, int, int], lower: tuple[int, int, int]) -> str:
    red, green, blue = upper
    back_red, back_green, back_blue = lower
    return (
        f"\033[38;2;{red};{green};{blue}m"
        f"\033[48;2;{back_red};{back_green};{back_blue}m▀\033[0m"
    )


def _cell(
    upper: tuple[int, int, int] | None,
    lower: tuple[int, int, int] | None,
    background: tuple[int, int, int],
) -> str:
    """Half-block on the profile background, so another theme cannot show through."""
    return _half_block(upper or background, lower or background)


def _shrink_frames(frames: list, max_h: int = 12) -> list:
    height = len(frames[0])
    if height <= max_h:
        return frames
    width = max(len(row) for row in frames[0])
    th = max_h if max_h % 2 == 0 else max_h - 1
    tw = max(1, round(width * th / height))
    shrunk = []
    for frame in frames:
        rows = []
        for y in range(th):
            sy = min(len(frame) - 1, int((y + 0.5) * len(frame) / th))
            source = frame[sy]
            row = []
            for x in range(tw):
                sx = min(len(source) - 1, int((x + 0.5) * len(source) / tw))
                row.append(source[sx] if source else ".")
            rows.append("".join(row))
        shrunk.append(rows)
    return shrunk


def _banner_art(theme: dict, style: str) -> dict:
    if style == "scene":
        return theme.get("sceneArt") or theme.get("pixelArt") or {}
    art = theme.get("pixelArt") or {}
    if theme.get("presentation") == "window":
        small = art.get("small")
        if isinstance(small, dict) and small.get("frames"):
            return small
        frames = art.get("frames") or []
        if frames and len(frames[0]) > 12:
            return {"palette": art.get("palette") or {}, "fps": art.get("fps") or 4, "frames": _shrink_frames(frames)}
    return art


def _intro_card(theme: dict, frame_index: int) -> list[str]:
    colors = theme.get("colors") or {}
    terminal = theme.get("terminal") or {}
    accent = colors.get("accent", "#7EB6D9")
    secondary = colors.get("secondary", "#C4A574")
    foreground = terminal.get("foreground", "#D6E4F0")
    muted = colors.get("muted", "#7A8BA3")
    quotes = theme.get("quotes") or [""]
    quote = quotes[frame_index % len(quotes)]
    return [
        _paint(theme.get("name", "").upper(), accent) + _paint(" · ", muted) + _paint(theme.get("tagline", ""), secondary),
        _paint(f"“{quote}”", foreground),
        _paint("/theme:set to switch · hide", muted),
    ]


def render_banner(theme: dict, style: str, now: float | None = None, banner_at: float | None = None) -> str:
    if style == "minimal":
        return ""
    art = _banner_art(theme, style)
    frames = art.get("frames") or []
    palette = art.get("palette") or {}
    if not frames:
        return ""
    moment = time.time() if now is None else now
    fps = art.get("fps") or 4
    if banner_at is not None and moment - banner_at >= 3 * len(frames) / fps:
        frame_index = len(frames) - 1
    else:
        frame_index = int(moment * fps) % len(frames)
    frame = frames[frame_index]
    rows = list(frame)
    if style == "compact" and rows and len(rows[0]) > 48:
        start = max(0, (len(rows[0]) - 48) // 2)
        rows = [row[start : start + 48] for row in rows]
    if style == "compact":
        if len(rows) >= 24:
            start = len(rows) // 4
            rows = rows[start : start + len(rows) // 2]
        elif len(rows) > 20:
            rows = rows[4:10]
    background = _rgb((theme.get("terminal") or {}).get("background", "#0B1020"))
    lines = []
    for index in range(0, len(rows), 2):
        upper_row = rows[index]
        lower_row = rows[index + 1] if index + 1 < len(rows) else ""
        width = max(len(upper_row), len(lower_row))
        chunks = []
        for column in range(width):
            upper = _pixel(upper_row, column, palette)
            lower = _pixel(lower_row, column, palette)
            chunks.append(_cell(upper, lower, background))
        lines.append("".join(chunks))
    if style == "full" and theme.get("presentation") == "window":
        card = _intro_card(theme, frame_index)
        merged = []
        for index, line in enumerate(lines):
            extra = card[index] if index < len(card) else ""
            merged.append(f"{line}  {extra}" if extra else line)
        merged.extend(card[len(lines) :])
        return "\n".join(merged)
    return "\n".join(lines)


def _pixel(row: str, column: int, palette: dict):
    if column >= len(row) or row[column] == ".":
        return None
    color = palette.get(row[column])
    if not color:
        return None
    return _rgb(color)


def _data_dir(state: Path) -> Path:
    if os.environ.get("THEMES_HOME"):
        return Path(os.environ["THEMES_HOME"]) / ".themes"
    if state.parent.name == ".themes":
        return state.parent
    return state.parent


def _read_json(path: Path):
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text())
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def project_theme(directory: str | None):
    if not directory:
        return None
    current = Path(directory)
    for _ in range(12):
        found = _read_json(current / ".claude-theme.json")
        if found is not None:
            return found
        if current.parent == current:
            break
        current = current.parent
    return None


def installed_theme(home: Path, theme_id: str):
    return _read_json(home / ".ambiance" / "themes" / theme_id / "theme.json")


def apply_project(active: dict, project: dict | None, home: Path) -> dict:
    if not project:
        return active
    shown = dict(active)
    label = project.get("label")
    if label:
        shown["session"] = str(label)
    style = project.get("banner")
    if style in {"full", "compact", "minimal"}:
        shown["banner"] = style
    theme_id = project.get("id")
    if not theme_id:
        return shown
    theme = installed_theme(home, str(theme_id))
    if not theme:
        shown["session"] = shown.get("session") or str(theme_id)
        return shown
    shown["id"] = theme.get("id", theme_id)
    shown["name"] = theme.get("name", shown.get("name"))
    shown["emoji"] = theme.get("emoji", shown.get("emoji"))
    status = theme.get("status") or {}
    if status.get("idle"):
        shown["idle"] = status["idle"]
    colors = theme.get("colors") or {}
    terminal = theme.get("terminal") or {}
    for key, source in (
        ("accent", colors.get("accent")),
        ("secondary", colors.get("secondary")),
        ("muted", colors.get("muted")),
        ("foreground", terminal.get("foreground")),
        ("background", terminal.get("background")),
    ):
        if source:
            shown[key] = source
    if theme.get("glyph"):
        shown["glyph"] = theme["glyph"]
    else:
        shown.pop("glyph", None)
    if theme.get("presentation") == "window":
        shown["chrome"] = "window"
        activities = status.get("activities")
        if activities:
            shown["activities"] = activities
    else:
        shown.pop("chrome", None)
        shown.pop("activities", None)
    return shown


def apply_launch(active: dict, home: Path) -> dict:
    theme_id = os.environ.get("CLAUDE_THEME", "").strip()
    if not theme_id:
        return active
    return apply_project(active, {"id": theme_id}, home)


def apply_mood(active: dict, data: Path, now: float) -> dict:
    mood = _read_json(data / "mood.json")
    if not mood or mood.get("mood") not in {"proud", "angry"}:
        return active
    at = mood.get("at")
    if isinstance(at, (int, float)) and now - (at / 1000) > 120:
        return active
    shown = dict(active)
    if mood.get("phrase"):
        shown["idle"] = mood["phrase"]
    if mood.get("color"):
        shown["secondary"] = mood["color"]
    shown["moodMark"] = "✓" if mood.get("mood") == "proud" else "✗"
    shown["moodName"] = mood.get("mood")
    return shown


def main() -> int:
    state = Path(os.environ.get("THEMES_STATE", Path.home() / ".themes" / "active.json"))
    if not state.is_file():
        return 0
    active = json.loads(state.read_text())
    raw = sys.stdin.read()
    directory = branch = percent = None
    payload = None
    if raw.strip():
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            payload = None
        if isinstance(payload, dict):
            directory, percent = session_bits(payload)
            if directory:
                branch = git_branch(directory)
    data = _data_dir(state)
    home = data.parent if data.name == ".themes" else data
    shown = apply_launch(active, home)
    shown = apply_project(shown, project_theme(directory), home)
    if isinstance(payload, dict) and payload.get("session_id") and not shown.get("session"):
        shown["session"] = str(payload["session_id"])[-4:]
    if isinstance(payload, dict):
        model = payload.get("model")
        if isinstance(model, dict) and model.get("display_name"):
            shown["model"] = str(model["display_name"])
    shown = apply_mood(shown, data if data.name == ".themes" else data, time.time())
    style = shown.get("banner", "minimal")
    theme_id = shown.get("id")
    theme = installed_theme(home, theme_id) if theme_id else None
    started = shown.get("bannerAt")
    banner_at = started / 1000 if isinstance(started, (int, float)) else None
    banner = render_banner(theme, style, banner_at=banner_at) if theme else ""
    if banner:
        sys.stdout.write(banner + "\n")
    sys.stdout.write(render_line(shown, directory, branch, percent, _columns()) + "\n")
    return 0


def _columns():
    raw = os.environ.get("COLUMNS", "")
    return int(raw) if raw.isdigit() else None


if __name__ == "__main__":
    raise SystemExit(main())
