from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path, PurePosixPath
import subprocess
import zipfile


ROOT_FILES = ("LICENSE", "CHANGELOG.md")
# Which commit a ZIP was built from, for Copy Debug Info (debug_info.py).
BUILD_INFO_MEMBER = "build_info.json"


def build_stamp(source: Path) -> dict[str, object] | None:
    """The commit the source is at, whether the add-on folder has changes
    not committed, and today's date; None outside a git checkout."""

    def git(*args: str) -> str:
        return subprocess.run(
            ["git", "-C", str(source.parent), *args],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()

    try:
        commit = git("rev-parse", "--short", "HEAD")
        modified = bool(git("status", "--porcelain", "--", source.name))
    except (OSError, subprocess.CalledProcessError):
        return None
    return {
        "commit": commit,
        "modified": modified,
        "built": date.today().isoformat(),
    }
GAME_SHADER_TOOL_FILES = ("smo-materials.exe", "THIRD_PARTY_NOTICES.md")
GAME_SHADER_TOOL_MEMBER = PurePosixPath("bin")


def game_shader_tool_files(
    directory: Path,
) -> tuple[tuple[Path, PurePosixPath], ...]:
    """smo-materials.exe and its notices, packaged under bin/."""
    files: list[tuple[Path, PurePosixPath]] = []
    for name in GAME_SHADER_TOOL_FILES:
        path = directory / name
        if not path.is_file():
            raise ValueError(f"game shader tool file does not exist: {path}")
        files.append((path, GAME_SHADER_TOOL_MEMBER / name))
    return tuple(files)


def package_files(
    source: Path,
    game_shader_tool: Path | None = None,
) -> tuple[tuple[Path, PurePosixPath], ...]:
    files: list[tuple[Path, PurePosixPath]] = []
    for path in sorted(source.rglob("*")):
        relative_path = path.relative_to(source)
        if not path.is_file():
            continue
        if "__pycache__" in relative_path.parts or path.suffix == ".pyc":
            continue
        if game_shader_tool is not None and (
            relative_path.parts[:1] == GAME_SHADER_TOOL_MEMBER.parts
        ):
            continue
        files.append((path, PurePosixPath(relative_path.as_posix())))

    if game_shader_tool is not None:
        files.extend(game_shader_tool_files(game_shader_tool))

    repository_root = source.parent
    for name in ROOT_FILES:
        path = repository_root / name
        if not path.is_file():
            raise ValueError(f"required package file does not exist: {path}")
        files.append((path, PurePosixPath(name)))
    return tuple(files)


def build_archive(
    source: Path,
    archive_path: Path,
    game_shader_tool: Path | None = None,
) -> None:
    files = package_files(source, game_shader_tool)
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(
        archive_path,
        mode="w",
        compression=zipfile.ZIP_DEFLATED,
        compresslevel=9,
    ) as archive:
        for source_path, member_path in files:
            archive.write(source_path, member_path.as_posix())
        stamp = build_stamp(source)
        if stamp is not None:
            archive.writestr(BUILD_INFO_MEMBER, json.dumps(stamp, indent=2) + "\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build a root-layout Odyssey Toolkit extension ZIP."
    )
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument(
        "--game-shader-tool",
        type=Path,
        help=(
            "Folder holding a published smo-materials.exe and its "
            "THIRD_PARTY_NOTICES.md, bundled under bin/"
        ),
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    build_archive(args.source, args.archive, args.game_shader_tool)
    print(f"Built package: {args.archive}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
