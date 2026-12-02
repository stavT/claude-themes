import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "themes"


def _files(path: Path) -> dict[str, str]:
    found = {}
    for item in path.rglob("*"):
        if not item.is_file() or "__pycache__" in item.parts or item.suffix == ".pyc":
            continue
        digest = hashlib.sha256(item.read_bytes()).hexdigest()
        found[str(item.relative_to(path))] = digest
    return found


def test_vendored_copy_matches_the_repo():
    pairs = (
        (ROOT / "src" / "themes_cli", PLUGIN / "vendor" / "themes_cli"),
        (ROOT / "pack", PLUGIN / "vendor" / "pack"),
        (ROOT / "shaders", PLUGIN / "vendor" / "shaders"),
    )
    for source, vendored in pairs:
        assert _files(source) == _files(vendored)


def _cache_plugin(tmp_path: Path) -> Path:
    cache = tmp_path / ".claude" / "plugins" / "cache" / "claude-themes" / "theme" / "0.2.1"
    shutil.copytree(
        PLUGIN,
        cache,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
    )
    return cache


def _run_set(home: Path, script: Path) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["HOME"] = str(home)
    env["THEMES_HOME"] = str(home)
    env.pop("THEMES_PACK", None)
    env.pop("THEMES_SHADERS", None)
    return subprocess.run(
        [sys.executable, str(script), "spock"],
        env=env,
        capture_output=True,
        text=True,
    )


def test_cached_plugin_sets_spock_without_a_marketplace_clone(tmp_path: Path):
    home = tmp_path / "home"
    cache = _cache_plugin(home)
    result = _run_set(home, cache / "scripts" / "theme_set.py")
    assert result.returncode == 0, result.stderr
    assert (home / ".claude" / "themes" / "spock.json").is_file()
    assert "Theme switched to spock." in result.stdout


def test_cached_plugin_without_vendor_uses_the_marketplace_clone(tmp_path: Path):
    home = tmp_path / "home"
    cache = _cache_plugin(home)
    shutil.rmtree(cache / "vendor")
    market = home / ".claude" / "plugins" / "marketplaces" / "claude-themes"
    market.mkdir(parents=True)
    for name in ("src", "pack", "shaders"):
        (market / name).symlink_to(ROOT / name)
    result = _run_set(home, cache / "scripts" / "theme_set.py")
    assert result.returncode == 0, result.stderr
    assert (home / ".claude" / "themes" / "spock.json").is_file()
