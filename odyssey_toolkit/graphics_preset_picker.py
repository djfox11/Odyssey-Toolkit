"""Graphics preset picker: a menu with each section (kingdoms, cutscenes,
menus, shared skies, tests) as a submenu of English preset names, or the
game's own Japanese names when the preference asks for them, and
type-to-search (Blender's menu search covers the submenus too).
"""

from __future__ import annotations

from typing import Any

import bpy
from bpy.props import StringProperty
from bpy.types import Menu, Operator

from .graphics_preset_names import SECTIONS, preset_entry, preset_sections


FIRST_OTHER_SECTION = "Cutscenes"


def original_preset_names(context: bpy.types.Context | None = None) -> bool:
    """Whether the preference lists presets by the game's Japanese names."""
    from . import get_addon_preferences

    preferences = get_addon_preferences(context)
    return bool(getattr(preferences, "original_preset_names", False))


def preset_label(
    name: str,
    context: bpy.types.Context | None = None,
    with_section: bool = True,
) -> str:
    """A preset's name as the picker shows it."""
    entry = preset_entry(name)
    original = original_preset_names(context)
    return entry.full_label(original) if with_section else entry.label(original)


def _sections(context: bpy.types.Context) -> tuple[Any, ...]:
    from .game_shader_lighting import preset_enum_items

    names = [
        item[0]
        for item in preset_enum_items(context.scene.smo_settings, context)
        if item[0] != "__NONE__"
    ]
    return preset_sections(names)


class SMO_OT_pick_graphics_preset(Operator):
    bl_idname = "smo.pick_graphics_preset"
    bl_label = "Pick Graphics Preset"
    bl_options = {"INTERNAL"}

    preset: StringProperty(options={"HIDDEN", "SKIP_SAVE"})

    @classmethod
    def description(
        cls,
        context: bpy.types.Context,
        properties: Any,
    ) -> str:
        return preset_entry(properties.preset).description

    def execute(self, context: bpy.types.Context) -> set[str]:
        context.scene.smo_settings.game_shader_lighting_preset = self.preset
        return {"FINISHED"}


def _draw_presets(layout: Any, entries: tuple[Any, ...], original: bool) -> None:
    for entry in entries:
        operator = layout.operator(
            SMO_OT_pick_graphics_preset.bl_idname,
            text=entry.label(original),
        )
        operator.preset = entry.name


def _section_drawer(section_name: str) -> Any:
    """A menu draw function listing one section's presets (Blender wants
    exactly (self, context))."""

    def draw(self: Menu, context: bpy.types.Context) -> None:
        original = original_preset_names(context)

        for name, entries in _sections(context):
            if name == section_name:
                _draw_presets(self.layout, entries, original)

    return draw


SECTION_MENUS = {
    section: type(
        f"SMO_MT_graphics_preset_section_{index}",
        (Menu,),
        {
            "bl_idname": f"SMO_MT_graphics_preset_section_{index}",
            "bl_label": section,
            "draw": _section_drawer(section),
        },
    )
    for index, section in enumerate(SECTIONS)
}


class SMO_MT_graphics_preset_picker(Menu):
    bl_idname = "SMO_MT_graphics_preset_picker"
    bl_label = "Graphics Presets"
    bl_options = {"SEARCH_ON_KEY_PRESS"}

    def draw(self, context: bpy.types.Context) -> None:
        layout = self.layout
        sections = _sections(context)

        if not sections:
            layout.label(text="Choose the ROMFS folder first.", icon="INFO")
            return

        for name, entries in sections:
            if name == FIRST_OTHER_SECTION:  # kingdoms above, the rest below
                layout.separator()

            layout.menu(
                SECTION_MENUS[name].bl_idname,
                text=f"{name} ({len(entries)})",
            )


PRESET_MENU = SMO_MT_graphics_preset_picker.bl_idname

CLASSES = (
    SMO_OT_pick_graphics_preset,
    *SECTION_MENUS.values(),
    SMO_MT_graphics_preset_picker,
)
