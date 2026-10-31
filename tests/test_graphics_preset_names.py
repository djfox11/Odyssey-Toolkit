from __future__ import annotations

import unittest

from pure_module_loader import load_toolkit_module


names = load_toolkit_module("graphics_preset_names")


class GraphicsPresetNameTests(unittest.TestCase):
    def test_every_preset_is_listed_once(self) -> None:
        listed = [name for _, presets in names.PRESET_GROUPS for name, _ in presets]

        self.assertEqual(len(listed), len(set(listed)))
        self.assertTrue(names.UNUSED_PRESETS <= set(listed))

    def test_labels_are_english_unless_the_originals_are_asked_for(self) -> None:
        entry = names.preset_entry("森青空(森エリア)")

        self.assertEqual(entry.label(), "Blue sky (forest area)")
        self.assertEqual(entry.full_label(), "Wooded Kingdom: Blue sky (forest area)")
        self.assertEqual(entry.label(original=True), "森青空(森エリア)")
        self.assertIn("森青空(森エリア)", entry.description)

    def test_unused_presets_are_marked(self) -> None:
        self.assertEqual(
            names.preset_entry("砂漠朝").label(),
            "Morning" + names.UNUSED_SUFFIX,
        )

    def test_unknown_presets_keep_their_names_under_other(self) -> None:
        entry = names.preset_entry("ModdedPreset")

        self.assertEqual(entry.section, names.OTHER_SECTION)
        self.assertEqual(entry.full_label(), "ModdedPreset")

    def test_sections_follow_the_table_and_skip_empty_ones(self) -> None:
        sections = names.preset_sections(
            ["ModdedPreset", "雪青空", "帽子EX転がり", "帽子の里満月", "Default"]
        )

        self.assertEqual(
            [
                (section, [entry.name for entry in entries])
                for section, entries in sections
            ],
            [
                ("Cap Kingdom", ["帽子の里満月", "帽子EX転がり"]),
                ("Snow Kingdom", ["雪青空"]),
                ("Shared and Sublevel Skies", ["Default"]),
                ("Other", ["ModdedPreset"]),
            ],
        )


if __name__ == "__main__":
    unittest.main()
