# CLI Themes Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship five original Ambiance themes (Spock, TARDIS, Rebel, Dune, Monolith) and a `themes` CLI that installs them for Claude Code and Cursor CLI.

**Architecture:** `pack/<id>/theme.json` is the source of truth. `themes install` copies each folder into `~/.ambiance/themes/`, writes a Claude Code theme file, and stores Ghostty and iTerm2 palettes. `themes use <id>` points Ambiance, Claude Code, Ghostty, and the current terminal at that theme. One status-line script reads `~/.themes/active.json` for both CLIs.

**Tech Stack:** Python 3.11+, stdlib at runtime, pytest and Pillow as dev dependencies, setuptools.

## Global Constraints

- Runtime is Python 3.11+ from the standard library. Pillow is a development dependency used only to paint wallpapers. Painted JPGs are committed. Install does not need Pillow.
- v1 themes: `spock`, `tardis`, `rebel`, `dune`, `monolith`.
- Ambiance is the banner engine. This repo does not vendor the plugin or the desktop app.
- v1 switches the machine default. A per-repo `.ambiance.json` is out of scope.
- Persona text is stored in each theme and left off.
- No sound files.
- Cursor CLI heading colors stay on Cursor's side. This pack changes Cursor's terminal palette and its status line.
- Art and lines are original. No logos, film stills, official sounds, or copied dialogue.
- Foreground, accent, secondary, muted, red, green, and yellow each have contrast of at least 4.5:1 against the background.
- `mix(a, b, t)` blends hex colors: channel = `round(a * (1 - t) + b * t)`. Emit uppercase `#RRGGBB`.
- Commands: `themes list`, `themes install`, `themes use <id>`, `themes preview <id>`. `install` and `use` accept `--home`. Exit `0` success, `1` user error, `2` invalid JSON that must be merged.
- The shared status line prints the idle phrase. It does not guess an in-flight turn.
- Do not edit the user's shell rc. Do not enable persona.

## File structure

- `pyproject.toml` — package metadata, `themes` script, pytest `pythonpath = ["src"]`
- `src/themes_cli/color.py` — `mix`, `contrast`
- `src/themes_cli/theme.py` — load pack, contrast gate
- `src/themes_cli/claude_theme.py` — Claude `overrides` document
- `src/themes_cli/terminal_theme.py` — Ghostty body, iTerm profile, OSC
- `src/themes_cli/statusline.py` — standalone status-line program (no package imports)
- `src/themes_cli/files.py` — JSON read, backup, atomic write, status-line merge, Ghostty `theme =` edit
- `src/themes_cli/install.py` — `install`
- `src/themes_cli/switch.py` — `use_theme`
- `src/themes_cli/preview.py` — `preview_text`
- `src/themes_cli/cli.py` — argv
- `src/themes_cli/__main__.py` — `python3 -m themes_cli`
- `scripts/build_pack.py` — writes the five `theme.json` files
- `scripts/paint_wallpapers.py` — writes the five JPGs
- `pack/<id>/theme.json` and `pack/<id>/assets/wallpaper.jpg`
- `tests/test_*.py`

`pack_dir()` is `Path(__file__).resolve().parents[2] / "pack"` from a module in `src/themes_cli/`. Override with env `THEMES_PACK` in tests.

---

### Task 1: Color math

**Files:**
- Create: `pyproject.toml`
- Create: `src/themes_cli/__init__.py`
- Create: `src/themes_cli/color.py`
- Test: `tests/test_color.py`

**Interfaces:**
- Consumes: nothing
- Produces: `mix(a: str, b: str, t: float) -> str`, `contrast(a: str, b: str) -> float`

- [ ] **Step 1: Write the failing test**

```python
from themes_cli.color import contrast, mix


def test_mix_uppercase_hex():
    assert mix("#000000", "#FFFFFF", 0.35) == "#595959"


def test_contrast_known_pair():
    ratio = contrast("#D6E4F0", "#0B1020")
    assert ratio > 14
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_color.py -v`

Expected: FAIL with `ModuleNotFoundError` or import error for `themes_cli`.

- [ ] **Step 3: Write minimal implementation**

`pyproject.toml`:

```toml
[project]
name = "themes-cli"
version = "0.1.0"
description = "Star Trek, Doctor Who, Star Wars, Dune, and 2001 themes for Claude Code and Cursor CLI"
requires-python = ">=3.11"
dependencies = []

[project.optional-dependencies]
dev = ["pytest", "pillow"]

[project.scripts]
themes = "themes_cli.cli:main"

[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests"]
```

`src/themes_cli/__init__.py` is an empty file.

`src/themes_cli/color.py`:

```python
def mix(a: str, b: str, t: float) -> str:
    def channel(hex_color: str, index: int) -> int:
        return int(hex_color.lstrip("#")[index : index + 2], 16)

    values = [
        round(channel(a, index) * (1 - t) + channel(b, index) * t) for index in (0, 2, 4)
    ]
    return "#{:02X}{:02X}{:02X}".format(*values)


def _linear(channel: int) -> float:
    value = channel / 255
    if value <= 0.04045:
        return value / 12.92
    return ((value + 0.055) / 1.055) ** 2.4


def contrast(a: str, b: str) -> float:
    def luminance(hex_color: str) -> float:
        raw = hex_color.lstrip("#")
        red, green, blue = (int(raw[i : i + 2], 16) for i in (0, 2, 4))
        return 0.2126 * _linear(red) + 0.7152 * _linear(green) + 0.0722 * _linear(blue)

    left, right = luminance(a), luminance(b)
    high, low = max(left, right), min(left, right)
    return (high + 0.05) / (low + 0.05)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_color.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add pyproject.toml src/themes_cli/__init__.py src/themes_cli/color.py tests/test_color.py docs/superpowers/specs/2026-12-01-cli-themes-design.md docs/superpowers/plans/2026-12-01-cli-themes.md
git commit -m "feat: add theme color mixing and contrast"
```

---

### Task 2: Load a theme and gate contrast

**Files:**
- Create: `src/themes_cli/theme.py`
- Test: `tests/test_theme.py`

**Interfaces:**
- Consumes: `contrast`
- Produces: `Theme`, `load_theme(path)`, `load_pack(pack)`, `failing_contrast(theme) -> list[tuple[str, str, str, float]]`, `pack_dir() -> Path`

`failing_contrast` checks foreground, accent, secondary, muted, red, green, and yellow against `terminal.background`. Each failure is `(color_name, color_hex, background_hex, ratio)`.

- [ ] **Step 1: Write the failing test**

```python
import json
from pathlib import Path

from themes_cli.theme import failing_contrast, load_theme


def _write(tmp_path: Path, background: str, foreground: str) -> Path:
    doc = {
        "id": "fixture",
        "name": "Fixture",
        "emoji": "🖖",
        "tagline": "Fixture tagline here",
        "colors": {"accent": foreground, "secondary": foreground, "muted": foreground},
        "terminal": {
            "background": background,
            "foreground": foreground,
            "red": foreground,
            "green": foreground,
            "yellow": foreground,
        },
    }
    path = tmp_path / "theme.json"
    path.write_text(json.dumps(doc))
    return path


def test_dark_pair_passes(tmp_path: Path):
    theme = load_theme(_write(tmp_path, "#0B1020", "#D6E4F0"))
    assert theme.id == "fixture"
    assert failing_contrast(theme) == []


def test_low_contrast_is_named(tmp_path: Path):
    theme = load_theme(_write(tmp_path, "#111111", "#222222"))
    names = [item[0] for item in failing_contrast(theme)]
    assert "foreground" in names
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_theme.py -v`

Expected: FAIL, `themes_cli.theme` missing

- [ ] **Step 3: Write minimal implementation**

```python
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
    return Path(__file__).resolve().parents[2] / "pack"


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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_theme.py tests/test_color.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/themes_cli/theme.py tests/test_theme.py
git commit -m "feat: load themes and reject low-contrast colors"
```

---

### Task 3: Claude Code theme document

**Files:**
- Create: `src/themes_cli/claude_theme.py`
- Test: `tests/test_claude_theme.py`

**Interfaces:**
- Consumes: `Theme`, `mix`
- Produces: `claude_document(theme: Theme) -> dict` with `name`, `base` == `"dark"`, and `overrides`

Token map:

- accent → `claude`, `promptBorder`, `briefLabelClaude`, `rate_limit_fill`
- `mix(accent, #FFFFFF, 0.35)` → `claudeShimmer`, `promptBorderShimmer`
- foreground → `text`
- background → `inverseText`
- muted → `inactive`, `subtle`, `rate_limit_empty`
- secondary → `suggestion`, `permission`, `planMode`, `briefLabelYou`
- `mix(secondary, #FFFFFF, 0.35)` → `permissionShimmer`
- green → `success`; red → `error`; yellow → `warning`
- `mix(green, background, 0.75)` → `diffAdded`; `mix(red, background, 0.75)` → `diffRemoved`
- `mix(green, background, 0.55)` → `diffAddedWord`; `mix(red, background, 0.55)` → `diffRemovedWord`
- `selectionBackground` → `userMessageBackground`

- [ ] **Step 1: Write the failing test**

```python
from themes_cli.claude_theme import claude_document
from themes_cli.color import mix
from themes_cli.theme import Theme


def test_claude_document_maps_accent_and_diff():
    theme = Theme(
        id="spock",
        name="Spock",
        emoji="🖖",
        tagline="Logic in a dark console",
        raw={
            "colors": {"accent": "#7EB6D9", "secondary": "#C4A574", "muted": "#7A8BA3"},
            "terminal": {
                "background": "#0B1020",
                "foreground": "#D6E4F0",
                "selectionBackground": "#243549",
                "red": "#E06B6B",
                "green": "#7DCEA0",
                "yellow": "#E6C36A",
            },
        },
    )
    doc = claude_document(theme)
    assert doc["base"] == "dark"
    assert doc["name"] == "Spock"
    assert doc["overrides"]["claude"] == "#7EB6D9"
    assert doc["overrides"]["claudeShimmer"] == mix("#7EB6D9", "#FFFFFF", 0.35)
    assert doc["overrides"]["diffAdded"] == mix("#7DCEA0", "#0B1020", 0.75)
    assert doc["overrides"]["userMessageBackground"] == "#243549"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_claude_theme.py -v`

Expected: FAIL, module missing

- [ ] **Step 3: Write minimal implementation**

```python
from themes_cli.color import mix
from themes_cli.theme import Theme


def claude_document(theme: Theme) -> dict:
    colors = theme.raw["colors"]
    terminal = theme.raw["terminal"]
    accent = colors["accent"]
    secondary = colors["secondary"]
    muted = colors["muted"]
    background = terminal["background"]
    green = terminal["green"]
    red = terminal["red"]
    return {
        "name": theme.name,
        "base": "dark",
        "overrides": {
            "claude": accent,
            "promptBorder": accent,
            "briefLabelClaude": accent,
            "rate_limit_fill": accent,
            "claudeShimmer": mix(accent, "#FFFFFF", 0.35),
            "promptBorderShimmer": mix(accent, "#FFFFFF", 0.35),
            "text": terminal["foreground"],
            "inverseText": background,
            "inactive": muted,
            "subtle": muted,
            "rate_limit_empty": muted,
            "suggestion": secondary,
            "permission": secondary,
            "planMode": secondary,
            "briefLabelYou": secondary,
            "permissionShimmer": mix(secondary, "#FFFFFF", 0.35),
            "success": green,
            "error": red,
            "warning": terminal["yellow"],
            "diffAdded": mix(green, background, 0.75),
            "diffRemoved": mix(red, background, 0.75),
            "diffAddedWord": mix(green, background, 0.55),
            "diffRemovedWord": mix(red, background, 0.55),
            "userMessageBackground": terminal["selectionBackground"],
        },
    }
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_claude_theme.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/themes_cli/claude_theme.py tests/test_claude_theme.py
git commit -m "feat: map a theme onto Claude Code color tokens"
```

---

### Task 4: Ghostty, iTerm2, and OSC

**Files:**
- Create: `src/themes_cli/terminal_theme.py`
- Test: `tests/test_terminal_theme.py`

**Interfaces:**
- Consumes: `Theme`
- Produces: `ghostty_body(theme) -> str`, `iterm_profile(theme) -> dict`, `iterm_guid(theme_id) -> str`, `osc_payload(theme) -> str`

Ghostty keys: `background`, `foreground`, `cursor-color`, `selection-background`, `selection-foreground`, `palette = 0` through `palette = 15`. Index order: black, red, green, yellow, blue, purple, cyan, white, then the eight bright colors. `selection-foreground` is the theme foreground.

iTerm color dict: `Red Component`, `Green Component`, `Blue Component` as `channel / 255`, `Color Space` = `sRGB`. Keys: `Background Color`, `Foreground Color`, `Cursor Color`, `Selection Color`, `Ansi 0 Color` through `Ansi 15 Color`. `Guid` is `str(uuid.uuid5(uuid.NAMESPACE_URL, "https://themes.local/<id>")).upper()`. `Name` is the display name.

OSC: each sequence is `ESC ] <code> ; #RRGGBB ESC \`. Codes `10` foreground, `11` background, `12` cursor, `4;<index>` for 0..15.

- [ ] **Step 1: Write the failing test**

```python
from themes_cli.terminal_theme import ghostty_body, iterm_guid, iterm_profile, osc_payload
from themes_cli.theme import Theme


def _theme() -> Theme:
    return Theme(
        id="spock",
        name="Spock",
        emoji="🖖",
        tagline="Logic in a dark console",
        raw={
            "terminal": {
                "background": "#0B1020",
                "foreground": "#D6E4F0",
                "cursorColor": "#7EB6D9",
                "selectionBackground": "#243549",
                "black": "#1B2131",
                "red": "#E06B6B",
                "green": "#7DCEA0",
                "yellow": "#E6C36A",
                "blue": "#7EB6D9",
                "purple": "#B7A4E0",
                "cyan": "#8FD0D0",
                "white": "#D6E4F0",
                "brightBlack": "#6B6F79",
                "brightRed": "#EB9F9F",
                "brightGreen": "#AADFC1",
                "brightYellow": "#EFD89E",
                "brightBlue": "#ABD0E6",
                "brightPurple": "#D0C4EB",
                "brightCyan": "#B6E0E0",
                "brightWhite": "#FFFFFF",
            }
        },
    )


def test_ghostty_palette_ends_at_15():
    body = ghostty_body(_theme())
    assert "background = #0B1020" in body
    assert "palette = 0=#1B2131" in body
    assert "palette = 15=#FFFFFF" in body
    assert "selection-foreground = #D6E4F0" in body


def test_iterm_background_components_and_stable_guid():
    profile = iterm_profile(_theme())
    assert profile["Name"] == "Spock"
    assert profile["Guid"] == iterm_guid("spock")
    red = profile["Background Color"]["Red Component"]
    assert abs(red - (0x0B / 255)) < 0.001
    assert profile["Ansi 1 Color"]["Color Space"] == "sRGB"


def test_osc_sets_background():
    payload = osc_payload(_theme())
    assert "\033]11;#0B1020\033\\" in payload
    assert "\033]4;15;#FFFFFF\033\\" in payload
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_terminal_theme.py -v`

Expected: FAIL, module missing

- [ ] **Step 3: Write minimal implementation**

```python
import uuid

from themes_cli.theme import Theme

_ANSI = (
    "black",
    "red",
    "green",
    "yellow",
    "blue",
    "purple",
    "cyan",
    "white",
    "brightBlack",
    "brightRed",
    "brightGreen",
    "brightYellow",
    "brightBlue",
    "brightPurple",
    "brightCyan",
    "brightWhite",
)


def iterm_guid(theme_id: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"https://themes.local/{theme_id}")).upper()


def _components(hex_color: str) -> dict:
    raw = hex_color.lstrip("#")
    red, green, blue = (int(raw[i : i + 2], 16) / 255 for i in (0, 2, 4))
    return {
        "Red Component": red,
        "Green Component": green,
        "Blue Component": blue,
        "Color Space": "sRGB",
    }


def ghostty_body(theme: Theme) -> str:
    terminal = theme.raw["terminal"]
    lines = [
        f"background = {terminal['background']}",
        f"foreground = {terminal['foreground']}",
        f"cursor-color = {terminal['cursorColor']}",
        f"selection-background = {terminal['selectionBackground']}",
        f"selection-foreground = {terminal['foreground']}",
    ]
    for index, key in enumerate(_ANSI):
        lines.append(f"palette = {index}={terminal[key]}")
    return "\n".join(lines) + "\n"


def iterm_profile(theme: Theme) -> dict:
    terminal = theme.raw["terminal"]
    profile = {
        "Name": theme.name,
        "Guid": iterm_guid(theme.id),
        "Background Color": _components(terminal["background"]),
        "Foreground Color": _components(terminal["foreground"]),
        "Cursor Color": _components(terminal["cursorColor"]),
        "Selection Color": _components(terminal["selectionBackground"]),
    }
    for index, key in enumerate(_ANSI):
        profile[f"Ansi {index} Color"] = _components(terminal[key])
    return profile


def osc_payload(theme: Theme) -> str:
    terminal = theme.raw["terminal"]
    chunks = [
        f"\033]10;{terminal['foreground']}\033\\",
        f"\033]11;{terminal['background']}\033\\",
        f"\033]12;{terminal['cursorColor']}\033\\",
    ]
    for index, key in enumerate(_ANSI):
        chunks.append(f"\033]4;{index};{terminal[key]}\033\\")
    return "".join(chunks)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_terminal_theme.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/themes_cli/terminal_theme.py tests/test_terminal_theme.py
git commit -m "feat: write Ghostty, iTerm2, and OSC palettes"
```

---

### Task 5: Status line

**Files:**
- Create: `src/themes_cli/statusline.py`
- Test: `tests/test_statusline.py`

**Interfaces:**
- Consumes: nothing from the package (stdlib only, so install can copy this file)
- Produces: `render_line(active, directory, branch, percent, columns) -> str`, `visible_width(text) -> int`, `git_branch(directory) -> str | None`, `session_bits(payload) -> tuple[str | None, int | None]`, `main() -> int`

Separator is two spaces, a middle dot, two spaces. Name uses accent, phrase uses secondary, folder, branch, and percent use foreground, separators use muted. Drop percent, then branch, then folder when `visible_width` of the plain line exceeds `COLUMNS - 4`. Emoji width is 2. Variation selectors count as 0. A code point counts as 2 when its East Asian width is W or F, or its code point is `>= 0x1F300`, or it is U+2728.

`session_bits` reads `workspace.current_dir` else `cwd`, and rounds `context_window.used_percentage`. Null or missing percent is omitted. `git_branch` runs `git -C <dir> branch --show-current` with timeout 0.5 and no shell.

`main` reads `THEMES_STATE` or `~/.themes/active.json`. Bad or empty stdin still prints mark, name, and idle phrase when the state file exists, and exits 0. A missing state file prints nothing and exits 0.

- [ ] **Step 1: Write the failing test**

```python
import json
import subprocess
from pathlib import Path

from themes_cli.statusline import git_branch, render_line, session_bits, visible_width


ACTIVE = {
    "emoji": "🖖",
    "name": "Spock",
    "idle": "logic is intact",
    "accent": "#7EB6D9",
    "secondary": "#C4A574",
    "muted": "#7A8BA3",
    "foreground": "#D6E4F0",
}


def test_visible_width_counts_spock_emoji_as_two():
    assert visible_width("🖖") == 2


def test_render_includes_segments_and_drops_tail():
    line = render_line(ACTIVE, "/work/themes", "main", 12, None)
    assert "Spock" in line
    assert "logic is intact" in line
    assert "themes" in line
    assert "main" in line
    assert "12%" in line
    narrow = render_line(ACTIVE, "/work/supercalifragilistic", "main", 12, 20)
    assert "Spock" in narrow
    assert "supercalifragilistic" not in narrow
    assert "12%" not in narrow


def test_session_bits_cursor_and_claude_shapes():
    directory, percent = session_bits({"workspace": {"current_dir": "/work/themes"}, "context_window": {"used_percentage": 12.2}})
    assert directory == "/work/themes"
    assert percent == 12
    directory, percent = session_bits({"cwd": "/work/themes", "context_window": {"used_percentage": None}})
    assert directory == "/work/themes"
    assert percent is None


def test_git_branch_of_a_repo(tmp_path: Path):
    subprocess.run(["git", "init"], cwd=tmp_path, check=True, capture_output=True)
    subprocess.run(["git", "checkout", "-b", "bridge"], cwd=tmp_path, check=True, capture_output=True)
    assert git_branch(str(tmp_path)) == "bridge"


def test_main_non_json_stdin_prints_idle(tmp_path: Path, monkeypatch, capsys):
    state = tmp_path / "active.json"
    state.write_text(json.dumps(ACTIVE))
    monkeypatch.setenv("THEMES_STATE", str(state))
    monkeypatch.setattr("sys.stdin", __import__("io").StringIO("nope"))
    from themes_cli.statusline import main

    assert main() == 0
    assert "logic is intact" in capsys.readouterr().out
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_statusline.py -v`

Expected: FAIL, module missing

- [ ] **Step 3: Write minimal implementation**

Save this as `src/themes_cli/statusline.py`:

```python
import json
import os
import subprocess
import sys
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


def _paint(text: str, hex_color: str) -> str:
    raw = hex_color.lstrip("#")
    red, green, blue = (int(raw[i : i + 2], 16) for i in (0, 2, 4))
    return f"\033[38;2;{red};{green};{blue}m{text}\033[0m"


def render_line(active, directory, branch, percent, columns):
    parts = [
        ("mark", f"{active['emoji']} {active['name']}", active["accent"]),
        ("phrase", active["idle"], active["secondary"]),
    ]
    if directory and Path(directory).name:
        parts.append(("folder", Path(directory).name, active["foreground"]))
    if branch:
        parts.append(("branch", branch, active["foreground"]))
    if percent is not None:
        parts.append(("percent", f"{percent}%", active["foreground"]))

    def plain() -> str:
        return SEPARATOR.join(part[1] for part in parts)

    if columns is not None:
        limit = columns - 4
        droppable = {"folder", "branch", "percent"}
        while visible_width(plain()) > limit:
            index = next((i for i in range(len(parts) - 1, -1, -1) if parts[i][0] in droppable), None)
            if index is None:
                break
            del parts[index]
    chunks = []
    for index, (_kind, text, color) in enumerate(parts):
        if index:
            chunks.append(_paint(SEPARATOR, active["muted"]))
        chunks.append(_paint(text, color))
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


def main() -> int:
    state = Path(os.environ.get("THEMES_STATE", Path.home() / ".themes" / "active.json"))
    if not state.is_file():
        return 0
    active = json.loads(state.read_text())
    raw = sys.stdin.read()
    directory = branch = percent = None
    if raw.strip():
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            payload = None
        if isinstance(payload, dict):
            directory, percent = session_bits(payload)
            if directory:
                branch = git_branch(directory)
    sys.stdout.write(render_line(active, directory, branch, percent, _columns()) + "\n")
    return 0


def _columns():
    raw = os.environ.get("COLUMNS", "")
    return int(raw) if raw.isdigit() else None


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_statusline.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/themes_cli/statusline.py tests/test_statusline.py
git commit -m "feat: render the shared theme status line"
```

---

### Task 6: Config file helpers

**Files:**
- Create: `src/themes_cli/files.py`
- Test: `tests/test_files.py`

**Interfaces:**
- Consumes: nothing
- Produces: `ConfigError`, `read_json_object(path) -> dict | None`, `atomic_write(path, text)`, `backup_once(path)`, `apply_status_line(doc, block) -> tuple[dict, str]`, `set_theme_line(text, theme_id) -> str`

`read_json_object` returns `None` when the file is missing. Invalid JSON or a non-object raises `ConfigError`. `backup_once` copies to `str(path) + ".themes-bak"` only when the file exists and the backup does not. `apply_status_line` returns `set` when statusLine is absent, `updated` when the command contains `.themes/statusline`, and `foreign` when some other command is set. The foreign result returns the original doc unchanged. `set_theme_line` replaces the first uncommented `theme =` line, or appends `theme = <id>`.

- [ ] **Step 1: Write the failing test**

```python
import json
from pathlib import Path

import pytest

from themes_cli.files import ConfigError, apply_status_line, backup_once, read_json_object, set_theme_line


def test_read_missing_and_broken(tmp_path: Path):
    assert read_json_object(tmp_path / "nope.json") is None
    broken = tmp_path / "bad.json"
    broken.write_text("{")
    with pytest.raises(ConfigError):
        read_json_object(broken)


def test_backup_once_does_not_replace(tmp_path: Path):
    target = tmp_path / "settings.json"
    target.write_text('{"keep": 1}')
    backup_once(target)
    target.write_text('{"keep": 2}')
    backup_once(target)
    assert (tmp_path / "settings.json.themes-bak").read_text() == '{"keep": 1}'


def test_apply_status_line_leaves_foreign_command():
    doc, action = apply_status_line({"statusLine": {"command": "other"}, "model": "x"}, {"command": "/a"})
    assert action == "foreign"
    assert doc["statusLine"]["command"] == "other"
    assert doc["model"] == "x"


def test_set_theme_line_replaces_first_uncommented():
    text = "# theme = old\ntheme = other\nfont = menlo\n"
    assert set_theme_line(text, "spock") == "# theme = old\ntheme = spock\nfont = menlo\n"
    assert set_theme_line("font = menlo\n", "spock").endswith("theme = spock\n")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_files.py -v`

Expected: FAIL, module missing

- [ ] **Step 3: Write minimal implementation**

```python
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_files.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/themes_cli/files.py tests/test_files.py
git commit -m "feat: merge config files without clobbering backups"
```

---

### Task 7: Install

**Files:**
- Create: `src/themes_cli/install.py`
- Test: `tests/test_install.py`

**Interfaces:**
- Consumes: `load_pack`, `failing_contrast`, `claude_document`, `ghostty_body`, `iterm_profile`, `read_json_object`, `atomic_write`, `backup_once`, `apply_status_line`, `ConfigError`
- Produces: `install(home: Path, pack: Path, probe=None) -> int`, `PLUGIN_LINE`

`PLUGIN_LINE` is exactly `claude plugin install ambiance --marketplace sytem643/claude-code-themes`.

Behavior: contrast-check every theme before any write. Copy `theme.json` and `assets/` to `home/.ambiance/themes/<id>/`. Write `home/.claude/themes/<id>.json`. Write `home/.themes/terminals/ghostty/<id>` and `home/.themes/terminals/iterm/<id>.json`. Copy `statusline.py` to `home/.themes/statusline` and chmod `0o755`. Merge the status-line block into `.claude/settings.json` and `.cursor/cli-config.json`. Claude block is `{"type": "command", "command": "<absolute statusline path>"}`. Cursor block adds `"updateIntervalMs": 2000` and `"timeoutMs": 2000`. Read both JSON files before writing any file. `ConfigError` returns 2 and leaves files untouched. A foreign status command is left in place and the block is printed to stdout. `probe()` returns the `claude plugin list` stdout, or `None` when `claude` is missing. When the stdout does not contain `ambiance`, print `PLUGIN_LINE` and still return 0. Default probe runs `claude plugin list` with a 5 second timeout when `claude` is on `PATH`.

- [ ] **Step 1: Write the failing test**

```python
import json
import stat
from pathlib import Path

from themes_cli.install import PLUGIN_LINE, install


def _pack(tmp_path: Path) -> Path:
    terminal = {
        "background": "#0B1020",
        "foreground": "#D6E4F0",
        "cursorColor": "#7EB6D9",
        "selectionBackground": "#243549",
        "black": "#1B2131",
        "red": "#E06B6B",
        "green": "#7DCEA0",
        "yellow": "#E6C36A",
        "blue": "#7EB6D9",
        "purple": "#B7A4E0",
        "cyan": "#8FD0D0",
        "white": "#D6E4F0",
        "brightBlack": "#6B6F79",
        "brightRed": "#EB9F9F",
        "brightGreen": "#AADFC1",
        "brightYellow": "#EFD89E",
        "brightBlue": "#ABD0E6",
        "brightPurple": "#D0C4EB",
        "brightCyan": "#B6E0E0",
        "brightWhite": "#FFFFFF",
    }
    doc = {
        "id": "spock",
        "name": "Spock",
        "emoji": "🖖",
        "tagline": "Logic in a dark console",
        "colors": {"accent": "#7EB6D9", "secondary": "#C4A574", "muted": "#7A8BA3"},
        "status": {"idle": "logic is intact", "working": "computing"},
        "terminal": terminal,
    }
    folder = tmp_path / "pack" / "spock"
    folder.mkdir(parents=True)
    (folder / "theme.json").write_text(json.dumps(doc))
    (folder / "assets").mkdir()
    return tmp_path / "pack"


def test_install_preserves_key_backs_up_once_and_prints_plugin_line(tmp_path: Path, capsys):
    home = tmp_path / "home"
    settings = home / ".claude" / "settings.json"
    settings.parent.mkdir(parents=True)
    settings.write_text(json.dumps({"keep": True}))
    pack = _pack(tmp_path)
    assert install(home, pack, probe=lambda: None) == 0
    saved = json.loads(settings.read_text())
    assert saved["keep"] is True
    assert ".themes/statusline" in saved["statusLine"]["command"]
    backup = home / ".claude" / "settings.json.themes-bak"
    first = backup.read_text()
    assert "keep" in first
    assert install(home, pack, probe=lambda: None) == 0
    assert backup.read_text() == first
    assert (home / ".claude" / "themes" / "spock.json").is_file()
    script = home / ".themes" / "statusline"
    assert script.stat().st_mode & stat.S_IXUSR
    assert PLUGIN_LINE in capsys.readouterr().out


def test_broken_settings_writes_nothing(tmp_path: Path):
    home = tmp_path / "home"
    settings = home / ".claude" / "settings.json"
    settings.parent.mkdir(parents=True)
    settings.write_text("{")
    assert install(home, _pack(tmp_path), probe=lambda: "ambiance") == 2
    assert not (home / ".claude" / "themes").exists()
    assert settings.read_text() == "{"


def test_foreign_status_line_is_left_alone(tmp_path: Path):
    home = tmp_path / "home"
    settings = home / ".claude" / "settings.json"
    settings.parent.mkdir(parents=True)
    settings.write_text(json.dumps({"statusLine": {"type": "command", "command": "other"}}))
    assert install(home, _pack(tmp_path), probe=lambda: "ambiance") == 0
    saved = json.loads(settings.read_text())
    assert saved["statusLine"]["command"] == "other"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_install.py -v`

Expected: FAIL, `install` missing

- [ ] **Step 3: Write minimal implementation**

Save this as `src/themes_cli/install.py`:

```python
import json
import shutil
import stat
import subprocess
import sys
from pathlib import Path

from themes_cli.claude_theme import claude_document
from themes_cli.files import ConfigError, apply_status_line, atomic_write, backup_once, read_json_object
from themes_cli.terminal_theme import ghostty_body, iterm_profile
from themes_cli.theme import failing_contrast, load_pack

PLUGIN_LINE = "claude plugin install ambiance --marketplace sytem643/claude-code-themes"


def install(home: Path, pack: Path, probe=None) -> int:
    themes = load_pack(pack)
    failures = []
    for theme in themes:
        for name, color, background, ratio in failing_contrast(theme):
            failures.append((theme.id, name, color, background, ratio))
    if failures:
        for theme_id, name, color, background, ratio in failures:
            print(f"{theme_id} {name} {color} on {background} contrast {ratio:.2f}", file=sys.stderr)
        return 1
    claude_settings = home / ".claude" / "settings.json"
    cursor_settings = home / ".cursor" / "cli-config.json"
    try:
        claude_doc = read_json_object(claude_settings)
        cursor_doc = read_json_object(cursor_settings)
    except ConfigError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    for theme in themes:
        destination = home / ".ambiance" / "themes" / theme.id
        destination.mkdir(parents=True, exist_ok=True)
        shutil.copy2(pack / theme.id / "theme.json", destination / "theme.json")
        assets = pack / theme.id / "assets"
        if assets.is_dir():
            target = destination / "assets"
            target.mkdir(parents=True, exist_ok=True)
            for asset in assets.iterdir():
                if asset.is_file():
                    shutil.copy2(asset, target / asset.name)
        atomic_write(home / ".claude" / "themes" / f"{theme.id}.json", json.dumps(claude_document(theme), indent=2) + "\n")
        atomic_write(home / ".themes" / "terminals" / "ghostty" / theme.id, ghostty_body(theme))
        atomic_write(home / ".themes" / "terminals" / "iterm" / f"{theme.id}.json", json.dumps(iterm_profile(theme), indent=2) + "\n")
    source = Path(__file__).resolve().parent / "statusline.py"
    status_path = home / ".themes" / "statusline"
    shutil.copy2(source, status_path)
    status_path.chmod(status_path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    command = str(status_path)
    _write_status(claude_settings, claude_doc, {"type": "command", "command": command})
    _write_status(
        cursor_settings,
        cursor_doc,
        {"type": "command", "command": command, "updateIntervalMs": 2000, "timeoutMs": 2000},
    )
    stdout = probe() if probe is not None else _default_probe()
    if stdout is None or "ambiance" not in stdout:
        print(PLUGIN_LINE)
    return 0


def _write_status(path: Path, doc, block: dict) -> None:
    updated, action = apply_status_line(doc, block)
    if action == "foreign":
        print(json.dumps(block, indent=2))
        return
    if path.exists():
        backup_once(path)
    atomic_write(path, json.dumps(updated, indent=2) + "\n")


def _default_probe():
    if shutil.which("claude") is None:
        return None
    try:
        proc = subprocess.run(["claude", "plugin", "list"], capture_output=True, text=True, timeout=5, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return proc.stdout
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_install.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/themes_cli/install.py tests/test_install.py
git commit -m "feat: install themes, palettes, and the status line"
```

---

### Task 8: Use, preview, and the CLI

**Files:**
- Create: `src/themes_cli/switch.py`
- Create: `src/themes_cli/preview.py`
- Create: `src/themes_cli/cli.py`
- Create: `src/themes_cli/__main__.py`
- Test: `tests/test_switch.py`
- Test: `tests/test_cli.py`

**Interfaces:**
- Consumes: loaders, contrast, file helpers, `ghostty_body`, `iterm_profile`, `osc_payload`
- Produces: `use_theme(home, pack, theme_id, stdout, is_tty) -> int`, `preview_text(theme) -> str`, `main(argv=None) -> int`

`use_theme` writes `~/.themes/active.json` with `id`, `name`, `emoji`, `idle`, `working`, `accent`, `secondary`, `muted`, `foreground`, `background`, and `at` as epoch milliseconds. It sets `defaultTheme`, writes an assign file `{ "theme", "at" }` for every file in `.ambiance/sessions/`, and sets Claude `theme` to `custom:<id>`. It refreshes `.themes/terminals/`. When `.config/ghostty/` exists, it writes `.config/ghostty/themes/<id>` and updates `theme =` in `.config/ghostty/config`, creating that file if needed. When `Library/Application Support/iTerm2/` exists, it writes `DynamicProfiles/themes.json` as `{"Profiles": [...]}` for every theme in the pack. Unknown id prints the ids to stderr and returns 1. Contrast failure prints the pair and returns 1 with no writes. Invalid merge JSON returns 2 before writes. OSC is written to `stdout` only when `is_tty` is true.

`preview_text` prints each pixel row as truecolor block characters and then labeled swatches for background, foreground, accent, and secondary.

`main` parses `list`, `install`, `use`, `preview`, and optional `--home`. `list` prints `<emoji> <id> <name> — <tagline>` per theme.

- [ ] **Step 1: Write the failing test**

`tests/test_switch.py`:

```python
import json
from pathlib import Path

from themes_cli.switch import use_theme


def _pack(tmp_path: Path) -> Path:
    terminal = {
        "background": "#0B1020",
        "foreground": "#D6E4F0",
        "cursorColor": "#7EB6D9",
        "selectionBackground": "#243549",
        "black": "#1B2131",
        "red": "#E06B6B",
        "green": "#7DCEA0",
        "yellow": "#E6C36A",
        "blue": "#7EB6D9",
        "purple": "#B7A4E0",
        "cyan": "#8FD0D0",
        "white": "#D6E4F0",
        "brightBlack": "#6B6F79",
        "brightRed": "#EB9F9F",
        "brightGreen": "#AADFC1",
        "brightYellow": "#EFD89E",
        "brightBlue": "#ABD0E6",
        "brightPurple": "#D0C4EB",
        "brightCyan": "#B6E0E0",
        "brightWhite": "#FFFFFF",
    }
    doc = {
        "id": "spock",
        "name": "Spock",
        "emoji": "🖖",
        "tagline": "Logic in a dark console",
        "colors": {"accent": "#7EB6D9", "secondary": "#C4A574", "muted": "#7A8BA3"},
        "status": {"idle": "logic is intact", "working": "computing"},
        "terminal": terminal,
    }
    folder = tmp_path / "pack" / "spock"
    folder.mkdir(parents=True)
    (folder / "theme.json").write_text(json.dumps(doc))
    return tmp_path / "pack"


def test_use_writes_active_assign_and_ghostty(tmp_path: Path):
    home = tmp_path / "home"
    ghostty = home / ".config" / "ghostty"
    ghostty.mkdir(parents=True)
    (ghostty / "config").write_text("font = menlo\n")
    session = home / ".ambiance" / "sessions"
    session.mkdir(parents=True)
    (session / "abc.json").write_text("{}")
    code = use_theme(home, _pack(tmp_path), "spock", stdout=__import__("io").StringIO(), is_tty=False)
    assert code == 0
    active = json.loads((home / ".themes" / "active.json").read_text())
    assert active["id"] == "spock"
    assert active["idle"] == "logic is intact"
    assign = json.loads((home / ".ambiance" / "assign" / "abc.json").read_text())
    assert assign["theme"] == "spock"
    assert "theme = spock" in (ghostty / "config").read_text()
    settings = json.loads((home / ".claude" / "settings.json").read_text())
    assert settings["theme"] == "custom:spock"


def test_unknown_id_exits_1(tmp_path: Path, capsys):
    empty = tmp_path / "empty"
    empty.mkdir()
    assert use_theme(tmp_path / "home", empty, "spock", stdout=__import__("io").StringIO(), is_tty=False) == 1
```

`tests/test_cli.py`:

```python
from themes_cli.cli import main


def test_list_prints_theme_id(tmp_path, monkeypatch, capsys):
    pack = tmp_path / "pack" / "spock"
    pack.mkdir(parents=True)
    (pack / "theme.json").write_text(
        '{"id":"spock","name":"Spock","emoji":"🖖","tagline":"Logic in a dark console"}'
    )
    monkeypatch.setenv("THEMES_PACK", str(tmp_path / "pack"))
    assert main(["list"]) == 0
    out = capsys.readouterr().out
    assert "spock" in out
    assert "Spock" in out


def test_preview_paints_palette_letter():
    from themes_cli.preview import preview_text
    from themes_cli.theme import Theme

    theme = Theme(
        id="spock",
        name="Spock",
        emoji="🖖",
        tagline="Logic in a dark console",
        raw={
            "colors": {"accent": "#7EB6D9", "secondary": "#C4A574"},
            "terminal": {"background": "#0B1020", "foreground": "#D6E4F0"},
            "pixelArt": {"palette": {"b": "#7EB6D9"}, "frames": [["b."]]},
        },
    )
    text = preview_text(theme)
    assert "\033[38;2;126;182;217m█\033[0m" in text
    assert "background" in text
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_switch.py tests/test_cli.py -v`

Expected: FAIL, modules missing

- [ ] **Step 3: Write minimal implementation**

`src/themes_cli/__main__.py`:

```python
from themes_cli.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
```

`src/themes_cli/preview.py`:

```python
from themes_cli.theme import Theme


def _rgb(hex_color: str) -> tuple[int, int, int]:
    raw = hex_color.lstrip("#")
    return tuple(int(raw[i : i + 2], 16) for i in (0, 2, 4))


def preview_text(theme: Theme) -> str:
    palette = theme.raw["pixelArt"]["palette"]
    lines = []
    for frame in theme.raw["pixelArt"]["frames"]:
        for row in frame:
            chunks = []
            for char in row:
                if char == ".":
                    chunks.append(" ")
                else:
                    red, green, blue = _rgb(palette[char])
                    chunks.append(f"\033[38;2;{red};{green};{blue}m█\033[0m")
            lines.append("".join(chunks))
        lines.append("")
    terminal = theme.raw["terminal"]
    colors = theme.raw["colors"]
    for label, hex_color in (
        ("background", terminal["background"]),
        ("foreground", terminal["foreground"]),
        ("accent", colors["accent"]),
        ("secondary", colors["secondary"]),
    ):
        red, green, blue = _rgb(hex_color)
        lines.append(f"{label} \033[38;2;{red};{green};{blue}m██\033[0m {hex_color}")
    return "\n".join(lines)
```

`src/themes_cli/switch.py`:

```python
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
```

`src/themes_cli/cli.py`:

```python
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_switch.py tests/test_cli.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/themes_cli/switch.py src/themes_cli/preview.py src/themes_cli/cli.py src/themes_cli/__main__.py tests/test_switch.py tests/test_cli.py
git commit -m "feat: switch the active theme from the CLI"
```

---

### Task 9: Five theme.json files

**Files:**
- Create: `scripts/build_pack.py`
- Create: `pack/spock/theme.json`
- Create: `pack/tardis/theme.json`
- Create: `pack/rebel/theme.json`
- Create: `pack/dune/theme.json`
- Create: `pack/monolith/theme.json`
- Test: `tests/test_pack.py`

**Interfaces:**
- Consumes: `load_pack`, `failing_contrast`
- Produces: the five theme folders. `persona` is a one-item list. No `sounds` key.

- [ ] **Step 1: Write the failing test**

```python
from themes_cli.theme import failing_contrast, load_pack, pack_dir


EXPECTED = {
    "spock": ("Spock", "🖖", "logic is intact", "stars"),
    "tardis": ("TARDIS", "💙", "lamp lit", "glow"),
    "rebel": ("Rebel", "✨", "foils locked", "stars"),
    "dune": ("Dune", "🏜️", "suit sealed", "glow"),
    "monolith": ("Monolith", "🔴", "eye open", "crt"),
}


def test_pack_matches_spec_contract():
    themes = {theme.id: theme for theme in load_pack(pack_dir())}
    assert set(themes) == set(EXPECTED)
    for theme_id, (name, emoji, idle, shader) in EXPECTED.items():
        theme = themes[theme_id]
        assert theme.name == name
        assert theme.emoji == emoji
        assert theme.raw["status"]["idle"] == idle
        assert theme.raw["terminal"]["effects"]["shader"] == shader
        assert theme.raw["quotes"][0] == {
            "spock": "The conclusion follows from the data.",
            "tardis": "The lamp is on. The door is open.",
            "rebel": "The foils are locked.",
            "dune": "Keep an uneven step.",
            "monolith": "The slab does not explain itself.",
        }[theme_id]
        assert len(theme.raw["quotes"]) == 6
        assert len(theme.raw["spinnerVerbs"]) == 5
        assert len(theme.raw["banner"]) == 3
        assert all(len(line) == 10 for line in theme.raw["banner"])
        assert theme.raw["pixelArt"]["fps"] == 4
        frames = theme.raw["pixelArt"]["frames"]
        assert len(frames) == 4
        assert all(len(frame) == 12 and all(len(row) == 20 for row in frame) for frame in frames)
        assert "sounds" not in theme.raw
        assert isinstance(theme.raw["persona"], list) and len(theme.raw["persona"]) == 1
        assert failing_contrast(theme) == []


def test_animation_beats():
    themes = {theme.id: theme for theme in load_pack(pack_dir())}
    assert "c.c" in themes["spock"].raw["pixelArt"]["frames"][3][5]
    assert "c.c" not in themes["spock"].raw["pixelArt"]["frames"][0][5]
    assert "yyyy" in themes["tardis"].raw["pixelArt"]["frames"][1][1]
    assert "kkkk" in themes["tardis"].raw["pixelArt"]["frames"][0][1]
    assert themes["rebel"].raw["pixelArt"]["frames"][2][2].startswith("..ffff")
    assert themes["rebel"].raw["pixelArt"]["frames"][0][2] == "." * 20
    assert "wwww" in themes["dune"].raw["pixelArt"]["frames"][3][7]
    assert "R" in themes["monolith"].raw["pixelArt"]["frames"][1][3]
    assert "R" not in themes["monolith"].raw["pixelArt"]["frames"][0][3]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_pack.py -v`

Expected: FAIL because `pack/` is missing or empty

- [ ] **Step 3: Write the builder and run it**

Save the program in the appendix as `scripts/build_pack.py`. Then run:

```bash
python3 scripts/build_pack.py
```

Expected stdout:

```text
spock
tardis
rebel
dune
monolith
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_pack.py tests/test_install.py tests/test_switch.py -v`

Expected: PASS. Point the install and switch tests at `pack/` or keep their inline fixtures. Either way the suite passes.

- [ ] **Step 5: Commit**

```bash
git add scripts/build_pack.py pack tests/test_pack.py
git commit -m "feat: add Spock, TARDIS, Rebel, Dune, and Monolith themes"
```

---

### Task 10: Wallpapers

**Files:**
- Create: `scripts/paint_wallpapers.py`
- Create: `pack/<id>/assets/wallpaper.jpg` for all five ids
- Test: `tests/test_wallpapers.py`

**Interfaces:**
- Consumes: Pillow
- Produces: 2560×1440 JPEG files under 1 MB. Mean WCAG relative luminance of the left 40% of the width is under 0.06. The subject is drawn only at x ≥ 1536.

- [ ] **Step 1: Write the failing test**

```python
from pathlib import Path

from PIL import Image

from themes_cli.color import _linear


def _luminance(image: Image.Image) -> float:
    left = image.crop((0, 0, int(image.width * 0.4), image.height))
    pixels = list(left.getdata())
    total = 0.0
    for red, green, blue in pixels:
        total += 0.2126 * _linear(red) + 0.7152 * _linear(green) + 0.0722 * _linear(blue)
    return total / len(pixels)


def test_wallpapers_are_dark_on_the_left():
    root = Path("pack")
    for theme_id in ("spock", "tardis", "rebel", "dune", "monolith"):
        path = root / theme_id / "assets" / "wallpaper.jpg"
        assert path.is_file()
        assert path.stat().st_size < 1_000_000
        image = Image.open(path)
        assert image.size == (2560, 1440)
        assert _luminance(image.convert("RGB")) < 0.06
```

Export `_linear` from `color.py` (it is already a module function). If the test imports a private name, that is acceptable inside this repo.

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_wallpapers.py -v`

Expected: FAIL, wallpaper missing

- [ ] **Step 3: Write the painter and run it**

Save this as `scripts/paint_wallpapers.py` and run `python3 scripts/paint_wallpapers.py`.

```python
#!/usr/bin/env python3
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1] / "pack"


def save(theme_id: str, bg: tuple[int, int, int], draw_fn) -> None:
    image = Image.new("RGB", (2560, 1440), bg)
    draw_fn(ImageDraw.Draw(image))
    path = ROOT / theme_id / "assets" / "wallpaper.jpg"
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "JPEG", quality=90)


def spock(draw) -> None:
    draw.rectangle((1760, 360, 2140, 980), fill=(30, 74, 110))
    draw.ellipse((1820, 280, 2100, 620), fill=(240, 210, 180))
    draw.pieslice((1820, 260, 2100, 520), 200, 340, fill=(44, 36, 22))
    draw.rectangle((1840, 600, 2080, 640), fill=(196, 165, 116))


def tardis(draw) -> None:
    draw.rectangle((1800, 220, 2140, 280), fill=(232, 168, 74))
    draw.rectangle((1760, 280, 2180, 1100), fill=(61, 111, 191))
    for top in (360, 560, 760):
        draw.rectangle((1820, top, 1960, top + 120), fill=(244, 247, 251))
        draw.rectangle((1980, top, 2120, top + 120), fill=(244, 247, 251))


def rebel(draw) -> None:
    draw.ellipse((1900, 180, 2400, 680), fill=(196, 180, 154))
    draw.polygon([(1800, 900), (2100, 760), (2360, 900), (2100, 1040)], fill=(224, 122, 61))


def dune(draw) -> None:
    draw.polygon([(1800, 1100), (2200, 760), (2559, 1100)], fill=(212, 160, 84))
    draw.rectangle((2140, 620, 2220, 900), fill=(140, 154, 123))
    draw.ellipse((2148, 540, 2212, 620), fill=(26, 18, 8))


def monolith(draw) -> None:
    draw.rectangle((1600, 0, 2559, 1439), fill=(232, 232, 232))
    draw.rectangle((1900, 180, 2140, 1200), fill=(10, 10, 10))
    draw.ellipse((1988, 620, 2052, 684), fill=(255, 77, 77))


def main() -> None:
    save("spock", (11, 16, 32), spock)
    save("tardis", (7, 16, 24), tardis)
    save("rebel", (16, 14, 12), rebel)
    save("dune", (26, 18, 8), dune)
    save("monolith", (10, 10, 10), monolith)


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_wallpapers.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add scripts/paint_wallpapers.py pack/*/assets/wallpaper.jpg tests/test_wallpapers.py
git commit -m "feat: paint theme wallpapers with a dark left side"
```

---

### Task 11: Full suite

**Files:**
- Modify: none required if the suite is green

- [ ] **Step 1: Run the suite**

Run: `python3 -m pytest -v`

Expected: PASS

- [ ] **Step 2: Manual check, not CI**

In Ghostty or iTerm2, from the repo:

```bash
python3 -m themes_cli install --home "$HOME"
python3 -m themes_cli use spock
```

Open Claude Code and Cursor CLI. Palette and status line match. The pixel banner shows after:

```bash
claude plugin install ambiance --marketplace sytem643/claude-code-themes
```

Then `/ambiance spock` inside Claude Code. Cursor's built-in footer is replaced by this status line. Claude Code keeps its footer badges and adds this row.

## Appendix: scripts/build_pack.py

Save this file exactly as `scripts/build_pack.py`.

```python
#!/usr/bin/env python3
"""Write pack/<id>/theme.json for the five v1 themes."""
import json
from pathlib import Path


def rows(*lines: str) -> list[str]:
    if len(lines) != 12:
        raise SystemExit(f"expected 12 rows, got {len(lines)}")
    for index, line in enumerate(lines):
        if len(line) != 20:
            raise SystemExit(f"row {index} width {len(line)}: {line!r}")
    return list(lines)


def mix(a: str, b: str, t: float) -> str:
    def channel(h: str, i: int) -> int:
        return int(h.lstrip("#")[i : i + 2], 16)

    values = [round(channel(a, i) * (1 - t) + channel(b, i) * t) for i in (0, 2, 4)]
    return "#{:02X}{:02X}{:02X}".format(*values)


def terminal(bg, fg, accent, red, green, yellow, blue, purple, cyan):
    black = mix(fg, bg, 0.92)
    bright = lambda color: mix(color, "#FFFFFF", 0.35)
    return {
        "background": bg,
        "foreground": fg,
        "cursorColor": accent,
        "selectionBackground": mix(accent, bg, 0.78),
        "black": black,
        "red": red,
        "green": green,
        "yellow": yellow,
        "blue": blue,
        "purple": purple,
        "cyan": cyan,
        "white": fg,
        "brightBlack": bright(black),
        "brightRed": bright(red),
        "brightGreen": bright(green),
        "brightYellow": bright(yellow),
        "brightBlue": bright(blue),
        "brightPurple": bright(purple),
        "brightCyan": bright(cyan),
        "brightWhite": "#FFFFFF",
    }


SPOCK_1 = rows(
    "....................",
    "......hhhhhh........",
    ".....hhsssshh.......",
    ".....hseesseh.......",
    ".....hssppssh.......",
    "......cssssc........",
    "......bbbbbb........",
    ".....bbbbbbbb.......",
    ".....bddddddb.......",
    "......bbbbbb........",
    "....................",
    "....................",
)
SPOCK_2 = rows(
    "....................",
    ".....hhhhhhhh.......",
    ".....hhsssshh.......",
    ".....hseesseh.......",
    ".....hssppssh.......",
    "......cssssc........",
    "......bbbbbb........",
    ".....bbbbbbbb.......",
    ".....bddddddb.......",
    "......bbbbbb........",
    "....................",
    "....................",
)
SPOCK_4 = rows(
    "....................",
    "......hhhhhh........",
    ".....hhsssshh.......",
    ".....hseesseh.......",
    ".....hssppssh.......",
    "......cssssc..c.c...",
    "......bbbbbb...c....",
    ".....bbbbbbbb..c....",
    ".....bddddddb.......",
    "......bbbbbb........",
    "....................",
    "....................",
)
SPOCK_ERR = rows(
    "....................",
    "......hhhhhh........",
    ".....hhsssshh.......",
    ".....hseesseh.......",
    ".....hssppssh.......",
    "......cssssc........",
    "......rrrrrr........",
    ".....rrrrrrrr.......",
    ".....rddddddr.......",
    "......rrrrrr........",
    "....................",
    "....................",
)


def tardis(lamp: str) -> list[str]:
    return rows(
        "....................",
        "........" + lamp * 4 + "........",
        "......." + lamp * 4 + ".........",
        "......bbbbbbbb......",
        "......bwwwwwwb......",
        "......bwwwwwwb......",
        "......bbbbbbbb......",
        "......bwwwwwwb......",
        "......bwbbbwwb......",
        "......bbbbbbbb......",
        "......bbbkkbbb......",
        "....................",
    )


REBEL_CLOSED = rows(
    "....................",
    "............mmmm....",
    "....................",
    "......oooooooo......",
    ".....foooooooof.....",
    "....ffooooooooff....",
    ".....foooooooof.....",
    "......oooooooo......",
    "....................",
    "....................",
    "....................",
    "....................",
)
REBEL_OPEN = rows(
    "....................",
    "............mmmm....",
    "..ffff..............",
    "......oooooooo......",
    ".....foooooooof.....",
    "....ffooooooooff....",
    ".....foooooooof.....",
    "......oooooooo......",
    "..ffff..............",
    "....................",
    "....................",
    "....................",
)
REBEL_ERR = rows(
    "....................",
    "............mmmm....",
    "..ffff..............",
    "......rrrrrrrr......",
    ".....frrrrrrrrf.....",
    "....ffrrrrrrrrff....",
    ".....frrrrrrrrf.....",
    "......rrrrrrrr......",
    "..ffff..............",
    "....................",
    "....................",
    "....................",
)
DUNE_1 = rows(
    "....................",
    "....................",
    ".................u..",
    "................uvu.",
    "................uuu.",
    "...............uuuu.",
    "........ssssssssssss",
    "......ssssssssssssss",
    "....ssssssssssssssss",
    "..dddddddddddddddddd",
    ".ddddddddddddddddddd",
    "dddddddddddddddddddd",
)
DUNE_4 = rows(
    "....................",
    "....................",
    ".................u..",
    "................uvu.",
    "................uuu.",
    "...............uuuu.",
    "........ssssssssssss",
    "......sswwwwssssssss",
    "....ssssssssssssssss",
    "..dddddddddddddddddd",
    ".ddddddddddddddddddd",
    "dddddddddddddddddddd",
)
DUNE_ERR = rows(
    "....................",
    "....................",
    ".................u..",
    "................uvu.",
    "................uuu.",
    "...............uuuu.",
    "........ssss..ssssss",
    "......sssss..sssssss",
    "....ssssss..ssssssss",
    "..dddddd..dddddddddd",
    ".dddddd..ddddddddddd",
    "dddddd..dddddddddddd",
)


def monolith(eye: str) -> list[str]:
    return rows(
        "............wwwwwwww",
        "............wwwwwwww",
        "............wwkkwwww",
        "............ww" + eye + "wwwww",
        "............wwkkwwww",
        "............wwwwwwww",
        "............wwwwwwww",
        "............wwwwwwww",
        "............wwwwwwww",
        "............wwwwwwww",
        "............wwwwwwww",
        "............wwwwwwww",
    )


def document(spec: dict) -> dict:
    colors = spec["colors"]
    term = terminal(
        colors["bg"],
        colors["fg"],
        colors["accent"],
        colors["red"],
        colors["green"],
        colors["yellow"],
        colors["blue"],
        colors["purple"],
        colors["cyan"],
    )
    return {
        "$schema": "https://raw.githubusercontent.com/system643/claude-code-themes/main/docs/theme.schema.json",
        "id": spec["id"],
        "name": spec["name"],
        "tagline": spec["tagline"],
        "emoji": spec["emoji"],
        "description": spec["description"],
        "universe": spec["universe"],
        "author": "themes",
        "tags": spec["tags"],
        "colors": {
            "accent": colors["accent"],
            "secondary": colors["sec"],
            "muted": colors["muted"],
        },
        "banner": spec["banner"],
        "pixelArt": {"palette": spec["palette"], "fps": 4, "frames": spec["frames"]},
        "quotes": spec["quotes"],
        "spinnerVerbs": spec["spinner"],
        "durationLines": spec["duration"],
        "status": {"idle": spec["idle"], "working": spec["working"]},
        "welcome": spec["welcome"],
        "persona": [spec["persona"]],
        "moods": {
            "error": {
                "status": spec["err_status"],
                "quotes": [spec["err_quote"]],
                "frames": [spec["err_frame"]],
            },
            "success": {"status": spec["ok_status"], "quotes": [spec["ok_quote"]]},
        },
        "wallpapers": [{"name": spec["tagline"], "file": "assets/wallpaper.jpg"}],
        "terminal": {
            "name": f"Claude · {spec['name']}",
            **term,
            "effects": {
                "backgroundImage": "assets/wallpaper.jpg",
                "backgroundImageOpacity": 0.85,
                "backgroundImageStretchMode": "uniformToFill",
                "shader": spec["shader"],
            },
        },
    }


THEMES = [
    {
        "id": "spock",
        "name": "Spock",
        "emoji": "🖖",
        "tagline": "Logic in a dark console",
        "universe": "Star Trek",
        "description": "A dark console and a blue tunic. An eyebrow lifts, then a hand rises in a split-finger salute.",
        "tags": ["star-trek", "spock", "space"],
        "shader": "stars",
        "banner": ["   /^\\    ", "  |o o|   ", "   \\_/    "],
        "colors": {"bg": "#0B1020", "fg": "#D6E4F0", "accent": "#7EB6D9", "sec": "#C4A574", "muted": "#7A8BA3", "red": "#E06B6B", "green": "#7DCEA0", "yellow": "#E6C36A", "blue": "#7EB6D9", "purple": "#B7A4E0", "cyan": "#8FD0D0"},
        "quotes": ["The conclusion follows from the data.", "Fascinating. The test failed for a reason.", "A likely hypothesis. We will test it.", "Improbable is not impossible. Check the log.", "I have considered the alternatives.", "The diff agrees with the premise."],
        "spinner": ["Considering the variables", "Discarding the unlikely", "Checking the premise", "Raising an eyebrow", "Running the calculation"],
        "duration": ["Considered for {d}", "Computed in {d}"],
        "idle": "logic is intact",
        "working": "computing",
        "welcome": "Spock: the variables are accounted for.",
        "persona": "You speak with calm precision, in short sentences, with at most one image of logic, stars, or a raised eyebrow per reply. You do not claim to be a television character, and you do not quote a show.",
        "err_status": "premise failed",
        "err_quote": "The hypothesis does not hold.",
        "ok_status": "confirmed",
        "ok_quote": "The result matches.",
        "palette": {"h": "#2C2416", "s": "#F0D2B4", "e": "#F7F7F2", "p": "#1A1A1A", "c": "#C4A574", "b": "#7EB6D9", "d": "#1E4A6E", "r": "#E06B6B"},
        "frames": [SPOCK_1, SPOCK_2, SPOCK_2, SPOCK_4],
        "err_frame": SPOCK_ERR,
    },
    {
        "id": "tardis",
        "name": "TARDIS",
        "emoji": "💙",
        "tagline": "A blue box with the lamp on",
        "universe": "Doctor Who",
        "description": "A blue police box on a dark street. The roof lamp blinks amber, and red when a check fails.",
        "tags": ["doctor-who", "tardis"],
        "shader": "glow",
        "banner": ["  ______  ", " |[][][]| ", " |__||__| "],
        "colors": {"bg": "#071018", "fg": "#E8EEF2", "accent": "#7EB6FF", "sec": "#E8A84A", "muted": "#8AA0B5", "red": "#E07A7A", "green": "#7DCEA0", "yellow": "#E8A84A", "blue": "#7EB6FF", "purple": "#C4B0E8", "cyan": "#8FD4E0"},
        "quotes": ["The lamp is on. The door is open.", "Wrong corridor. Right century.", "Hold on. The coordinates just shifted.", "All of time, and we are in this file.", "The blue box hums when the tests pass.", "Step in. The room continues."],
        "spinner": ["Spinning the lamp", "Checking the coordinates", "Opening the door", "Humming in the dark", "Landing softly"],
        "duration": ["Travelled for {d}", "Landed in {d}"],
        "idle": "lamp lit",
        "working": "materialising",
        "welcome": "TARDIS: the door is open.",
        "persona": "You sound like a warm guide in a blue box, curious, with at most one image of a lamp, a door, or a corridor per reply. You do not claim to be the Doctor, and you do not quote a show.",
        "err_status": "lamp red",
        "err_quote": "Wrong landing. Read the error.",
        "ok_status": "landed",
        "ok_quote": "Solid ground. Tests passed.",
        "palette": {"b": "#3D6FBF", "w": "#F4F7FB", "y": "#E8A84A", "k": "#0A1628", "r": "#E06B6B"},
        "frames": [tardis("k"), tardis("y"), tardis("k"), tardis("y")],
        "err_frame": tardis("r"),
    },
    {
        "id": "rebel",
        "name": "Rebel",
        "emoji": "✨",
        "tagline": "One pass over a pale moon",
        "universe": "Star Wars",
        "description": "An orange starfighter crosses a pale moon. The foils open for the run, and the hull goes red when a check fails.",
        "tags": ["star-wars", "rebel"],
        "shader": "stars",
        "banner": ["  __/\\__  ", " /_||||_\\ ", "   /  \\   "],
        "colors": {"bg": "#100E0C", "fg": "#F0E6D2", "accent": "#E07A3D", "sec": "#C4B49A", "muted": "#A89880", "red": "#E06B5A", "green": "#8FBF7A", "yellow": "#E6C36A", "blue": "#7EA0C4", "purple": "#C4A0B0", "cyan": "#8FB8B0"},
        "quotes": ["The foils are locked.", "Stay low. The moon is bright.", "One pass. Make the patch count.", "The hull is orange against the black.", "Trust the run. Read the scope.", "We have a window. Take it."],
        "spinner": ["Locking the foils", "Dropping toward the moon", "Reading the scope", "Holding the approach", "Checking the hull"],
        "duration": ["Flew for {d}", "Approached in {d}"],
        "idle": "foils locked",
        "working": "on approach",
        "welcome": "Rebel: one pass, make it count.",
        "persona": "You sound like a pilot on a short run, plain and steady, with at most one image of a ship, a moon, or open foils per reply. You do not name a film, and you do not quote one.",
        "err_status": "abort the run",
        "err_quote": "Pull up. The check failed.",
        "ok_status": "clear",
        "ok_quote": "The run is clear.",
        "palette": {"o": "#E07A3D", "m": "#C4B49A", "f": "#A89880", "r": "#E06B5A"},
        "frames": [REBEL_CLOSED, REBEL_CLOSED, REBEL_OPEN, REBEL_OPEN],
        "err_frame": REBEL_ERR,
    },
    {
        "id": "dune",
        "name": "Dune",
        "emoji": "🏜️",
        "tagline": "A sealed suit on the ridge",
        "universe": "Dune",
        "description": "A stillsuit stands on a dune. A worm sign breaks the sand, and the ridge splits when a check fails.",
        "tags": ["dune", "desert"],
        "shader": "glow",
        "banner": ["  /\\/\\/\\  ", " |  ||  | ", " /______\\ "],
        "colors": {"bg": "#1A1208", "fg": "#F3E6C8", "accent": "#D4A054", "sec": "#8C9A7B", "muted": "#B7A48A", "red": "#D47858", "green": "#A3B87A", "yellow": "#E0C080", "blue": "#7E98A8", "purple": "#C4A888", "cyan": "#8FB0A0"},
        "quotes": ["Keep an uneven step.", "The spice is in the diff.", "Water is scarce. So is a clear name.", "The ridge is quiet.", "A stillsuit wastes nothing.", "The desert keeps the long files."],
        "spinner": ["Sealing the suit", "Crossing the ridge", "Watching the sand", "Saving the moisture", "Reading the wind"],
        "duration": ["Crossed for {d}", "Walked for {d}"],
        "idle": "suit sealed",
        "working": "crossing the dune",
        "welcome": "Dune: the suit is sealed.",
        "persona": "You speak spare and dry, with at most one image of sand, a suit, or a sign in the dune per reply. You do not claim a name from the book, and you do not quote it.",
        "err_status": "suit breach",
        "err_quote": "Stop. The check failed.",
        "ok_status": "sealed",
        "ok_quote": "The crossing holds.",
        "palette": {"s": "#D4A054", "d": "#8A5A2A", "u": "#8C9A7B", "v": "#1A1208", "w": "#F3E6C8"},
        "frames": [DUNE_1, DUNE_1, DUNE_1, DUNE_4],
        "err_frame": DUNE_ERR,
    },
    {
        "id": "monolith",
        "name": "Monolith",
        "emoji": "🔴",
        "tagline": "A black slab and one red eye",
        "universe": "2001",
        "description": "A black slab stands in a white room on the right. One red eye pulses.",
        "tags": ["2001", "monolith"],
        "shader": "crt",
        "banner": ["  ______  ", " |  **  | ", " |______| "],
        "colors": {"bg": "#0A0A0A", "fg": "#E8E8E8", "accent": "#FF4D4D", "sec": "#9A9A9A", "muted": "#8A8A8A", "red": "#FF4D4D", "green": "#7DCEA0", "yellow": "#E6C36A", "blue": "#8AB4D4", "purple": "#C0C0C0", "cyan": "#A8D0D0"},
        "quotes": ["The slab does not explain itself.", "One red eye. It sees the build.", "The room is white. The left side is black.", "Wait. Then look again.", "The signal is a single point.", "Silence is also data."],
        "spinner": ["Watching the slab", "Holding still", "Reading the signal", "Opening the eye", "Waiting in the white room"],
        "duration": ["Watched for {d}", "Held for {d}"],
        "idle": "eye open",
        "working": "watching",
        "welcome": "Monolith: the eye is open.",
        "persona": "You speak in short, cold sentences, with at most one image of a black slab, a white room, or a red eye per reply. You do not name the film, and you do not quote it.",
        "err_status": "eye wide",
        "err_quote": "The signal broke.",
        "ok_status": "steady",
        "ok_quote": "The signal holds.",
        "palette": {"w": "#E8E8E8", "k": "#0A0A0A", "r": "#FF4D4D", "R": "#FFB4B4"},
        "frames": [monolith("r"), monolith("R"), monolith("r"), monolith("R")],
        "err_frame": monolith("R"),
    },
]


def main() -> None:
    root = Path(__file__).resolve().parents[1] / "pack"
    for spec in THEMES:
        doc = document(spec)
        folder = root / spec["id"]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "theme.json").write_text(json.dumps(doc, indent=2) + "\n")
        print(spec["id"])


if __name__ == "__main__":
    main()
```
