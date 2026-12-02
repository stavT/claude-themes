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


def with_wallpaper(profile: dict, path: str) -> dict:
    updated = dict(profile)
    updated["Background Image Location"] = path
    return updated


# Names Terminal.app reads from an imported .terminal profile.
_PROFILE_COLORS = (
    ("BackgroundColor", "background"),
    ("TextColor", "foreground"),
    ("BoldTextColor", "foreground"),
    ("CursorColor", "cursorColor"),
    ("SelectionColor", "selectionBackground"),
)
_ANSI_COLORS = (
    "ANSIBlackColor",
    "ANSIRedColor",
    "ANSIGreenColor",
    "ANSIYellowColor",
    "ANSIBlueColor",
    "ANSIMagentaColor",
    "ANSICyanColor",
    "ANSIWhiteColor",
    "ANSIBrightBlackColor",
    "ANSIBrightRedColor",
    "ANSIBrightGreenColor",
    "ANSIBrightYellowColor",
    "ANSIBrightBlueColor",
    "ANSIBrightMagentaColor",
    "ANSIBrightCyanColor",
    "ANSIBrightWhiteColor",
)


def terminal_app_plist(theme: Theme, wallpaper: str | None = None) -> str:
    terminal = theme.raw["terminal"]
    colors = [(name, terminal[key]) for name, key in _PROFILE_COLORS]
    for name, key in zip(_ANSI_COLORS, _ANSI):
        colors.append((name, terminal[key]))
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">',
        '<plist version="1.0"><dict>',
        "<key>name</key>",
        f"<string>Claude · {theme.name}</string>",
        "<key>type</key><string>Window Settings</string>",
        "<key>ProfileCurrentVersion</key><real>2.07</real>",
    ]
    for name, hex_color in colors:
        red, green, blue = (int(hex_color.lstrip("#")[i : i + 2], 16) / 255 for i in (0, 2, 4))
        lines.append(f"<key>{name}</key><dict>")
        lines.append(f"<key>Red Component</key><real>{red}</real>")
        lines.append(f"<key>Green Component</key><real>{green}</real>")
        lines.append(f"<key>Blue Component</key><real>{blue}</real>")
        lines.append("<key>Color Space</key><string>sRGB</string></dict>")
    # Terminal.app shows this image full-bleed. It has no tint control for an
    # opaque photo, so the path is a darkened copy and the background color
    # fills anything the image does not cover.
    if wallpaper:
        lines.append("<key>BackgroundImagePath</key>")
        lines.append(f"<string>{wallpaper}</string>")
    lines.append("</dict></plist>")
    return "\n".join(lines) + "\n"


def osc_payload(theme: Theme) -> str:
    terminal = theme.raw["terminal"]
    chunks = [
        f"\033]10;{terminal['foreground']}\033\\",
        f"\033]11;{terminal['background']}\033\\",
        f"\033]12;{terminal['cursorColor']}\033\\",
        f"\033]0;Claude · {theme.name}\033\\",
    ]
    for index, key in enumerate(_ANSI):
        chunks.append(f"\033]4;{index};{terminal[key]}\033\\")
    return "".join(chunks)
