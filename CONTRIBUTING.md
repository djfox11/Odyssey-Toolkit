# Contributing to Odyssey Toolkit

Bug reports, feature requests and code contributions are welcome. The current focus is improving stability and getting Odyssey Toolkit ready for 1.0.

## Before You Start

If you are planning a large change, please open an issue first so we can discuss it before you spend time implementing it.

Use the bug report form to report a problem and the feature request form to suggest an addition.

## Development Requirements

Development currently targets:

- Blender 4.5 LTS.
- Windows 10/11 x64.
- The Python version bundled with Blender.

Clone or fork the repository, then install the `odyssey_toolkit` directory as a development copy of the Blender extension.

## Making Changes

When contributing code:

- Keep each change focused on one issue or feature where practical.
- Follow the structure and style of the surrounding code.
- Keep unrelated formatting and refactoring out of the pull request.
- Test the affected workflows in Blender 4.5 LTS.
- Update the documentation when a change affects how people use the extension.
- Add noteworthy changes to `CHANGELOG.md` where appropriate.

## Testing

### Automated checks

CI runs the unit tests, Ruff checks and package validation on every pull request. These checks need Python 3.11, which is bundled with Blender 4.5. Older Python versions cannot import the add-on modules. You can use Blender's interpreter, which already includes `numpy`:

```text
Windows: "C:\Program Files\Blender Foundation\Blender 4.5\4.5\python\bin\python.exe"
macOS:   /Applications/Blender.app/Contents/Resources/4.5/python/bin/python3.11
```

Run these commands from the repository root:

```shell
python -m unittest discover -s tests
python -m ruff check odyssey_toolkit tests tools
python tools/build_package.py --source odyssey_toolkit --archive dist/odyssey_toolkit.zip
python tools/validate_package.py --source odyssey_toolkit --archive dist/odyssey_toolkit.zip
```

If Python 3.11 is not on your `PATH`, use the interpreter path above in place of `python`. You can install Ruff with `python -m pip install ruff`.

### Manual testing

Before opening a pull request, test the affected workflow with legally obtained game data. For importer changes, try more than one stage or asset where practical.

If a change could affect the generated output or import time, compare it with the baseline in the [manual regression checklist](docs/regression-testing.md). Check Blender's console and the Toolkit's diagnostics for unexpected errors.

## Game Data and Copyrighted Material

Do not commit or upload any of the following:

- ROMFS files.
- Extracted Super Mario Odyssey assets.
- Encryption keys.
- Copyrighted textures, models, animations, audio or other game data.
- `.blend` files containing extracted game assets.

## Pull Requests

Explain what changed, why it was needed and how you tested it. Link any related issue and mention any known limitations. Screenshots are welcome.

By contributing, you agree that your contribution will be distributed under the repository's GNU General Public License v2.0 or later.
