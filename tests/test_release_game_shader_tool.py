from __future__ import annotations

import importlib.util
from pathlib import Path
import tempfile
import unittest
import zipfile


ROOT = Path(__file__).resolve().parents[1]


def load_tool(name: str) -> object:
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load tools/{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


pin_tool = load_tool("game_shader_tool_pin")
validate_package = load_tool("validate_package")


class GameShaderToolPinTests(unittest.TestCase):
    def write_tool(self, folder: Path, exe: bytes = b"exe") -> None:
        (folder / "smo-materials.exe").write_bytes(exe)
        (folder / "THIRD_PARTY_NOTICES.md").write_bytes(b"notices")

    def test_a_pinned_folder_verifies(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            self.write_tool(folder)
            pin = pin_tool.make_pin(folder, "1.2.3")

            self.assertEqual(pin["tag"], "smo-materials-v1.2.3")
            self.assertEqual(pin_tool.verify(folder, pin), [])

    def test_a_changed_or_missing_file_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            self.write_tool(folder)
            pin = pin_tool.make_pin(folder, "1.2.3")
            self.write_tool(folder, exe=b"another build")
            (folder / "THIRD_PARTY_NOTICES.md").unlink()

            self.assertEqual(
                pin_tool.verify(folder, pin),
                [
                    "smo-materials.exe does not match the pinned SHA-256",
                    f"THIRD_PARTY_NOTICES.md is missing from {folder}",
                ],
            )

    def test_the_repository_pin_is_well_formed(self) -> None:
        pin = pin_tool.read_pin()

        self.assertTrue(pin["tag"].startswith(pin_tool.TAG_PREFIX))
        self.assertTrue(
            all(len(value) == 64 for value in pin["files"].values())
        )


class ReleaseArchiveTests(unittest.TestCase):
    def archive(self, directory: str, with_tool: bool) -> Path:
        wheel = "wheels/oead-test-cp311-cp311-win_amd64.whl"
        path = Path(directory) / "odyssey_toolkit.zip"
        names = ["CHANGELOG.md", "LICENSE", "__init__.py", "blender_manifest.toml", wheel]
        if with_tool:
            names += ["bin/smo-materials.exe", "bin/THIRD_PARTY_NOTICES.md"]
        with zipfile.ZipFile(path, "w") as archive:
            for name in names:
                archive.writestr(name, b"synthetic test data")
        return path

    def test_a_release_without_the_tool_is_refused(self) -> None:
        manifest = {"wheels": ["./wheels/oead-test-cp311-cp311-win_amd64.whl"]}

        with tempfile.TemporaryDirectory() as directory:
            validate_package.validate_archive(self.archive(directory, False), manifest)
            with self.assertRaisesRegex(ValueError, "missing the game shader tool"):
                validate_package.validate_archive(
                    self.archive(directory, False),
                    manifest,
                    require_game_shader_tool=True,
                )
            validate_package.validate_archive(
                self.archive(directory, True),
                manifest,
                require_game_shader_tool=True,
            )


if __name__ == "__main__":
    unittest.main()
