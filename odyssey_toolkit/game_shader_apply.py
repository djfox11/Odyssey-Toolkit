"""Game shaders: replaces an imported stage's materials with node materials
rebuilt from Odyssey's own shader programs.

smo-materials.exe (game_shader_tool) reads the stage's archives from the
ROMFS and bakes the scenario's lighting into a package; game_shaders.package
then rebuilds each material as nodes that read the imported meshes' normals,
UV maps and vertex colours. The tool runs in the background while Blender
stays responsive.
"""

from __future__ import annotations

import os
from pathlib import Path
import queue
import subprocess
import threading
import time
import traceback
from typing import Any

import bpy
from bpy.app.handlers import persistent
from bpy.props import EnumProperty, StringProperty
from bpy.types import Operator

from .game_shader_lighting import (
    SOURCE_PRESET,
    SOURCE_STAGE,
    standalone_lighting,
)
from .game_shader_tool import (
    COLOUR_ATTRIBUTE,
    UV_MAPS,
    ToolResult,
    check_command,
    describe_failure,
    export_command,
    lighting_spec,
    model_package_directory,
    package_directory,
    parse_result,
    progress_archive,
    resolve_tool_path,
    sorted_archives,
    version_command,
    write_archive_list,
)


COLLECTION_LABEL = "Game Shaders"
COLLECTION_GROUP_KEY = "GAME_SHADERS"
MESH_ARCHIVE_PROPERTY = "smo_source_archive"
ROOT_STATUS_PROPERTY = "smo_game_shaders"
SKY_SCENE_PROPERTY = "smo_game_shader_sky"
PLACEMENT_LIST_PROPERTY = "smo_placement_list"
SKY_PLACEMENT_LIST = "SkyList"
SKY_ACTOR_CLASS = "Sky"
# Sun shadows on a whole stage: EEVEE's shadow pool and resolution scale that
# fit the game-shader sun's shadow maps out to the sky (measured on Mushroom
# Kingdom: about 4,300 pages of 4,096 at full scale), and the property keeping
# which stage lights had their own shadows turned off meanwhile.
SHADOW_POOL_SIZE = "1024"
SHADOW_RESOLUTION_SCALE = 0.75
STAGE_LIGHT_SHADOW_PROPERTY = "smo_shadow_before_game_shaders"
SHADOWS_BUILT_PROPERTY = "smo_game_shader_shadows_built"

# The camera's far clip as a multiple of the sky's radius, so the sky shows at
# game size (game_shaders.package keeps it within half the far clip).
SKY_CLIP_MARGIN = 2.1
CHECK_TIMEOUT_SECONDS = 60

_RUNNING_OPERATOR: Any | None = None
_CANCEL_REQUESTED = False
_STATUS = ""


def game_shader_build_is_running() -> bool:
    return _RUNNING_OPERATOR is not None


def game_shader_status() -> str:
    return _STATUS


def request_game_shader_cancel() -> None:
    global _CANCEL_REQUESTED
    _CANCEL_REQUESTED = True


def game_shader_cache_directory(*, create: bool = False) -> Path:
    from . import STORAGE_DIRECTORY_NAME

    path = Path(
        bpy.utils.user_resource(
            "DATAFILES",
            path=f"{STORAGE_DIRECTORY_NAME}/game_shaders",
            create=False,
        )
    )

    if create:
        path.mkdir(parents=True, exist_ok=True)

    return path


def game_shader_tool_path(
    context: bpy.types.Context | None = None,
) -> Path | None:
    from . import ADDON_DIR, get_addon_preferences

    preferences = get_addon_preferences(context)
    custom_path = str(getattr(preferences, "game_shader_tool_path", ""))

    if custom_path.strip():
        custom_path = bpy.path.abspath(custom_path)

    return resolve_tool_path(custom_path, ADDON_DIR)


def stage_root_for(context: bpy.types.Context) -> Any | None:
    from . import _active_stage_import_root

    return _active_stage_import_root(context)


def stage_mesh_objects(root: Any) -> list[bpy.types.Object]:
    return [
        obj
        for obj in root.children_recursive
        if obj.type == "MESH"
        and obj.data is not None
        and obj.data.get(MESH_ARCHIVE_PROPERTY)
    ]


def _in_stage(obj: bpy.types.Object) -> bool:
    while obj is not None:
        if obj.get("smo_stage_name") and obj.get("smo_import_status"):
            return True
        obj = obj.parent

    return False


def model_mesh_objects(
    context: bpy.types.Context,
) -> list[bpy.types.Object]:
    """The selected standalone imports' meshes (with their children), not
    those of an imported stage."""
    seen: set[str] = set()
    meshes: list[bpy.types.Object] = []

    for selected in getattr(context, "selected_objects", ()) or ():
        for obj in (selected, *selected.children_recursive):
            if (
                obj.name in seen
                or obj.type != "MESH"
                or obj.data is None
                or not obj.data.get(MESH_ARCHIVE_PROPERTY)
                or _in_stage(obj)
            ):
                continue

            seen.add(obj.name)
            meshes.append(obj)

    return meshes


def sky_list_objects(
    objects: list[bpy.types.Object],
) -> tuple[list[bpy.types.Object], list[bpy.types.Object]] | None:
    """The stage's SkyList models, which the game draws in its sky pass
    behind everything: the Sky actors (cloud domes, a sun), which follow the
    camera, and the distant scenery, which stays put. None for stages
    imported before placements recorded their list."""
    collections = [
        collection
        for obj in objects
        for collection in obj.users_collection
    ]

    if not any(PLACEMENT_LIST_PROPERTY in c for c in collections):
        return None

    layers: list[bpy.types.Object] = []
    scenery: list[bpy.types.Object] = []

    for obj in objects:
        placement = next(
            (
                c
                for c in obj.users_collection
                if c.get(PLACEMENT_LIST_PROPERTY) == SKY_PLACEMENT_LIST
            ),
            None,
        )

        if placement is None:
            continue

        if placement.get("smo_parameter_config_name") == SKY_ACTOR_CLASS:
            layers.append(obj)
        else:
            scenery.append(obj)

    return layers, scenery


def _fit_camera_to_sky(
    scene: bpy.types.Scene,
    radius: float | None,
) -> str | None:
    """Raises the active camera's far clip so the sky shows at game size."""
    camera = scene.camera

    if radius is None:
        return None

    if camera is None or camera.type != "CAMERA":
        return (
            "the sky follows the scene's camera: add one and look through "
            "it to see the sky around you"
        )

    needed = radius * SKY_CLIP_MARGIN

    if camera.data.clip_end >= needed:
        return None

    camera.data.clip_end = needed
    return (
        f"raised {camera.name}'s Clip End to {needed:,.0f} m so the sky "
        "shows at game size"
    )


def set_game_shader_shadows(
    scene: bpy.types.Scene,
    enabled: bool,
    strength: float | None = None,
) -> list[str]:
    """Turns game-shader sun shadows on or off, at strength (1 as dark as
    EEVEE measures them, less to lift them). While on, the Toolkit's own
    stage lights cast no shadows (they don't light game-shader materials,
    and their shadow maps would crowd EEVEE's shadow pool), and the pool and
    resolution scale are set to fit a stage. Returns what changed."""
    from .game_shaders import package

    package.set_sun_shadows(scene, enabled, strength)
    changes: list[str] = []
    paused = 0
    # Materials built without shadows (applied while off) have no lamp:
    # nothing to make room for until they're reapplied.
    enabled = enabled and any(
        obj.get(package.SHADOW_LAMP) for obj in scene.objects
    )

    for obj in scene.objects:
        if obj.type != "LIGHT" or not obj.get("smo_stage_lighting_generated"):
            continue

        if enabled and obj.data.use_shadow:
            obj[STAGE_LIGHT_SHADOW_PROPERTY] = True
            obj.data.use_shadow = False
            paused += 1
        elif not enabled and obj.get(STAGE_LIGHT_SHADOW_PROPERTY):
            obj.data.use_shadow = True
            del obj[STAGE_LIGHT_SHADOW_PROPERTY]

    if paused:
        changes.append(
            f"turned off the shadows of {paused} Toolkit stage lights while "
            "game-shader shadows are on (they don't light game-shader "
            "materials)"
        )

    if enabled:
        eevee = scene.eevee

        if int(eevee.shadow_pool_size) < int(SHADOW_POOL_SIZE):
            eevee.shadow_pool_size = SHADOW_POOL_SIZE
            changes.append("set EEVEE's shadow pool to 1 GB")

        if eevee.shadow_resolution_scale > SHADOW_RESOLUTION_SCALE:
            eevee.shadow_resolution_scale = SHADOW_RESOLUTION_SCALE
            changes.append(
                f"set EEVEE's shadow resolution scale to "
                f"{SHADOW_RESOLUTION_SCALE}"
            )

    return changes


def _process_flags() -> int:
    return getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0


def _run_tool_command(command: list[str]) -> tuple[int, str]:
    completed = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=CHECK_TIMEOUT_SECONDS,
        creationflags=_process_flags(),
    )
    return completed.returncode, completed.stdout + completed.stderr


def _set_render_settings(scene: bpy.types.Scene) -> list[str]:
    """EEVEE with the Standard view: the stage compositor does the game's
    tone mapping, so Filmic or AgX on top would grade it twice."""
    changes = []
    engine = (
        "BLENDER_EEVEE_NEXT"
        if bpy.app.version < (5, 0, 0)
        else "BLENDER_EEVEE"
    )

    if scene.render.engine != engine:
        scene.render.engine = engine
        changes.append("render engine set to EEVEE")

    if scene.view_settings.view_transform != "Standard":
        scene.view_settings.view_transform = "Standard"
        changes.append("view transform set to Standard")

    if scene.view_settings.look != "None":
        scene.view_settings.look = "None"

    return changes


def _show_compositor(context: bpy.types.Context) -> None:
    """Stage fog and tone mapping run in the compositor: show it in
    Rendered viewports too."""
    window_manager = getattr(context, "window_manager", None)

    if window_manager is None:
        return

    for window in window_manager.windows:
        for area in window.screen.areas:
            for space in area.spaces:
                if space.type == "VIEW_3D" and hasattr(
                    space.shading,
                    "use_compositor",
                ):
                    space.shading.use_compositor = "ALWAYS"


def _apply(
    context: bpy.types.Context,
    objects: list[bpy.types.Object],
    package_path: Path,
    report: Any,
    parent_collection: bpy.types.Collection,
    status_owners: list[Any],
    sky_list: tuple[list[Any], list[Any]] | None = None,
    fit_camera: bool = False,
) -> int:
    """Puts a package's materials on objects, with its sky, lighting and
    compositor stage in a Game Shaders collection under parent_collection;
    status_owners record what was applied."""
    from . import get_or_create_named_import_collection
    from .game_shaders import graph, package
    from .stage_data import GAME_UNIT_SCALE

    collection = get_or_create_named_import_collection(
        parent_collection,
        COLLECTION_LABEL,
        COLLECTION_GROUP_KEY,
    )
    collection.color_tag = "COLOR_05"
    inputs = graph.MeshInputs(
        standard=True,
        uv_maps=UV_MAPS,
        color=COLOUR_ATTRIBUTE,
    )
    sky_layers, sky_scenery = sky_list or ((), ())

    # Shadow nodes roughly double each material's shader compile, so they
    # are only built in while sun shadows are on.
    shadows = bool(context.scene.smo_settings.game_shader_shadows)
    graph.SUN_SHADOWS = shadows

    try:
        count = package.apply(
            package_path,
            objects,
            inputs,
            GAME_UNIT_SCALE,
            report=report,
            collection=collection,
            sky_layers=sky_layers,
            sky_scenery=sky_scenery,
        )
    finally:
        graph.SUN_SHADOWS = True

    if fit_camera:
        camera_note = _fit_camera_to_sky(
            context.scene,
            package.sky_radius(collection),
        )

        if camera_note:
            report(camera_note)

    package.follow_active_camera(context.scene, force=True)

    for change in set_game_shader_shadows(
        context.scene,
        shadows,
        float(context.scene.smo_settings.game_shader_shadow_strength),
    ):
        report(change)

    context.scene[SKY_SCENE_PROPERTY] = True

    for owner in status_owners:
        owner[ROOT_STATUS_PROPERTY] = str(package_path)
        owner[SHADOWS_BUILT_PROPERTY] = shadows

    for change in _set_render_settings(context.scene):
        report(change)

    _show_compositor(context)
    return count


def play_stage_animations(
    context: bpy.types.Context,
    objects: list[bpy.types.Object],
    report: Any,
) -> None:
    """Starts a stage's own material animations on its current materials,
    when Material animations is on."""
    settings = context.scene.smo_settings

    if not bool(getattr(settings, "play_material_animations", True)):
        return

    from . import get_addon_preferences, resolve_romfs_root
    from .bfres_animation_import import play_stage_material_animations

    try:
        romfs_root = resolve_romfs_root(
            str(settings.romfs_path).strip()
            or str(getattr(get_addon_preferences(context), "romfs_path", ""))
        )
        archives, materials, notes = play_stage_material_animations(
            objects,
            romfs_root,
        )
    except Exception as exc:
        traceback.print_exc()
        report(f"material animations could not be started: {exc}")
        return

    for note in notes:
        report(note)

    if materials:
        report(
            f"playing material animations on {materials} materials of "
            f"{archives} models"
        )


def apply_package(
    context: bpy.types.Context,
    root: Any,
    package_path: Path,
    report: Any,
) -> int:
    """Game shaders on an imported stage: its sky list behind the stage, and
    the camera's far clip raised so the sky shows at game size."""
    objects = stage_mesh_objects(root)
    sky_list = sky_list_objects(objects)

    if sky_list is not None and root.get("smo_lighting_spec"):
        # Lit with other lighting than its own: the stage's own sky domes
        # give way to that lighting's sky, as package.apply hides the domes
        # its sky replaces. Cloud layers and distant scenery stay.
        domes = [
            obj
            for obj in sky_list[0]
            if str(obj.data.get(MESH_ARCHIVE_PROPERTY, "")).startswith("Sky")
        ]

        for obj in domes:
            obj.hide_viewport = obj.hide_render = True
            obj["smo_hidden_for_sky"] = True

        if domes:
            report(
                f"hid the stage's own sky ({len(domes)} meshes) for "
                f"{root.get('smo_lighting_description', 'the chosen lighting')}"
            )

    if sky_list is None:
        report(
            "this stage was imported by an older Odyssey Toolkit: re-import "
            "it so its cloud domes and distant scenery sit behind the sky"
        )

    count = _apply(
        context,
        objects,
        package_path,
        report,
        root.users_collection[0],
        [root],
        sky_list,
        fit_camera=True,
    )
    play_stage_animations(context, objects, report)

    if not root.get("smo_custom_normals_enabled", True):
        report(
            "This stage was imported without BFRES custom normals; game "
            "shaders light the meshes by their normals, so enable them in "
            "the preferences and re-import for the game's shading"
        )

    return count


def apply_model_package(
    context: bpy.types.Context,
    objects: list[bpy.types.Object],
    package_path: Path,
    report: Any,
) -> int:
    """Game shaders on standalone imports. Their sky shrinks to fit the
    camera's far clip (follow_active_camera) rather than raising it: it only
    has to sit behind a model."""
    from .bfres_animation_import import rebind_material_animations

    count = _apply(
        context,
        objects,
        package_path,
        report,
        objects[0].users_collection[0],
        objects,
    )

    if rebind_material_animations(objects):
        report("moved the model's material animation onto its game shaders")

    return count


class SMO_OT_apply_game_shaders(Operator):
    bl_idname = "smo.apply_game_shaders"
    bl_label = "Apply Game Shaders"
    bl_description = (
        "Rebuild the imported stage's (or the selected standalone models') "
        "materials from Odyssey's own shader programs, with the lighting, "
        "sky, fog and tone mapping (runs smo-materials in the background; "
        "EEVEE)"
    )
    bl_options = {"REGISTER", "UNDO"}

    root_name: StringProperty(
        name="Stage Root",
        description="The imported stage's root object (default: the active one)",
        default="",
        options={"HIDDEN", "SKIP_SAVE"},
    )

    _timer: Any | None = None
    _process: subprocess.Popen | None = None
    _lines: queue.Queue | None = None
    _stdout: list[str] | None = None
    _readers: tuple[threading.Thread, ...] = ()
    _archives: frozenset[str] = frozenset()
    _done: set[str] | None = None
    _root_name = ""
    _model_names: tuple[str, ...] = ()
    _started_at = 0.0

    @classmethod
    def poll(cls, context: bpy.types.Context) -> bool:
        from .static_model_import import static_import_is_running

        if static_import_is_running():
            cls.poll_message_set("Wait for the current stage import to finish")
            return False

        if game_shader_build_is_running():
            cls.poll_message_set("Game shaders are already being built")
            return False

        if game_shader_tool_path(context) is None:
            cls.poll_message_set(
                "smo-materials.exe was not found: set it in the add-on "
                "preferences (Game Shaders)"
            )
            return False

        return True

    def _root(self, context: bpy.types.Context) -> Any | None:
        if self.root_name:
            return bpy.data.objects.get(self.root_name)

        return stage_root_for(context)

    def _set_status(self, context: bpy.types.Context, text: str) -> None:
        global _STATUS
        _STATUS = text
        workspace = getattr(context, "workspace", None)

        if workspace is not None:
            workspace.status_text_set(text or None)

        for window in context.window_manager.windows:
            for area in window.screen.areas:
                if area.type == "VIEW_3D":
                    area.tag_redraw()

    def _cleanup(self, context: bpy.types.Context) -> None:
        global _RUNNING_OPERATOR

        if self._timer is not None:
            context.window_manager.event_timer_remove(self._timer)
            self._timer = None

        if self._process is not None and self._process.poll() is None:
            self._process.kill()

        for reader in self._readers:
            reader.join(timeout=5)

        self._process = None
        self._readers = ()

        if _RUNNING_OPERATOR is self:
            _RUNNING_OPERATOR = None

        self._set_status(context, "")

    def _prepare(
        self,
        context: bpy.types.Context,
    ) -> tuple[list[str], Path] | str:
        from . import get_addon_preferences, resolve_romfs_root
        from .stage_lighting import resolve_lighting_stage

        root = self._root(context)

        if root is None:
            return self._prepare_models(context)

        objects = stage_mesh_objects(root)
        archives = sorted_archives(
            obj.data[MESH_ARCHIVE_PROPERTY] for obj in objects
        )

        if not archives:
            return (
                "This stage has no meshes tagged with their archive; "
                "re-import it with this version of the Odyssey Toolkit."
            )

        romfs_root = resolve_romfs_root(
            str(context.scene.smo_settings.romfs_path).strip()
            or str(getattr(get_addon_preferences(context), "romfs_path", ""))
        )
        stage_name = str(root.get("smo_stage_name", ""))
        scenario = int(root.get("smo_scenario", 1))
        # The lighting chosen at import, when it wasn't the stage's own.
        lighting = str(root.get("smo_lighting_spec", ""))

        if lighting:
            print(
                f"[Odyssey Toolkit] Game shaders for {stage_name} with "
                f"{root.get('smo_lighting_description', lighting)}"
            )
        else:
            lighting_stage = resolve_lighting_stage(
                romfs_root,
                stage_name,
                scenario,
            )

            if lighting_stage is None:
                self.report(
                    {"WARNING"},
                    f"{stage_name} has no graphics area for scenario "
                    f"{scenario}; using neutral studio lighting",
                )

            lighting = lighting_spec(lighting_stage, scenario)

        output = package_directory(
            game_shader_cache_directory(create=True),
            stage_name,
            scenario,
            "" if not root.get("smo_lighting_spec") else lighting,
        )
        archive_list = write_archive_list(output, archives)
        command = export_command(
            game_shader_tool_path(context),
            romfs_root,
            output,
            archive_list,
            lighting,
        )
        self._root_name = root.name
        self._model_names = ()
        self._archives = frozenset(archives)
        self._done = set()
        return command, output

    def _prepare_models(
        self,
        context: bpy.types.Context,
    ) -> tuple[list[str], Path] | str:
        from . import get_addon_preferences, resolve_romfs_root

        objects = model_mesh_objects(context)

        if not objects:
            return (
                "Select an object from an imported stage, or a standalone "
                "model imported from the ROMFS."
            )

        archives = sorted_archives(
            obj.data[MESH_ARCHIVE_PROPERTY] for obj in objects
        )
        romfs_root = resolve_romfs_root(
            str(context.scene.smo_settings.romfs_path).strip()
            or str(getattr(get_addon_preferences(context), "romfs_path", ""))
        )
        lighting, description = standalone_lighting(
            context.scene.smo_settings
        )
        output = model_package_directory(
            game_shader_cache_directory(create=True),
            archives,
            lighting,
        )
        archive_list = write_archive_list(output, archives)
        command = export_command(
            game_shader_tool_path(context),
            romfs_root,
            output,
            archive_list,
            lighting,
        )
        print(
            f"[Odyssey Toolkit] Game shaders for {', '.join(archives)} "
            f"with {description}"
        )
        self._root_name = ""
        self._model_names = tuple(obj.name for obj in objects)
        self._archives = frozenset(archives)
        self._done = set()
        return command, output

    def _finish(
        self,
        context: bpy.types.Context,
        result: ToolResult,
    ) -> set[str]:
        if not result.succeeded or result.package_path is None:
            self.report({"ERROR"}, describe_failure(result))
            return {"CANCELLED"}

        root = bpy.data.objects.get(self._root_name) if self._root_name else None
        models = [
            obj
            for obj in map(bpy.data.objects.get, self._model_names)
            if obj is not None
        ]

        if root is None and not models:
            self.report(
                {"ERROR"},
                "The stage or models were removed while building.",
            )
            return {"CANCELLED"}

        self._set_status(context, "Building game shader materials")
        warnings: list[str] = []

        try:
            if root is not None:
                count = apply_package(
                    context,
                    root,
                    result.package_path,
                    warnings.append,
                )
            else:
                count = apply_model_package(
                    context,
                    models,
                    result.package_path,
                    warnings.append,
                )
        except Exception as exc:
            print("[Odyssey Toolkit] Failed to apply game shaders:")
            traceback.print_exc()
            self.report({"ERROR"}, f"Could not apply game shaders: {exc}")
            return {"CANCELLED"}

        for message in warnings:
            print(f"[Odyssey Toolkit] Game shaders: {message}")

        for archive, error in result.skipped:
            print(
                f"[Odyssey Toolkit] Game shaders skipped {archive}: {error}"
            )

        notes = []

        if result.skipped:
            notes.append(f"{len(result.skipped)} archives skipped")

        if warnings:
            notes.append(f"{len(warnings)} notes in the system console")

        elapsed = time.perf_counter() - self._started_at
        self.report(
            {"WARNING"} if result.skipped else {"INFO"},
            (
                f"Game shaders on {count} material slots in {elapsed:.0f} s"
                + (f" ({'; '.join(notes)})" if notes else "")
                + ". View them in Rendered shading."
            ),
        )
        return {"FINISHED"}

    def _start(self, context: bpy.types.Context) -> set[str]:
        global _CANCEL_REQUESTED
        global _RUNNING_OPERATOR

        try:
            prepared = self._prepare(context)
        except Exception as exc:
            self.report({"ERROR"}, f"Could not start game shaders: {exc}")
            return {"CANCELLED"}

        if isinstance(prepared, str):
            self.report({"ERROR"}, prepared)
            return {"CANCELLED"}

        command, _output = prepared
        self._started_at = time.perf_counter()

        if bpy.app.background or context.window is None:
            completed = subprocess.run(
                command,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                creationflags=_process_flags(),
            )
            return self._finish(
                context,
                parse_result(completed.stdout, completed.returncode),
            )

        try:
            self._process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                creationflags=_process_flags(),
            )
        except OSError as exc:
            self.report({"ERROR"}, f"Could not run smo-materials: {exc}")
            return {"CANCELLED"}

        self._lines = queue.Queue()
        self._stdout = []

        def read_log(stream: Any, lines: queue.Queue) -> None:
            for line in stream:
                lines.put(line.rstrip())

        def read_output(stream: Any, output: list[str]) -> None:
            output.append(stream.read())

        self._readers = (
            threading.Thread(
                target=read_log,
                args=(self._process.stderr, self._lines),
                daemon=True,
            ),
            threading.Thread(
                target=read_output,
                args=(self._process.stdout, self._stdout),
                daemon=True,
            ),
        )

        for reader in self._readers:
            reader.start()

        _CANCEL_REQUESTED = False
        _RUNNING_OPERATOR = self
        window_manager = context.window_manager
        self._timer = window_manager.event_timer_add(0.1, window=context.window)
        window_manager.modal_handler_add(self)
        self._set_status(
            context,
            f"Game shaders: reading {len(self._archives)} archives "
            "- Esc to cancel",
        )
        return {"RUNNING_MODAL"}

    def invoke(
        self,
        context: bpy.types.Context,
        event: bpy.types.Event,
    ) -> set[str]:
        return self._start(context)

    def execute(self, context: bpy.types.Context) -> set[str]:
        return self._start(context)

    def modal(
        self,
        context: bpy.types.Context,
        event: bpy.types.Event,
    ) -> set[str]:
        if event.type == "ESC" or _CANCEL_REQUESTED:
            self._cleanup(context)
            self.report({"INFO"}, "Game shaders cancelled.")
            return {"CANCELLED"}

        if event.type != "TIMER":
            return {"PASS_THROUGH"}

        latest = ""

        while True:
            try:
                line = self._lines.get_nowait()
            except queue.Empty:
                break

            archive = progress_archive(line, self._archives)

            if archive is not None:
                self._done.add(archive)

            if line.strip():
                latest = line.strip()

        if latest:
            reading = len(self._done) < len(self._archives)
            self._set_status(
                context,
                (
                    f"Game shaders: archive {len(self._done)} of "
                    f"{len(self._archives)}"
                    if reading
                    else f"Game shaders: {latest[:80]}"
                )
                + " - Esc to cancel",
            )

        exit_code = self._process.poll()

        if exit_code is None:
            return {"RUNNING_MODAL"}

        for reader in self._readers:
            reader.join(timeout=5)

        result = parse_result("".join(self._stdout), exit_code)
        self._process = None

        try:
            return self._finish(context, result)
        finally:
            self._cleanup(context)

    def cancel(self, context: bpy.types.Context) -> None:
        self._cleanup(context)


class SMO_OT_cancel_game_shaders(Operator):
    bl_idname = "smo.cancel_game_shaders"
    bl_label = "Cancel Game Shaders"
    bl_description = "Stop building game shaders; the stage keeps its materials"

    @classmethod
    def poll(cls, context: bpy.types.Context) -> bool:
        if not game_shader_build_is_running():
            cls.poll_message_set("Game shaders are not being built")
            return False

        return True

    def execute(self, context: bpy.types.Context) -> set[str]:
        request_game_shader_cancel()
        return {"FINISHED"}


class SMO_OT_check_game_shader_tool(Operator):
    bl_idname = "smo.check_game_shader_tool"
    bl_label = "Check Game Shader Tool"
    bl_description = (
        "Run smo-materials to show its version and whether this machine "
        "has the OpenGL 4.5 that stage lighting needs"
    )

    def execute(self, context: bpy.types.Context) -> set[str]:
        tool = game_shader_tool_path(context)

        if tool is None:
            self.report({"ERROR"}, "smo-materials.exe was not found.")
            return {"CANCELLED"}

        try:
            code, output = _run_tool_command(version_command(tool))
            version = parse_result(output, code)
            code, output = _run_tool_command(check_command(tool))
            opengl = parse_result(output, code)
        except (OSError, subprocess.SubprocessError) as exc:
            self.report({"ERROR"}, f"Could not run smo-materials: {exc}")
            return {"CANCELLED"}

        if not version.succeeded:
            self.report({"ERROR"}, describe_failure(version))
            return {"CANCELLED"}

        if not opengl.succeeded:
            self.report({"WARNING"}, describe_failure(opengl))
            return {"FINISHED"}

        self.report({"INFO"}, f"{version.message}; {opengl.message}")
        return {"FINISHED"}


class SMO_OT_open_game_shader_cache(Operator):
    bl_idname = "smo.open_game_shader_cache"
    bl_label = "Open Game Shader Cache"
    bl_description = "Open the folder holding the game shader packages"

    def execute(self, context: bpy.types.Context) -> set[str]:
        try:
            path = game_shader_cache_directory(create=True)
            bpy.ops.wm.path_open(filepath=str(path))
            return {"FINISHED"}
        except Exception as exc:
            self.report({"ERROR"}, f"Could not open the cache: {exc}")
            return {"CANCELLED"}


def start_after_import(context: bpy.types.Context, root_name: str) -> None:
    """Starts game shaders on a stage that just finished importing."""
    try:
        bpy.ops.smo.apply_game_shaders("INVOKE_DEFAULT", root_name=root_name)
    except RuntimeError as exc:
        print(f"[Odyssey Toolkit] Game shaders were not applied: {exc}")


def draw_game_shader_box(layout: Any, context: bpy.types.Context) -> None:
    box = layout.box()
    box.label(text="Game Shaders", icon="SHADING_RENDERED")

    if game_shader_build_is_running():
        box.label(text=game_shader_status() or "Building", icon="TIME")
        box.operator("smo.cancel_game_shaders", icon="CANCEL")
        return

    if game_shader_tool_path(context) is None:
        box.label(
            text="Set smo-materials.exe in the preferences.",
            icon="INFO",
        )
        return

    root = stage_root_for(context)

    if root is None:
        box.label(
            text=(
                "Select an imported stage object (standalone models: "
                "Assets & Animations)."
            ),
            icon="INFO",
        )
        return

    settings = context.scene.smo_settings
    box.prop(settings, "game_shader_shadows")
    _draw_shadow_strength(box, settings)

    if (
        settings.game_shader_shadows
        and root.get(ROOT_STATUS_PROPERTY)
        and not root.get(SHADOWS_BUILT_PROPERTY, True)
    ):
        box.label(
            text="Reapply to build sun shadows into the materials.",
            icon="INFO",
        )
    row = box.row()
    row.scale_y = 1.25
    row.operator(
        "smo.apply_game_shaders",
        text=(
            "Reapply Game Shaders"
            if root.get(ROOT_STATUS_PROPERTY)
            else "Apply Game Shaders"
        ),
        icon="NODE_MATERIAL",
    )


class _SearchSetting:
    """A search popup setting one of the scene's Odyssey settings. Each
    operator names bl_property itself: Blender reads it from the class's own
    attributes, never from a base class."""

    setting = ""

    def invoke(
        self,
        context: bpy.types.Context,
        _event: bpy.types.Event,
    ) -> set[str]:
        context.window_manager.invoke_search_popup(self)
        return {"RUNNING_MODAL"}

    def execute(self, context: bpy.types.Context) -> set[str]:
        setattr(context.scene.smo_settings, self.setting, self.selection)
        return {"FINISHED"}


def _stage_items(self: Any, context: bpy.types.Context) -> list[Any]:
    from . import kingdom_enum_items

    return kingdom_enum_items(context.scene.smo_settings, context)


def _scenario_items(self: Any, context: bpy.types.Context) -> list[Any]:
    from .game_shader_lighting import scenario_enum_items

    return scenario_enum_items(context.scene.smo_settings, context)


def _preset_items(self: Any, context: bpy.types.Context) -> list[Any]:
    from .game_shader_lighting import preset_enum_items

    return preset_enum_items(context.scene.smo_settings, context)


class SMO_OT_select_game_shader_scenario(_SearchSetting, Operator):
    bl_idname = "smo.select_game_shader_scenario"
    bl_label = "Search Lighting Scenarios"
    bl_description = "Search for the scenario whose lighting to use"
    bl_property = "selection"
    setting = "game_shader_lighting_scenario"

    selection: EnumProperty(name="Scenario", items=_scenario_items)


def _draw_shadow_strength(layout: Any, settings: Any) -> None:
    row = layout.row()
    row.active = bool(settings.game_shader_shadows)
    row.prop(settings, "game_shader_shadow_strength", slider=True)


def _item_label(items: list[Any], identifier: str, fallback: str) -> str:
    return next(
        (item[1] for item in items if item[0] == identifier and item[0] != "__NONE__"),
        fallback,
    )


def draw_lighting_choice(
    layout: Any,
    context: bpy.types.Context,
    source: str,
) -> None:
    """The pickers for a lighting source: a stage and its scenario, or a
    graphics preset. Standalone models and stage imports share them."""
    settings = context.scene.smo_settings

    if source == SOURCE_STAGE:
        from .stage_picker import LIGHTING_STAGE_MENU

        layout.menu(
            LIGHTING_STAGE_MENU,
            text=_item_label(
                _stage_items(None, context),
                str(settings.game_shader_lighting_stage),
                "Choose a stage",
            ),
            icon="WORLD",
        )
        layout.operator(
            "smo.select_game_shader_scenario",
            text=_item_label(
                _scenario_items(None, context),
                str(settings.game_shader_lighting_scenario),
                "Choose a scenario",
            ),
            icon="VIEWZOOM",
        )
    elif source == SOURCE_PRESET:
        from .graphics_preset_picker import PRESET_MENU

        layout.menu(
            PRESET_MENU,
            text=_item_label(
                _preset_items(None, context),
                str(settings.game_shader_lighting_preset),
                "Choose a preset",
            ),
            icon="LIGHT_SUN",
        )


def draw_model_game_shader_box(
    layout: Any,
    context: bpy.types.Context,
) -> None:
    """Game shaders for standalone imports, with their lighting choice."""
    box = layout.box()
    box.label(text="Game Shaders", icon="SHADING_RENDERED")

    if game_shader_build_is_running():
        box.label(text=game_shader_status() or "Building", icon="TIME")
        box.operator("smo.cancel_game_shaders", icon="CANCEL")
        return

    if game_shader_tool_path(context) is None:
        box.label(
            text="Set smo-materials.exe in the preferences.",
            icon="INFO",
        )
        return

    settings = context.scene.smo_settings
    box.prop(settings, "game_shader_lighting_source", text="Lighting")
    draw_lighting_choice(box, context, str(settings.game_shader_lighting_source))

    row = box.row(align=True)
    row.prop(settings, "game_shader_shadows")
    row.prop(settings, "apply_game_shaders_standalone")
    _draw_shadow_strength(box, settings)
    models = model_mesh_objects(context)

    if not models:
        box.label(text="Select an imported standalone model.", icon="INFO")
        return

    applied = any(obj.get(ROOT_STATUS_PROPERTY) for obj in models)

    if (
        settings.game_shader_shadows
        and applied
        and not all(obj.get(SHADOWS_BUILT_PROPERTY, True) for obj in models)
    ):
        box.label(
            text="Reapply to build sun shadows into the materials.",
            icon="INFO",
        )

    row = box.row()
    row.scale_y = 1.25
    row.operator(
        "smo.apply_game_shaders",
        text="Reapply Game Shaders" if applied else "Apply Game Shaders",
        icon="NODE_MATERIAL",
    )


def draw_game_shader_preferences(preferences: Any, layout: Any) -> None:
    box = layout.box()
    box.label(text="Game Shaders", icon="SHADING_RENDERED")
    box.label(
        text=(
            "Rebuilds stage materials from Odyssey's shader programs "
            "with smo-materials.exe (EEVEE)."
        ),
        icon="INFO",
    )
    box.prop(preferences, "game_shader_tool_path")
    box.prop(preferences, "original_preset_names")
    tool = game_shader_tool_path()

    if tool is None:
        row = box.row()
        row.alert = True
        row.label(
            text=(
                "Not found: choose smo-materials.exe, or install a build "
                "that bundles it in bin/."
            ),
            icon="ERROR",
        )
    else:
        box.label(text=str(tool), icon="CHECKMARK")

    buttons = box.row(align=True)
    buttons.operator(
        "smo.check_game_shader_tool",
        text="Check Tool",
        icon="CHECKMARK",
    )
    buttons.operator(
        "smo.open_game_shader_cache",
        text="Open Package Folder",
        icon="FILE_FOLDER",
    )
    box.label(text=str(game_shader_cache_directory()), icon="DISK_DRIVE")


@persistent
def follow_active_camera(scene: bpy.types.Scene, *_args: Any) -> None:
    """Keeps game-shader skies on the scene's active camera."""
    if scene is None or not scene.get(SKY_SCENE_PROPERTY):
        return

    from .game_shaders import package

    package.follow_active_camera(scene)


HANDLERS = (
    bpy.app.handlers.depsgraph_update_post,
    bpy.app.handlers.frame_change_pre,
)

CLASSES = (
    SMO_OT_apply_game_shaders,
    SMO_OT_cancel_game_shaders,
    SMO_OT_check_game_shader_tool,
    SMO_OT_open_game_shader_cache,
    SMO_OT_select_game_shader_scenario,
)


def register_game_shader_handlers() -> None:
    for handlers in HANDLERS:
        if follow_active_camera not in handlers:
            handlers.append(follow_active_camera)


def unregister_game_shader_handlers() -> None:
    for handlers in HANDLERS:
        if follow_active_camera in handlers:
            handlers.remove(follow_active_camera)
