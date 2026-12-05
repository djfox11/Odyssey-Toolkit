"""Copy Debug Info: one block of text for bug reports, with what testers
otherwise forget to say. The Toolkit build, the game shader tool, Blender,
the GPU and its backend, the scene's render setup, the Stage Importer and
Game Shaders choices, and the selected stage or model. No file paths (they
hold user names) and nothing from the game.
"""

from __future__ import annotations

import json
from pathlib import Path
import platform
import subprocess
from typing import Any

import bpy
from bpy.types import Operator


BUILD_INFO_NAME = "build_info.json"


def _toolkit_version() -> str:
    """The version from blender_manifest.toml: Blender removes bl_info from
    a module it loads as an extension, so that can't be imported then."""
    import tomllib

    try:
        manifest = Path(__file__).with_name("blender_manifest.toml")
        return str(tomllib.loads(manifest.read_text(encoding="utf-8"))["version"])
    except (OSError, KeyError, tomllib.TOMLDecodeError):
        return "?"


def _toolkit_line() -> str:
    version = _toolkit_version()
    path = Path(__file__).with_name(BUILD_INFO_NAME)

    try:
        build = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return f"Odyssey Toolkit {version} (development copy, no build stamp)"

    commit = str(build.get("commit", "?"))
    if build.get("modified"):
        commit += " + local changes"
    return f"Odyssey Toolkit {version} (build {commit}, {build.get('built', '?')})"


def _tool_line(context: bpy.types.Context) -> str:
    from .game_shader_apply import _run_tool_command, game_shader_tool_path
    from .game_shader_tool import parse_result, version_command

    tool = game_shader_tool_path(context)

    if tool is None:
        return "smo-materials: not found"

    bundled = "bundled" if tool.parent.name == "bin" else "set in preferences"

    try:
        code, output = _run_tool_command(version_command(tool))
        result = parse_result(output, code)
    except (OSError, subprocess.SubprocessError) as error:
        return f"smo-materials ({bundled}): could not run ({error})"

    return f"smo-materials ({bundled}): {result.message or result.status}"


def _gpu_lines() -> list[str]:
    try:
        import gpu

        return [
            f"GPU: {gpu.platform.vendor_get()} | {gpu.platform.renderer_get()}",
            f"GPU driver: {gpu.platform.version_get()} | backend "
            f"{gpu.platform.backend_type_get()}",
        ]
    except (ImportError, SystemError, AttributeError):
        backend = getattr(bpy.context.preferences.system, "gpu_backend", "?")
        return [f"GPU: unavailable here | backend preference {backend}"]


def _compositor_line(scene: bpy.types.Scene) -> str:
    if hasattr(scene, "compositing_node_group"):  # Blender 5.0+
        tree = scene.compositing_node_group
    else:
        tree = scene.node_tree if scene.use_nodes else None

    if tree is None:
        return "Compositor: no nodes"

    stage = next(
        (
            node
            for node in tree.nodes
            if node.type == "GROUP"
            and node.node_tree is not None
            and node.node_tree.name.startswith("SMO Stage")
        ),
        None,
    )
    others = sum(
        1
        for node in tree.nodes
        if node.type
        not in {"R_LAYERS", "COMPOSITE", "GROUP_OUTPUT", "VIEWER", "REROUTE", "GROUP"}
    )
    if stage is None:
        state = "no SMO stage group"
    elif stage.outputs["Image"].is_linked:
        state = "SMO stage group connected"
    else:
        state = "SMO stage group NOT connected"
    return f"Compositor: {state}, {others} other nodes"


def _settings_lines(context: bpy.types.Context) -> list[str]:
    settings = context.scene.smo_settings
    lines = [
        "ROMFS: "
        + ("set" if str(settings.romfs_path).strip() else "not set")
        + f", {'stages loaded' if settings.worlds_loaded else 'stages not loaded'}",
        f"Stage Importer: {settings.kingdom} scenario {settings.scenario}, "
        f"lighting {settings.stage_lighting_source}, "
        f"stage lighting {'on' if settings.import_stage_lighting else 'off'}, "
        f"game shaders {'on' if settings.apply_game_shaders else 'off'}, "
        "material animations "
        f"{'on' if settings.play_material_animations else 'off'}",
        f"Game Shaders: sun shadows {'on' if settings.game_shader_shadows else 'off'}"
        f" (strength {settings.game_shader_shadow_strength:.2f}), standalone "
        f"lighting {settings.game_shader_lighting_source}, after import "
        f"{'on' if settings.apply_game_shaders_standalone else 'off'}",
    ]
    source = {str(settings.stage_lighting_source), str(settings.game_shader_lighting_source)}

    def chosen(value: Any) -> str:
        value = str(value)
        return value if value and value != "__NONE__" else "none chosen"

    if "STAGE" in source:
        lines.append(
            f"Lighting pickers: stage {chosen(settings.game_shader_lighting_stage)}, "
            f"scenario {chosen(settings.game_shader_lighting_scenario)}"
        )
    if "PRESET" in source:
        from .graphics_preset_names import preset_entry

        preset = chosen(settings.game_shader_lighting_preset)
        label = (
            f" ({preset_entry(preset).full_label()})" if preset != "none chosen" else ""
        )
        lines.append(f"Lighting pickers: preset {preset}{label}")
    return lines


def _selection_lines(context: bpy.types.Context) -> list[str]:
    from . import _active_stage_import_root
    from .game_shader_apply import (
        MESH_ARCHIVE_PROPERTY,
        ROOT_STATUS_PROPERTY,
        SHADOWS_BUILT_PROPERTY,
    )

    root = _active_stage_import_root(context)

    if root is not None:
        return [
            f"Selected stage: {root.get('smo_stage_name', '?')} scenario "
            f"{root.get('smo_scenario', '?')}, lighting "
            f"{root.get('smo_lighting_description') or 'its own'}, "
            f"{int(root.get('smo_static_mesh_object_count', 0))} meshes, game "
            f"shaders {'applied' if root.get(ROOT_STATUS_PROPERTY) else 'not applied'}"
            f"{'' if root.get(SHADOWS_BUILT_PROPERTY, True) else ' (without shadows)'}",
        ]

    obj = context.active_object

    if obj is None:
        return ["Selected: nothing"]

    data = getattr(obj, "data", None)
    archive = data.get(MESH_ARCHIVE_PROPERTY) if data is not None else None
    material = obj.active_material
    return [
        f"Selected: {obj.type.lower()} from {archive or 'no Odyssey archive'}, "
        f"material {'game shader' if material is not None and material.get('smo_game_shader') else 'not a game shader'}",
    ]


def collect_debug_info(context: bpy.types.Context) -> str:
    scene = context.scene
    render = scene.render
    lines = [
        _toolkit_line(),
        _tool_line(context),
        # platform.release() says 10 on Windows 11: the build number tells them apart.
        f"Blender {bpy.app.version_string} ({bpy.app.build_hash.decode()}) on "
        f"{platform.system()} {platform.version()}",
        *_gpu_lines(),
        f"Render: {render.engine}, view {scene.view_settings.view_transform}, "
        f"look {scene.view_settings.look}, exposure {scene.view_settings.exposure:.2f}",
        _compositor_line(scene),
        *_settings_lines(context),
        *_selection_lines(context),
    ]
    return "\n".join(lines)


class SMO_OT_copy_debug_info(Operator):
    bl_idname = "smo.copy_debug_info"
    bl_label = "Copy Debug Info"
    bl_description = (
        "Copy the Toolkit build, Blender, GPU and the current import "
        "settings to the clipboard, to paste into a bug report"
    )

    def execute(self, context: bpy.types.Context) -> set[str]:
        text = collect_debug_info(context)
        context.window_manager.clipboard = text
        print("[Odyssey Toolkit] Debug info:\n" + text)
        self.report({"INFO"}, "Debug info copied: paste it into your report")
        return {"FINISHED"}


CLASSES = (SMO_OT_copy_debug_info,)


def draw_debug_info_button(layout: Any) -> None:
    layout.operator(
        SMO_OT_copy_debug_info.bl_idname,
        text="Copy Debug Info",
        icon="COPYDOWN",
    )
