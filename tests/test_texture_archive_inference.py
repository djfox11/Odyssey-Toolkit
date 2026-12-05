from __future__ import annotations

import unittest

from pure_module_loader import load_toolkit_module


resource_rules = load_toolkit_module("resource_rules")
infer = resource_rules.infer_texture_archive

# A slice of ObjectData's shared texture archives.
ARCHIVES = (
    "CapWorldHomeStageTexture.szs",
    "CityManTexture.szs",
    "CityWomanTexture.szs",
    "CityWorldBuildingInsideStageTexture.szs",
    "CityWorldHomeStageTexture.szs",
    "MarioHeadTexture.szs",
    "PeachWorldCastleTexture.szs",
    "PeachWorldHomeStageTexture.szs",
)


class TextureArchiveInferenceTests(unittest.TestCase):
    def test_citizens_find_the_shared_citizen_archive(self) -> None:
        for model in ("CityManHall", "CityManSit", "CityManUmbrella"):
            with self.subTest(model=model):
                self.assertEqual(infer(ARCHIVES, model), "CityManTexture.szs")

    def test_interior_finds_its_stage_archive(self) -> None:
        self.assertEqual(
            infer(ARCHIVES, "CityWorldBuildingInside000"),
            "CityWorldBuildingInsideStageTexture.szs",
        )

    def test_kingdom_parts_fall_back_to_the_home_stage(self) -> None:
        # "CityWorld" matches both City stage archives equally: the home stage
        # breaks the tie.
        self.assertEqual(
            infer(ARCHIVES, "CityWorldHomeFence001"),
            "CityWorldHomeStageTexture.szs",
        )
        self.assertEqual(
            infer(ARCHIVES, "CityWorldStreetLamp"),
            "CityWorldHomeStageTexture.szs",
        )

    def test_short_or_unrelated_matches_are_rejected(self) -> None:
        self.assertIsNone(infer(ARCHIVES, "Kuribo"))
        self.assertIsNone(infer(ARCHIVES, "Cap"))

    def test_an_unbroken_tie_is_rejected(self) -> None:
        self.assertIsNone(
            infer(("CityManTexture.szs", "CityMapTexture.szs"), "CityMa")
        )

    def test_only_texture_archives_count_and_case_is_ignored(self) -> None:
        self.assertIsNone(infer(("CityManHall.szs",), "CityManHall"))
        self.assertEqual(
            infer(("CITYMANTEXTURE.SZS",), "CityManHall"),
            "CITYMANTEXTURE.SZS",
        )
        self.assertIsNone(infer((), "CityManHall"))


if __name__ == "__main__":
    unittest.main()
