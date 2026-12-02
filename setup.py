from pathlib import Path
import shutil

from setuptools import setup
from setuptools.command.build_py import build_py


class build_py_with_data(build_py):
    def run(self):
        super().run()
        target = Path(self.build_lib) / "themes_cli"
        root = Path(__file__).resolve().parent
        shutil.copytree(root / "pack", target / "pack", dirs_exist_ok=True)
        shutil.copytree(root / "shaders", target / "shaders", dirs_exist_ok=True)


setup(cmdclass={"build_py": build_py_with_data})
