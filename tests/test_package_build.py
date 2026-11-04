from __future__ import annotations

import importlib.util
from pathlib import Path
import tempfile
import unittest
import zipfile


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "build_package",
    ROOT / "tools" / "build_package.py",
)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("Could not load tools/build_package.py")
build_package = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build_package)


def _write(path: Path, text: str = "synthetic test data") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class PackageBuildTests(unittest.TestCase):
    def _source(self, directory: Path) -> Path:
        source = directory / "odyssey_toolkit"
        _write(source / "__init__.py")
        _write(directory / "LICENSE")
        _write(directory / "CHANGELOG.md")
        return source

    def test_game_shader_tool_is_bundled_under_bin(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = self._source(root)
            _write(source / "bin" / "smo-materials.exe", "stale local copy")
            tool = root / "publish"
            _write(tool / "smo-materials.exe", "published tool")
            _write(tool / "THIRD_PARTY_NOTICES.md")
            archive_path = root / "odyssey_toolkit.zip"

            build_package.build_archive(source, archive_path, tool)

            with zipfile.ZipFile(archive_path) as archive:
                names = archive.namelist()
                self.assertEqual(
                    archive.read("bin/smo-materials.exe"),
                    b"published tool",
                )

            self.assertEqual(names.count("bin/smo-materials.exe"), 1)
            self.assertIn("bin/THIRD_PARTY_NOTICES.md", names)

    def test_incomplete_game_shader_tool_folder_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = self._source(root)
            tool = root / "publish"
            _write(tool / "smo-materials.exe")

            with self.assertRaisesRegex(ValueError, "THIRD_PARTY_NOTICES"):
                build_package.build_archive(
                    source,
                    root / "odyssey_toolkit.zip",
                    tool,
                )

    def test_package_without_game_shader_tool_has_no_bin(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = self._source(root)
            archive_path = root / "odyssey_toolkit.zip"

            build_package.build_archive(source, archive_path)

            with zipfile.ZipFile(archive_path) as archive:
                self.assertFalse(
                    any(name.startswith("bin/") for name in archive.namelist())
                )


if __name__ == "__main__":
    unittest.main()
