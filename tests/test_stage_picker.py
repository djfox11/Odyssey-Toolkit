from __future__ import annotations

import unittest

from pure_module_loader import load_toolkit_module


stage_catalog = load_toolkit_module("stage_catalog")


class StagePickerSectionTests(unittest.TestCase):
    def test_labels_drop_the_kingdom_and_name_its_main_stage(self) -> None:
        sections = stage_catalog.picker_sections(
            [
                ("CapWorldHomeStage", "Cap Kingdom", "Cap Kingdom"),
                ("CapWorldTowerStage", "Cap Tower", "Cap Kingdom"),
                ("SandWorldHomeStage", "Sand Kingdom", "Sand Kingdom"),
            ]
        )

        self.assertEqual(
            [(s.group_name, s.stages) for s in sections],
            [
                (
                    "Cap Kingdom",
                    (
                        ("CapWorldHomeStage", "Main Stage"),
                        ("CapWorldTowerStage", "Cap Tower"),
                    ),
                ),
                ("Sand Kingdom", (("SandWorldHomeStage", "Main Stage"),)),
            ],
        )

    def test_unlisted_groups_follow_the_named_kingdoms(self) -> None:
        sections = stage_catalog.picker_sections(
            [
                ("CapWorldHomeZone000", "CapWorldHomeZone000", "Unlisted Zones"),
                ("CapWorldHomeStage", "Cap Kingdom", "Cap Kingdom"),
                ("DemoOpening", "DemoOpening", "Unlisted Demos"),
                ("SandWorldHomeStage", "Sand Kingdom", "Sand Kingdom"),
            ]
        )

        self.assertEqual(
            [(s.group_name, s.unlisted) for s in sections],
            [
                ("Cap Kingdom", False),
                ("Sand Kingdom", False),
                ("Unlisted Zones", True),
                ("Unlisted Demos", True),
            ],
        )
        self.assertEqual(
            sections[2].stages,
            (("CapWorldHomeZone000", "CapWorldHomeZone000"),),
        )

    def test_discovered_catalogue_groups_into_sections(self) -> None:
        entries = (
            stage_catalog.StageCatalogueEntry(
                "CapWorldHomeStage", "Cap Kingdom", "Cap Kingdom", True
            ),
            stage_catalog.StageCatalogueEntry(
                "SomeOtherStage", "SomeOtherStage", "Unlisted Stages", False
            ),
        )

        sections = stage_catalog.picker_sections(
            (e.stage_name, e.display_name, e.group_name) for e in entries
        )

        self.assertEqual(sections[0].stages, (("CapWorldHomeStage", "Main Stage"),))
        self.assertTrue(sections[1].unlisted)


if __name__ == "__main__":
    unittest.main()
