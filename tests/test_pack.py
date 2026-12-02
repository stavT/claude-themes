from themes_cli.theme import failing_contrast, load_pack, pack_dir


EXPECTED = {
    "spock": ("Spock", "🖖", "on the bridge", "stars"),
    "rebel": ("Rebel", "✨", "foils locked", "stars"),
    "dune": ("Dune", "🏜️", "suit sealed", "glow"),
    "great-wave": ("Great Wave", "🌊", "on the water", "glow"),
    "drone": ("Drone", "🚁", "on station", "glow"),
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
            "rebel": "The foils are locked.",
            "dune": "Keep an uneven step.",
            "great-wave": "The curl holds the boats.",
            "drone": "Hold the altitude.",
        }[theme_id]
        assert len(theme.raw["quotes"]) == 6
        assert len(theme.raw["spinnerVerbs"]) == 5
        assert len(theme.raw["banner"]) == 3
        assert all(len(line) == 10 for line in theme.raw["banner"])
        frames = theme.raw["pixelArt"]["frames"]
        if theme_id == "spock":
            assert theme.raw["pixelArt"]["fps"] == 4
            assert len(frames) == 4
            assert all(len(frame) == 40 and all(len(row) == 45 for row in frame) for frame in frames)
            assert theme.raw["presentation"] == "window"
            assert theme.raw["status"]["activities"] == ["on the bridge", "at the science station"]
        elif theme_id == "great-wave":
            assert theme.raw["pixelArt"]["fps"] == 4
            assert len(frames) == 4
            assert all(len(frame) == 44 and all(len(row) == 48 for row in frame) for frame in frames)
            assert theme.raw["presentation"] == "window"
            assert theme.raw["status"]["activities"] == ["on the water", "under the curl"]
        elif theme_id == "rebel":
            assert theme.raw["pixelArt"]["fps"] == 4
            assert len(frames) == 4
            assert all(len(frame) == 28 and all(len(row) == 64 for row in frame) for frame in frames)
            assert theme.raw["presentation"] == "window"
        elif theme_id == "dune":
            assert theme.raw["pixelArt"]["fps"] == 4
            assert len(frames) == 4
            assert all(len(frame) == 40 and all(len(row) == 58 for row in frame) for frame in frames)
            assert theme.raw["presentation"] == "window"
        elif theme_id == "drone":
            assert theme.raw["pixelArt"]["fps"] == 4
            assert len(frames) == 4
            assert all(len(frame) == 22 and all(len(row) == 64 for row in frame) for frame in frames)
            assert theme.raw["presentation"] == "window"
            assert theme.raw["status"]["activities"] == ["on station", "holding position"]
            assert theme.raw["moods"]["error"]["status"] == "Failsafe: RTL"
            assert theme.raw["moods"]["success"]["status"] == "Mission complete"
        else:
            assert theme.raw["pixelArt"]["fps"] == 4
            assert len(frames) == 4
            assert all(len(frame) == 12 and all(len(row) == 20 for row in frame) for frame in frames)
        small = theme.raw["pixelArt"]["small"]["frames"]
        assert len(small) == 4
        assert all(0 < len(frame) <= 12 and len(frame) % 2 == 0 for frame in small)
        assert all(len(frame) // 2 <= 6 for frame in small)
        assert "sounds" not in theme.raw
        assert isinstance(theme.raw["persona"], list) and len(theme.raw["persona"]) == 1
        assert failing_contrast(theme) == []


def test_animation_beats():
    themes = {theme.id: theme for theme in load_pack(pack_dir())}
    spock_frames = themes["spock"].raw["pixelArt"]["frames"]
    assert spock_frames[0] != spock_frames[1]
    assert spock_frames[1] != spock_frames[2]
    assert spock_frames[0] != spock_frames[3]
    rebel_frames = themes["rebel"].raw["pixelArt"]["frames"]
    assert rebel_frames[0] != rebel_frames[1]
    assert themes["dune"].raw["pixelArt"]["frames"][0] != themes["dune"].raw["pixelArt"]["frames"][1]
    drone_frames = themes["drone"].raw["pixelArt"]["frames"]
    assert drone_frames[0] != drone_frames[1]
    assert drone_frames[1] != drone_frames[2]
    wave_frames = themes["great-wave"].raw["pixelArt"]["frames"]
    assert "t" in "".join(wave_frames[1])
    assert "N" in "".join(wave_frames[1])
    assert wave_frames[0] != wave_frames[1]
    assert wave_frames[1] != wave_frames[2]
    assert wave_frames[2] != wave_frames[3]
