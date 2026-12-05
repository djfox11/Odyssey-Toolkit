<div align="center">

<p>
  <img src="/docs/logo.png" alt="Odyssey Toolkit" height="250">
</p>

<hr>

**[Installation](docs/installation.md) · [Diagnostics](docs/diagnostics.md) · [Troubleshooting](docs/troubleshooting.md) · [Game Shaders](docs/game-shaders.md) · [Quick Start](#your-first-import) · [Feedback](#feedback)**

</div>

Odyssey Toolkit is a Blender extension for importing and inspecting content from *Super Mario Odyssey*. You can import kingdom stages, individual assets, animations, cameras, materials, lighting and rigs directly into Blender without converting the files first.

> [!IMPORTANT]
> Odyssey Toolkit does **not** include game assets, encryption keys, ROMFS data or tools for obtaining them. You must legally obtain the required game data yourself.

## Requirements

You will need:

- Blender 4.5 LTS or 5.0. Blender 5.1 and later are not supported yet.
- Windows 10/11 x64.
- A Super Mario Odyssey ROMFS.

## Installation

1. Open the **[Releases](https://github.com/djfox11/Odyssey-Toolkit/releases)** page.
2. Under **Assets**, download `odyssey_toolkit_v0.xx.x.zip`.
3. In Blender, open **Edit → Preferences → Get Extensions**.
4. Open the top-right menu, choose **Install from Disk...** and select the downloaded ZIP.
5. In the 3D Viewport, press <kbd>N</kbd> and open the **Odyssey** tab.

The [full installation guide](docs/installation.md) covers updates, checksum verification and removing leftover installations.

## Your First Import

1. Select a ROMFS directory containing `SystemData\WorldList.szs`, `StageData` and `ObjectData`.
2. Choose a stage and scenario.
3. Adjust the import categories and optional stage lighting if needed.
4. Select **Import Stage**.
5. Follow the progress in the panel and Blender's status bar. Press <kbd>Esc</kbd> if you need to cancel.

To import an individual model, expand **Assets & Animations** and choose **Import Standalone Model**.

## Game Shaders

Select an imported stage object and choose **Apply Game Shaders** to rebuild its materials for EEVEE using the game's shader programs. This also applies the scenario's lighting, sky, fog and tone mapping. See the [Game Shaders guide](docs/game-shaders.md) for details.

## Current Scope

The planned scope for 1.0 includes:

- Reconstructing stages and scenarios.
- Importing standalone models and rigs.
- Importing skeletal, material and camera animations.

The following are outside the 1.0 scope:

- Recreating runtime-created actors, game logic and particle systems.
- Matching the game's shaders exactly.
- Supporting cubemaps, texture arrays and shape animation.
- Supporting other operating systems and Blender versions.

## Feedback

When reporting a problem during the beta, please include:

- Your Blender and Windows versions.
- The workflow and stage or asset involved.
- The exact steps to reproduce the problem.
- The Diagnostics summary.

See [Diagnostics](docs/diagnostics.md) for what to collect and [Troubleshooting](docs/troubleshooting.md) for common fixes.

Please do not attach ROMFS files, extracted game assets, encryption keys or complete `.blend` projects containing game data.

## License

Odyssey Toolkit is distributed under the **GNU General Public License v2.0 or later**. See [LICENSE](LICENSE) for the full terms.

Release builds also include `smo-materials.exe` for game shaders. This is a separate program distributed under the MIT License, with its notices included in `bin/THIRD_PARTY_NOTICES.md`.
