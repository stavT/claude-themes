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
