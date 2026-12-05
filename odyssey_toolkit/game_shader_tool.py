"""Calls smo-materials.exe, the tool that rebuilds Odyssey's own shaders.

The tool reads the user's ROMFS and writes a package (package.json, textures
and lighting) that ``game_shaders.package.apply`` turns into node materials.
This module has no Blender dependency so its command building and result
parsing can be unit tested.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
from typing import Iterable


TOOL_FILE_NAME = "smo-materials.exe"
BUNDLED_TOOL_RELATIVE_PATH = Path("bin") / TOOL_FILE_NAME
ARCHIVE_LIST_NAME = "archives.txt"
PRESET_PREFIX = "preset:"
# GraphicsPreset.szs also holds an index of the presets, which isn't one.
PRESET_INDEX_NAME = "GraphicsPresetList"
UV_MAPS = ("UVMap", "UVMap.001", "UVMap.002")
COLOUR_ATTRIBUTE = "Color"

EXIT_OK = 0
EXIT_USAGE = 1
EXIT_FAILED = 2
EXIT_NO_OPENGL = 3

_UNSAFE_PATH_CHARACTERS = re.compile(r"[^A-Za-z0-9_.-]+")


@dataclass(slots=True, frozen=True)
class ToolResult:
    status: str
    message: str
    package_path: Path | None
    material_count: int
    skipped: tuple[tuple[str, str], ...]

    @property
    def succeeded(self) -> bool:
        return self.status in {"ok", "cached"}


def resolve_tool_path(custom_path: str, addon_directory: Path) -> Path | None:
    """The tool chosen in the preferences, else the copy bundled in bin/."""
    custom = str(custom_path).strip()

    if custom:
        path = Path(custom).expanduser()

        if path.is_dir():
            path = path / TOOL_FILE_NAME

        return path if path.is_file() else None

    bundled = addon_directory / BUNDLED_TOOL_RELATIVE_PATH
    return bundled if bundled.is_file() else None


def lighting_spec(stage_name: str | None, scenario_number: int) -> str:
    """The tool's --lighting value: the stage's scenario area, or "css"."""
    if not stage_name:
        return "css"

    return f"{stage_name}/scenario{int(scenario_number)}"


def preset_spec(preset_name: str) -> str:
    """The tool's --lighting value for a graphics preset by name."""
    return f"{PRESET_PREFIX}{preset_name}"


def preset_names_from_files(file_names: Iterable[str]) -> tuple[str, ...]:
    """The graphics presets in GraphicsPreset.szs, from its file names."""
    names = {
        PurePosixPath(name).stem
        for name in file_names
        if PurePosixPath(name).suffix == ".byml"
    }
    names.discard(PRESET_INDEX_NAME)
    return tuple(sorted(names))


def sorted_archives(names: Iterable[str]) -> tuple[str, ...]:
    return tuple(
        sorted(
            {str(name).strip() for name in names if str(name).strip()},
            key=str.casefold,
        )
    )


def package_directory(
    cache_root: Path,
    stage_name: str,
    scenario_number: int,
    lighting: str = "",
) -> Path:
    """One package folder per stage scenario, and per other lighting it was
    imported with (lighting, the tool's --lighting value; empty for its
    own); the tool keeps it up to date."""
    safe_stage = _UNSAFE_PATH_CHARACTERS.sub("_", stage_name) or "Stage"
    name = f"{safe_stage}_Scenario{int(scenario_number)}"

    if lighting:
        digest = hashlib.sha1(lighting.encode("utf-8")).hexdigest()[:10]
        name += f"_{digest}"

    return cache_root / name


def model_package_directory(
    cache_root: Path,
    archives: Iterable[str],
    lighting: str,
) -> Path:
    """One package folder per standalone model and lighting choice."""
    archives = sorted_archives(archives)
    digest = hashlib.sha1(
        json.dumps([archives, lighting], ensure_ascii=False).encode("utf-8")
    ).hexdigest()[:10]
    first = _UNSAFE_PATH_CHARACTERS.sub("_", archives[0]) if archives else "Model"
    return cache_root / "Models" / f"{first}_{digest}"


def write_archive_list(directory: Path, archives: Iterable[str]) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / ARCHIVE_LIST_NAME
    path.write_text(
        "".join(f"{archive}\n" for archive in archives),
        encoding="utf-8",
    )
    return path


def export_command(
    tool_path: Path,
    romfs_root: Path,
    output_directory: Path,
    archive_list: Path,
    lighting: str,
) -> list[str]:
    return [
        str(tool_path),
        "export",
        str(romfs_root),
        str(output_directory),
        f"@{archive_list}",
        "--lighting",
        lighting,
        "--no-meshes",
        "--json",
    ]


def check_command(tool_path: Path) -> list[str]:
    return [str(tool_path), "check-gl", "--json"]


def version_command(tool_path: Path) -> list[str]:
    return [str(tool_path), "version", "--json"]


def parse_result(stdout: str, exit_code: int) -> ToolResult:
    """Reads the JSON status line the tool prints last with --json."""
    document = None

    for line in reversed(stdout.splitlines()):
        line = line.strip()

        if not line.startswith("{"):
            continue

        try:
            document = json.loads(line)
        except json.JSONDecodeError:
            continue

        if isinstance(document, dict):
            break

        document = None

    if document is None:
        message = stdout.strip().splitlines()[-1] if stdout.strip() else ""
        return ToolResult(
            status="error",
            message=(
                message
                or f"smo-materials exited with code {exit_code} "
                "and no status"
            ),
            package_path=None,
            material_count=0,
            skipped=(),
        )

    status = str(document.get("status", "error"))

    if exit_code == EXIT_NO_OPENGL:
        status = "no-opengl"
    elif exit_code != EXIT_OK and status in {"ok", "cached"}:
        status = "error"

    package = document.get("package")
    skipped = tuple(
        (str(entry.get("archive", "")), str(entry.get("error", "")))
        for entry in document.get("skipped") or ()
        if isinstance(entry, dict)
    )
    return ToolResult(
        status=status,
        message=str(document.get("message", "")),
        package_path=Path(package) if package else None,
        material_count=int(document.get("materials", 0) or 0),
        skipped=skipped,
    )


def progress_archive(line: str, archives: Iterable[str]) -> str | None:
    """The archive a tool log line reports on ("Kuribo: 3 visible meshes")."""
    name, separator, _ = line.partition(":")

    if not separator:
        return None

    name = name.strip()
    return name if name in set(archives) else None


def describe_failure(result: ToolResult) -> str:
    if result.status == "no-opengl":
        return (
            "Stage lighting needs OpenGL 4.5 for smo-materials: "
            f"{result.message}"
        )

    return result.message or "smo-materials failed"
