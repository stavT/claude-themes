import os
import shutil
from pathlib import Path

from themes_cli.theme import pack_dir

SHADER_FOR = {
    "spock": "starfield",
    "rebel": "rain",
    "dune": "sand",
    "great-wave": "glow",
    "drone": "glow",
}


def shader_dir() -> Path:
    override = os.environ.get("THEMES_SHADERS")
    if override:
        return Path(override)
    here = Path(__file__).resolve()
    root = here.parents[2]
    source = root / "shaders"
    if source.is_dir() and (root / "pyproject.toml").is_file() and any(source.glob("*.glsl")):
        return source
    vendor = here.parents[1] / "shaders"
    if vendor.is_dir() and any(vendor.glob("*.glsl")):
        return vendor
    bundled = here.parent / "shaders"
    if bundled.is_dir() and any(bundled.glob("*.glsl")):
        return bundled
    return source


def shader_source(theme_id: str) -> Path | None:
    name = SHADER_FOR.get(theme_id)
    if not name:
        return None
    path = shader_dir() / f"{name}.glsl"
    return path if path.is_file() else None


def wallpaper_source(theme_id: str) -> Path | None:
    path = pack_dir() / theme_id / "assets" / "wallpaper.jpg"
    return path if path.is_file() else None


def install_shader(home: Path, theme_id: str) -> Path | None:
    source = shader_source(theme_id)
    if source is None:
        return None
    dest = home / ".themes" / "shaders" / f"{theme_id}.glsl"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, dest)
    return dest


def install_wallpaper(home: Path, theme_id: str) -> Path | None:
    source = wallpaper_source(theme_id)
    if source is None:
        return None
    dest = home / ".themes" / "wallpapers" / f"{theme_id}.jpg"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, dest)
    return dest


def install_terminal_wallpaper(home: Path, theme_id: str) -> Path | None:
    """Darkened copy Terminal.app can show. It cannot tint an opaque photo."""
    source = pack_dir() / theme_id / "assets" / "wallpaper-terminal.jpg"
    if not source.is_file():
        return install_wallpaper(home, theme_id)
    dest = home / ".themes" / "wallpapers" / f"{theme_id}-terminal.jpg"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, dest)
    return dest
