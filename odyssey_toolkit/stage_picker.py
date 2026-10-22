"""Stage pickers: menus with each named kingdom as a headed section of short
stage names, the unlisted stages, demos and zones in submenus below, and
type-to-search (Blender's menu search covers the submenus too).

One set of menus per setting they choose: the Stage Importer's stage and
the game-shader lighting stage for standalone models.
"""

from __future__ import annotations

from typing import Any

import bpy
from bpy.props import StringProperty
from bpy.types import Menu, Operator

from .stage_catalog import UNLISTED_GROUPS, PickerSection, picker_sections


# The scene settings a picker can set.
TARGET_SETTINGS = ("kingdom", "game_shader_lighting_stage")


def stage_sections() -> tuple[PickerSection, ...]:
    """The loaded stages (Stage Importer order) as picker sections."""
    from . import _KINGDOM_ENUM_ITEMS, _WORLD_BY_STAGE

    entries = []

    for item in _KINGDOM_ENUM_ITEMS:
        world = _WORLD_BY_STAGE.get(item[0])

        if world is None:
            continue

        entries.append(
            (
                item[0],
                str(world.get("_display_name", item[0])),
                str(world.get("_group_name", "")),
            )
        )

    return picker_sections(entries)


class SMO_OT_pick_stage(Operator):
    bl_idname = "smo.pick_stage"
    bl_label = "Pick Stage"
    bl_options = {"INTERNAL"}

    stage: StringProperty(options={"HIDDEN", "SKIP_SAVE"})
    target: StringProperty(
        default="kingdom",
        options={"HIDDEN", "SKIP_SAVE"},
    )

    @classmethod
    def description(
        cls,
        context: bpy.types.Context,
        properties: Any,
    ) -> str:
        return f"Choose {properties.stage}"

    def execute(self, context: bpy.types.Context) -> set[str]:
        if self.target not in TARGET_SETTINGS:
            self.report({"ERROR"}, f"Unknown stage setting {self.target!r}.")
            return {"CANCELLED"}

        setattr(context.scene.smo_settings, self.target, self.stage)
        return {"FINISHED"}


def _draw_stages(
    layout: Any,
    stages: tuple[tuple[str, str], ...],
    target: str,
) -> None:
    for stage_name, label in stages:
        operator = layout.operator(SMO_OT_pick_stage.bl_idname, text=label)
        operator.stage = stage_name
        operator.target = target


def _group_drawer(group_name: str, target: str) -> Any:
    """A menu draw function listing one group's stages (Blender wants
    exactly (self, context))."""

    def draw(self: Menu, context: bpy.types.Context) -> None:
        for section in stage_sections():
            if section.group_name == group_name:
                _draw_stages(self.layout, section.stages, target)

    return draw


def _make_menus(name: str, target: str) -> tuple[type, ...]:
    """The picker menu for one setting, and its unlisted submenus."""
    submenus = {}

    for index, group_name in enumerate(UNLISTED_GROUPS):
        submenus[group_name] = type(
            f"{name}_unlisted_{index}",
            (Menu,),
            {
                "bl_idname": f"{name}_unlisted_{index}",
                "bl_label": group_name,
                "draw": _group_drawer(group_name, target),
            },
        )

    def draw(self: Menu, context: bpy.types.Context) -> None:
        layout = self.layout
        sections = stage_sections()

        if not sections:
            layout.label(text="Choose the ROMFS folder first.", icon="INFO")
            return

        named = [section for section in sections if not section.unlisted]
        unlisted = [section for section in sections if section.unlisted]

        for index, section in enumerate(named):
            if index:
                layout.separator()

            layout.label(text=section.group_name)
            _draw_stages(layout, section.stages, target)

        if unlisted:
            layout.separator()

        for section in unlisted:
            layout.menu(
                submenus[section.group_name].bl_idname,
                text=f"{section.group_name} ({len(section.stages)})",
            )

    menu = type(
        name,
        (Menu,),
        {
            "bl_idname": name,
            "bl_label": "Stages",
            "bl_options": {"SEARCH_ON_KEY_PRESS"},
            "draw": draw,
        },
    )
    return (menu, *submenus.values())


STAGE_MENUS = _make_menus("SMO_MT_stage_picker", "kingdom")
LIGHTING_STAGE_MENUS = _make_menus(
    "SMO_MT_game_shader_stage_picker",
    "game_shader_lighting_stage",
)
STAGE_MENU = STAGE_MENUS[0].bl_idname
LIGHTING_STAGE_MENU = LIGHTING_STAGE_MENUS[0].bl_idname

CLASSES = (SMO_OT_pick_stage, *STAGE_MENUS, *LIGHTING_STAGE_MENUS)
