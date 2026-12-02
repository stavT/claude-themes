#!/usr/bin/env python3
"""Brace-check theme shaders and compile them when glslangValidator is on PATH."""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from themes_cli.assets import SHADER_FOR
HARNESS = """#version 330 core
uniform vec3 iResolution;
uniform float iTime;
out vec4 fragColorOut;
void mainImage(out vec4 fragColor, in vec2 fragCoord);
void main() {
    mainImage(fragColorOut, gl_FragCoord.xy);
}
"""


def main() -> int:
    compile_requested = "--compile" in sys.argv
    compiler = shutil.which("glslangValidator")
    shaders = sorted((ROOT / "shaders").glob("*.glsl"))
    expected = {f"{name}.glsl" for name in SHADER_FOR.values()}
    found = {path.name for path in shaders}
    if found != expected:
        print(f"shaders {sorted(found)} do not match {sorted(expected)}", file=sys.stderr)
        return 1
    for path in shaders:
        text = path.read_text()
        if "void mainImage" not in text or text.count("{") != text.count("}"):
            print(f"{path.name} is not a mainImage shader", file=sys.stderr)
            return 1
        if not compile_requested:
            continue
        if compiler is None:
            print("glslangValidator is not installed", file=sys.stderr)
            return 1
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / path.name
            source.write_text(HARNESS + text)
            proc = subprocess.run(
                [compiler, "-S", "frag", source],
                capture_output=True,
                text=True,
                check=False,
            )
        if proc.returncode != 0:
            print(path.name, file=sys.stderr)
            print(proc.stdout + proc.stderr, file=sys.stderr)
            return proc.returncode
    print(f"{len(shaders)} shaders")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
