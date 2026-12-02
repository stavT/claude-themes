"""Terminal.app profile dictionaries.

Color and font values are NSKeyedArchiver archives, which is what
com.apple.Terminal stores under Window Settings. The field names match
profiles Terminal writes itself: TextBoldColor (not BoldTextColor),
FontHeightSpacing for line spacing, and BackgroundImagePath as an archived
path string. NSColor uses the NSRGB / NSColorSpace encoding that
NSKeyedUnarchiver accepts for Terminal.app.
"""

import plistlib
from pathlib import Path

from themes_cli.theme import Theme

# Order matches Terminal.app's ANSI palette slots 0–15.
_ANSI_KEYS = (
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
_ANSI_FIELDS = (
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

FONT_NAME = "Menlo-Regular"
FONT_SIZE = 13.0
LINE_SPACING = 1.0


def profile_name(theme_name: str) -> str:
    return f"Claude · {theme_name}"


def _components(hex_color: str) -> tuple[float, float, float, float]:
    raw = hex_color.lstrip("#")
    red, green, blue = (int(raw[i : i + 2], 16) / 255 for i in (0, 2, 4))
    return red, green, blue, 1.0


def _component_text(components: tuple[float, float, float, float]) -> str:
    parts = []
    for value in components:
        text = f"{value:.6f}".rstrip("0").rstrip(".")
        parts.append(text or "0")
    return " ".join(parts)


def archive_color(hex_color: str) -> bytes:
    """NSKeyedArchiver blob for an opaque device RGB NSColor."""
    text = _component_text(_components(hex_color))
    color = {
        "NSRGB": (text + "\0").encode(),
        "NSColorSpace": 1,
        "NSLinearExposure": b"0",
        "NSComponents": text.encode(),
        "$class": plistlib.UID(1),
    }
    klass = {"$classname": "NSColor", "$classes": ["NSColor", "NSObject"]}
    return plistlib.dumps(
        {
            "$version": 100000,
            "$archiver": "NSKeyedArchiver",
            "$top": {"root": plistlib.UID(2)},
            "$objects": ["$null", klass, color],
        },
        fmt=plistlib.FMT_BINARY,
    )


def archive_font(name: str = FONT_NAME, size: float = FONT_SIZE) -> bytes:
    """NSKeyedArchiver blob for an NSFont. NSfFlags 16 is the value Terminal stores."""
    font = {
        "NSName": plistlib.UID(2),
        "NSSize": float(size),
        "NSfFlags": 16,
        "$class": plistlib.UID(1),
    }
    klass = {"$classname": "NSFont", "$classes": ["NSFont", "NSObject"]}
    return plistlib.dumps(
        {
            "$version": 100000,
            "$archiver": "NSKeyedArchiver",
            "$top": {"root": plistlib.UID(3)},
            "$objects": ["$null", klass, name, font],
        },
        fmt=plistlib.FMT_BINARY,
    )


def archive_string(text: str) -> bytes:
    """NSKeyedArchiver blob whose root object is a plain string.

    BackgroundImagePath is stored this way in Terminal profiles: a data
    value, not a <string>, whose archive contains the filesystem path.
    """
    return plistlib.dumps(
        {
            "$version": 100000,
            "$archiver": "NSKeyedArchiver",
            "$top": {"root": plistlib.UID(1)},
            "$objects": ["$null", text],
        },
        fmt=plistlib.FMT_BINARY,
    )


def decode_color(data: bytes) -> tuple[float, float, float, float]:
    root = _root(data)
    raw = root["NSRGB"]
    text = raw.split(b"\0", 1)[0].decode()
    red, green, blue, alpha = (float(part) for part in text.split())
    return red, green, blue, alpha


def decode_string(data: bytes) -> str:
    root = _root(data)
    if not isinstance(root, str):
        raise ValueError("archived value is not a string")
    return root


def _root(data: bytes):
    archive = plistlib.loads(data)
    uid = archive["$top"]["root"]
    return archive["$objects"][uid.data]


def build_profile(theme: Theme, image_path: Path) -> dict:
    terminal = theme.raw["terminal"]
    name = profile_name(theme.name)
    profile = {
        "name": name,
        "type": "Window Settings",
        "ProfileCurrentVersion": 2.07,
        "BackgroundColor": archive_color(terminal["background"]),
        "TextColor": archive_color(terminal["foreground"]),
        "TextBoldColor": archive_color(terminal["foreground"]),
        "CursorColor": archive_color(terminal["cursorColor"]),
        "SelectionColor": archive_color(terminal["selectionBackground"]),
        "Font": archive_font(),
        "FontAntialias": True,
        "FontHeightSpacing": LINE_SPACING,
        "FontWidthSpacing": LINE_SPACING,
        "BackgroundBlur": 0,
        "BackgroundImagePath": archive_string(str(image_path)),
    }
    for key, field in zip(_ANSI_KEYS, _ANSI_FIELDS):
        profile[key] = archive_color(terminal[field])
    return profile


def install_profile(plist: dict, theme: Theme, image_path: Path) -> dict:
    updated = dict(plist)
    settings = dict(updated.get("Window Settings") or {})
    name = profile_name(theme.name)
    settings[name] = build_profile(theme, image_path)
    updated["Window Settings"] = settings
    updated["Default Window Settings"] = name
    updated["Startup Window Settings"] = name
    return updated


def verify_profile(plist: dict, theme: Theme, image_path: Path) -> None:
    name = profile_name(theme.name)
    settings = plist.get("Window Settings")
    if not isinstance(settings, dict) or name not in settings:
        raise RuntimeError(
            f"Terminal profile {name!r} is not in com.apple.Terminal Window Settings. "
            "The background was not changed."
        )
    profile = settings[name]
    if not isinstance(profile, dict):
        raise RuntimeError(f"Terminal profile {name!r} is not a settings dictionary.")
    if profile.get("name") != name or profile.get("type") != "Window Settings":
        raise RuntimeError(f"Terminal profile {name!r} is missing its name or type.")
    if profile.get("FontHeightSpacing") != LINE_SPACING or profile.get("FontWidthSpacing") != LINE_SPACING:
        raise RuntimeError(f"Terminal profile {name!r} does not have line spacing 1.0.")
    if "TextBoldColor" not in profile:
        raise RuntimeError(f"Terminal profile {name!r} is missing TextBoldColor.")
    background = decode_color(profile["BackgroundColor"])
    expected = _components(theme.raw["terminal"]["background"])
    if any(abs(got - want) > 1 / 255 for got, want in zip(background, expected)):
        raise RuntimeError(f"Terminal profile {name!r} background is {background}, not {expected}.")
    path = decode_string(profile["BackgroundImagePath"])
    if path != str(image_path):
        raise RuntimeError(f"Terminal profile {name!r} background image is {path!r}, not {image_path}.")
    if plist.get("Default Window Settings") != name or plist.get("Startup Window Settings") != name:
        raise RuntimeError(f"Terminal did not switch the default profile to {name!r}.")
