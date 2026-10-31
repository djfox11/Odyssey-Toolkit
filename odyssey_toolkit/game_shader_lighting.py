"""Lighting for game shaders on standalone imports.

A standalone model has no stage, so its lighting is chosen: neutral (Cafe
Shader Studio's cube and light), a stage's scenario (the graphics area the
stage importer would light it with), or any of the game's graphics presets.
The choices are read from the user's ROMFS and listed for Blender's enum
properties, which need their item strings kept alive.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any
import traceback

import bpy

from .game_shader_tool import lighting_spec, preset_names_from_files, preset_spec


EnumItem = tuple[str, str, str, int, int]

SOURCE_NEUTRAL = "NEUTRAL"
SOURCE_STAGE = "STAGE"
SOURCE_PRESET = "PRESET"
SOURCE_ITEMS: list[EnumItem] = [
    (
        SOURCE_STAGE,
        "Stage Scenario",
        "A stage's scenario, lit as the Stage Importer lights it",
        0,
        0,
    ),
    (
        SOURCE_PRESET,
        "Graphics Preset",
        "Any of the game's graphics presets, unturned",
        0,
        1,
    ),
    (
        SOURCE_NEUTRAL,
        "Neutral",
        "Cafe Shader Studio's neutral cube and light (no stage, sky or fog)",
        0,
        2,
    ),
]

_NO_ITEM: EnumItem = (
    "__NONE__",
    "Nothing to choose",
    "Choose the ROMFS in the Stage Importer first",
    0,
    0,
)
_SCENARIO_ITEMS: list[EnumItem] = [_NO_ITEM]
_PRESET_ITEMS: list[EnumItem] = [_NO_ITEM]
_SCENARIO_KEY: tuple[str, str, bool] | None = None
_PRESET_KEY: tuple[str, bool] | None = None


def _romfs_root(settings: Any) -> Path | None:
    from . import resolve_romfs_root

    try:
        return resolve_romfs_root(str(settings.romfs_path))
    except Exception:
        return None


def _scenario_numbers(romfs_root: Path, stage_name: str) -> tuple[int, ...]:
    from . import _WORLD_BY_STAGE

    world = _WORLD_BY_STAGE.get(stage_name, {})
    numbers = tuple(world.get("_scenario_numbers", ()))

    if numbers:
        return numbers

    from .stage_data import read_stage_scenario_numbers

    return tuple(read_stage_scenario_numbers(romfs_root, stage_name))


def scenario_preset(
    romfs_root: Path,
    stage_name: str,
    scenario: int,
) -> tuple[str | None, str]:
    """The stage lighting a scenario (or its home stage) uses, and its
    graphics preset's name ("" when it has none)."""
    from .stage_lighting import _get, _read_stage_graphics_area
    from .stage_lighting import resolve_lighting_stage

    lighting_stage = resolve_lighting_stage(romfs_root, stage_name, scenario)

    if lighting_stage is None:
        return None, ""

    area = _read_stage_graphics_area(romfs_root, lighting_stage, scenario)
    preset = str(_get(area, "PresetName", "")).strip() if area else ""
    return lighting_stage, preset


def scenario_enum_items(
    self: Any,
    context: bpy.types.Context | None,
) -> list[EnumItem]:
    """The chosen stage's scenarios, each named with its preset."""
    global _SCENARIO_KEY

    from .graphics_preset_names import preset_entry
    from .graphics_preset_picker import original_preset_names

    romfs_root = _romfs_root(self)
    stage_name = str(self.game_shader_lighting_stage)
    original = original_preset_names(context)
    key = (str(romfs_root), stage_name, original)

    if key == _SCENARIO_KEY:
        return _SCENARIO_ITEMS

    _SCENARIO_KEY = key
    _SCENARIO_ITEMS.clear()

    if romfs_root is None or stage_name in {"", "__NONE__"}:
        _SCENARIO_ITEMS.append(_NO_ITEM)
        return _SCENARIO_ITEMS

    try:
        from . import scenario_tags, _WORLD_BY_STAGE

        world = _WORLD_BY_STAGE.get(stage_name, {})

        for index, number in enumerate(
            _scenario_numbers(romfs_root, stage_name),
            start=1,
        ):
            lighting_stage, preset = scenario_preset(
                romfs_root,
                stage_name,
                number,
            )
            tags = scenario_tags(world, number)
            label = f"Scenario {number}"

            if tags:
                label += f" — {', '.join(tags)}"

            shown = preset_entry(preset).label(original) if preset else "neutral"
            label += f" · {shown}"
            description = (
                f"{lighting_stage} graphics preset {preset_entry(preset).description}"
                if preset
                else "No graphics area: neutral lighting"
            )
            _SCENARIO_ITEMS.append(
                (str(number), label, description, 0, index)
            )
    except Exception:
        print("[Odyssey Toolkit] Could not list the scenarios' lighting:")
        traceback.print_exc()
        _SCENARIO_ITEMS.clear()

    if not _SCENARIO_ITEMS:
        _SCENARIO_ITEMS.append(
            ("__NONE__", "No scenarios", f"{stage_name} has none", 0, 0)
        )

    return _SCENARIO_ITEMS


def preset_enum_items(
    self: Any,
    context: bpy.types.Context | None,
) -> list[EnumItem]:
    """The game's graphics presets, by their English names (or the game's
    Japanese ones when the preference asks for them)."""
    global _PRESET_KEY

    from .graphics_preset_names import preset_entry
    from .graphics_preset_picker import original_preset_names

    romfs_root = _romfs_root(self)
    original = original_preset_names(context)
    key = (str(romfs_root), original)

    if key == _PRESET_KEY:
        return _PRESET_ITEMS

    _PRESET_KEY = key
    _PRESET_ITEMS.clear()

    if romfs_root is not None:
        try:
            from .world_list import read_szs

            archive = read_szs(
                romfs_root / "SystemData" / "GraphicsPreset.szs"
            )
            names = preset_names_from_files(
                entry.name for entry in archive.get_files()
            )

            for index, name in enumerate(names, start=1):
                entry = preset_entry(name)
                _PRESET_ITEMS.append(
                    (name, entry.full_label(original), entry.description, 0, index)
                )
        except Exception:
            print("[Odyssey Toolkit] Could not list the graphics presets:")
            traceback.print_exc()
            _PRESET_ITEMS.clear()

    if not _PRESET_ITEMS:
        _PRESET_ITEMS.append(_NO_ITEM)

    return _PRESET_ITEMS


def standalone_lighting(settings: Any) -> tuple[str, str]:
    """The tool's --lighting value for the chosen standalone lighting, and a
    description of it for reports."""
    source = str(settings.game_shader_lighting_source)

    if source == SOURCE_PRESET:
        preset = str(settings.game_shader_lighting_preset)

        if preset and preset != "__NONE__":
            from .graphics_preset_picker import preset_label

            return preset_spec(preset), f"preset {preset_label(preset)}"

    if source == SOURCE_STAGE:
        romfs_root = _romfs_root(settings)
        stage_name = str(settings.game_shader_lighting_stage)
        scenario = str(settings.game_shader_lighting_scenario)

        if romfs_root is not None and scenario.isdigit():
            lighting_stage, _preset = scenario_preset(
                romfs_root,
                stage_name,
                int(scenario),
            )
            return (
                lighting_spec(lighting_stage, int(scenario)),
                f"{stage_name} scenario {scenario}",
            )

    return lighting_spec(None, 0), "neutral lighting"
