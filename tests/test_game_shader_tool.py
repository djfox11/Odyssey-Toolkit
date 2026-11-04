from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from pure_module_loader import load_toolkit_module


game_shader_tool = load_toolkit_module("game_shader_tool")


class GameShaderToolTests(unittest.TestCase):
    def test_custom_tool_path_wins_over_bundled_copy(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            bundled = root / "addon" / "bin" / game_shader_tool.TOOL_FILE_NAME
            bundled.parent.mkdir(parents=True)
            bundled.write_bytes(b"")
            custom = root / "tools" / game_shader_tool.TOOL_FILE_NAME
            custom.parent.mkdir()
            custom.write_bytes(b"")

            self.assertEqual(
                game_shader_tool.resolve_tool_path("", root / "addon"),
                bundled,
            )
            self.assertEqual(
                game_shader_tool.resolve_tool_path(str(custom), root / "addon"),
                custom,
            )
            self.assertEqual(
                game_shader_tool.resolve_tool_path(
                    str(custom.parent),
                    root / "addon",
                ),
                custom,
            )
            self.assertIsNone(
                game_shader_tool.resolve_tool_path(
                    str(root / "missing.exe"),
                    root / "addon",
                )
            )

    def test_missing_bundled_tool_is_none(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            self.assertIsNone(
                game_shader_tool.resolve_tool_path("", Path(directory))
            )

    def test_lighting_spec_uses_scenario_or_neutral_lighting(self) -> None:
        self.assertEqual(
            game_shader_tool.lighting_spec("CapWorldHomeStage", 1),
            "CapWorldHomeStage/scenario1",
        )
        self.assertEqual(game_shader_tool.lighting_spec(None, 3), "css")

    def test_export_command_reads_archives_from_list(self) -> None:
        command = game_shader_tool.export_command(
            Path("C:/tool/smo-materials.exe"),
            Path("D:/romfs"),
            Path("C:/cache/Cap_Scenario1"),
            Path("C:/cache/Cap_Scenario1/archives.txt"),
            "CapWorldHomeStage/scenario1",
        )

        self.assertEqual(command[1:3], ["export", str(Path("D:/romfs"))])
        self.assertIn(f"@{Path('C:/cache/Cap_Scenario1/archives.txt')}", command)
        self.assertEqual(
            command[command.index("--lighting") + 1],
            "CapWorldHomeStage/scenario1",
        )
        self.assertIn("--no-meshes", command)
        self.assertIn("--json", command)

    def test_archive_list_is_sorted_and_unique(self) -> None:
        archives = game_shader_tool.sorted_archives(
            ["Kuribo", " kakku", "Kuribo", "", "CapWorldHomeStage000"]
        )

        self.assertEqual(
            archives,
            ("CapWorldHomeStage000", "kakku", "Kuribo"),
        )

        with tempfile.TemporaryDirectory() as directory:
            path = game_shader_tool.write_archive_list(
                Path(directory) / "package",
                archives,
            )
            self.assertEqual(
                path.read_text(encoding="utf-8").splitlines(),
                list(archives),
            )

    def test_package_directory_is_safe_per_scenario(self) -> None:
        self.assertEqual(
            game_shader_tool.package_directory(
                Path("cache"),
                "Cap World/Home",
                2,
            ),
            Path("cache") / "Cap_World_Home_Scenario2",
        )

    def test_preset_names_skip_the_index_and_other_files(self) -> None:
        self.assertEqual(
            game_shader_tool.preset_names_from_files(
                [
                    "GraphicsPresetList.byml",
                    "都市青空.byml",
                    "都市青空.baglcc",
                    "CapWorld.byml",
                    "sub/Nested.byml",
                ]
            ),
            ("CapWorld", "Nested", "都市青空"),
        )

    def test_preset_spec_names_the_preset(self) -> None:
        self.assertEqual(
            game_shader_tool.preset_spec("都市夜空"),
            "preset:都市夜空",
        )

    def test_model_packages_differ_by_lighting_not_archive_order(self) -> None:
        root = Path("cache")
        day = game_shader_tool.model_package_directory(
            root,
            ["Kuribo", "KuriboHat"],
            "preset:都市青空",
        )

        self.assertEqual(
            day,
            game_shader_tool.model_package_directory(
                root,
                ["KuriboHat", "Kuribo"],
                "preset:都市青空",
            ),
        )
        self.assertNotEqual(
            day,
            game_shader_tool.model_package_directory(
                root,
                ["Kuribo", "KuriboHat"],
                "css",
            ),
        )
        self.assertEqual(day.parent, root / "Models")
        self.assertTrue(day.name.startswith("Kuribo_"))

    def test_parse_result_reads_last_json_line(self) -> None:
        result = game_shader_tool.parse_result(
            "up to date\n"
            '{"package": "C:\\\\cache\\\\package.json", "materials": 12, '
            '"skipped": [{"archive": "Missing", "error": "not found"}], '
            '"status": "cached"}\n',
            0,
        )

        self.assertTrue(result.succeeded)
        self.assertEqual(result.status, "cached")
        self.assertEqual(result.package_path, Path("C:/cache/package.json"))
        self.assertEqual(result.material_count, 12)
        self.assertEqual(result.skipped, (("Missing", "not found"),))

    def test_parse_result_reports_missing_opengl(self) -> None:
        result = game_shader_tool.parse_result(
            '{"status": "no-opengl", "message": "OpenGL 3.3 only"}',
            game_shader_tool.EXIT_NO_OPENGL,
        )

        self.assertFalse(result.succeeded)
        self.assertIn("OpenGL 4.5", game_shader_tool.describe_failure(result))

    def test_parse_result_without_status_is_an_error(self) -> None:
        result = game_shader_tool.parse_result("Unhandled exception", 2)

        self.assertFalse(result.succeeded)
        self.assertEqual(result.message, "Unhandled exception")

    def test_failed_exit_code_overrides_ok_status(self) -> None:
        result = game_shader_tool.parse_result('{"status": "ok"}', 2)

        self.assertFalse(result.succeeded)

    def test_progress_lines_name_their_archive(self) -> None:
        archives = {"Kuribo", "Kakku"}

        self.assertEqual(
            game_shader_tool.progress_archive(
                "Kuribo: 3 visible meshes, action Wait frame 0",
                archives,
            ),
            "Kuribo",
        )
        self.assertEqual(
            game_shader_tool.progress_archive(
                "Kakku: skipped (not found)",
                archives,
            ),
            "Kakku",
        )
        self.assertIsNone(
            game_shader_tool.progress_archive("  lighting: baked", archives)
        )


if __name__ == "__main__":
    unittest.main()
