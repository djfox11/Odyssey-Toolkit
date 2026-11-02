"""The game shader tool a release bundles, pinned by checksum.

smo-materials.exe is built outside this repository, so CI can't build it. A
GitHub release of this repository holds it instead (tag
smo-materials-v<version>, two assets: smo-materials.exe and
THIRD_PARTY_NOTICES.md), and tools/game_shader_tool.json pins that tag and
both files' SHA-256. The release workflow downloads the assets and runs
"verify" before bundling them, so a release can only ship the exact files
pinned here.

    python tools/game_shader_tool_pin.py pin <folder> --version 0.6.8
        Writes the pin from a folder holding the two files (after publishing
        a new smo-materials.exe). Upload the same two files to a release
        tagged as the pin says.
    python tools/game_shader_tool_pin.py tag
        Prints the release tag to download from.
    python tools/game_shader_tool_pin.py verify <folder>
        Checks a folder's two files against the pin.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


PIN_PATH = Path(__file__).with_name("game_shader_tool.json")
TOOL_FILES = ("smo-materials.exe", "THIRD_PARTY_NOTICES.md")
TAG_PREFIX = "smo-materials-v"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def make_pin(folder: Path, version: str) -> dict[str, object]:
    missing = [name for name in TOOL_FILES if not (folder / name).is_file()]
    if missing:
        raise ValueError(f"{folder} is missing {', '.join(missing)}")
    return {
        "version": version,
        "tag": f"{TAG_PREFIX}{version}",
        "files": {name: sha256(folder / name) for name in TOOL_FILES},
    }


def read_pin(path: Path = PIN_PATH) -> dict[str, object]:
    pin = json.loads(path.read_text(encoding="utf-8"))
    files = pin.get("files")
    if not isinstance(pin.get("tag"), str) or not isinstance(files, dict):
        raise ValueError(f"{path} needs a 'tag' and a 'files' table")
    if set(files) != set(TOOL_FILES):
        raise ValueError(f"{path} must pin exactly {', '.join(TOOL_FILES)}")
    return pin


def verify(folder: Path, pin: dict[str, object]) -> list[str]:
    """What doesn't match the pin (empty when everything does)."""
    problems = []
    for name, expected in pin["files"].items():
        path = folder / name
        if not path.is_file():
            problems.append(f"{name} is missing from {folder}")
        elif sha256(path) != expected:
            problems.append(f"{name} does not match the pinned SHA-256")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    pin_command = commands.add_parser("pin", help="write the pin from a folder")
    pin_command.add_argument("folder", type=Path)
    pin_command.add_argument("--version", required=True)
    commands.add_parser("tag", help="print the release tag to download from")
    verify_command = commands.add_parser("verify", help="check a folder")
    verify_command.add_argument("folder", type=Path)
    args = parser.parse_args()

    if args.command == "pin":
        pin = make_pin(args.folder, args.version)
        PIN_PATH.write_text(json.dumps(pin, indent=2) + "\n", encoding="utf-8")
        print(f"Pinned {pin['tag']} in {PIN_PATH.name}")
        return 0

    pin = read_pin()

    if args.command == "tag":
        print(pin["tag"])
        return 0

    problems = verify(args.folder, pin)
    for problem in problems:
        print(f"error: {problem}")
    if problems:
        return 1
    print(f"Verified {pin['tag']}: {', '.join(TOOL_FILES)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
