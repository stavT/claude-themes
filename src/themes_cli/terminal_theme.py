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
