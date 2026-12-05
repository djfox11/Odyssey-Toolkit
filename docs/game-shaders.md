# Game Shaders

**Game Shaders** rebuilds an imported stage's materials as Blender node materials using *Super Mario Odyssey*'s shader programs. The materials run the game's shading through nodes rather than the Toolkit's usual Principled BSDF approximation. They are made for **EEVEE** and use the scenario's lighting, sky, fog and tone mapping.

> [!NOTE]
> Game shaders only work in EEVEE. If you render with **Cycles**, untick **Game shaders** in the Stage Importer (and **After import** under **Assets & Animations › Game Shaders**) before importing, to keep the Toolkit's own materials.

## Using it

**Game shaders** next to **Stage lighting** is on by default, so game shaders are applied after every stage import. Switch the viewport to **Rendered** shading to see the result.

To apply them to a stage imported with the option off:

1. Select an object from that stage.
2. In **Stage Importer › Game Shaders**, select **Apply Game Shaders**.

The **Lighting** choice in the Stage Importer lights the stage with its own scenario, another stage's scenario, a graphics preset or neutral lighting.

Standalone models get game shaders too. **Assets & Animations › Game Shaders** chooses their lighting, and **After import** (on by default) applies game shaders to each standalone import. **Apply Game Shaders** works on the selected standalone models when no imported stage is active.

The tool runs in the background. The panel and status bar show which archive it is reading. Press <kbd>Esc</kbd> or select **Cancel Game Shaders** to stop it.

The first run can take a while. After that, the stage's package is cached and reused unless the ROMFS, imported archives or tool have changed. Opening Rendered view or rendering for the first time also compiles each material's shader, which can take a few minutes for a large stage.

## What changes in the scene

Each mesh's material is replaced with one built from its game material. If the tool cannot read a mesh, it keeps its Toolkit material, and its name is printed in the system console.

A **Game Shaders** collection is added under the stage. It contains an **SMO Lighting** empty and the stage's **sky**, which follows the scene's active camera. Rotate **SMO Lighting** around Z to rotate the light, sun and sky together. Unlock X and Y if you want to tilt them.

The compositor gets an **SMO Stage** group for fog, the tone curve and colour grading. If you already have your own compositor nodes, the group is added without connections so you can connect it yourself.

The render engine is set to EEVEE and the view transform to **Standard**, as the compositor applies the game's tone mapping.

The materials use the meshes' normals, UV maps (`UVMap`, `UVMap.001`, `UVMap.002`) and `Color` vertex colours. Leave **Apply BFRES custom normals** enabled, which is the default. Rigged meshes remain deformable.

The Toolkit's stage lighting, including the World, Sun and placed lights, does not affect these materials because their lighting is built into the material. You can turn the Toolkit's lighting off or leave it enabled.

Re-importing a stage with **Game shaders** off restores the Toolkit's materials.

With **Material animations** on (the default), each model's own material animations, such as scrolling water and waving flags, play on the timeline with game shaders as well.

## The tool

Game shaders use **smo-materials.exe**, a self-contained Windows program that reads stage archives from your ROMFS, translates their shaders and bakes the lighting. It does not include game data. Release builds include it in the add-on's `bin` folder. To use another copy, set its path under **Preferences › Game Shaders › smo-materials.exe**.

Use **Check Tool** to see the tool's version and check whether your machine supports OpenGL 4.5, which is needed for stage lighting. **Open Package Folder** opens the cache, which has one folder per stage scenario. You can delete cached packages; they will be rebuilt when needed.

If OpenGL 4.5 is unavailable, the tool reports the problem and leaves the scene unchanged. If a scenario has no graphics area of its own, the tool uses its kingdom's home stage, as the Toolkit's stage lighting does. If neither has one, it uses neutral studio lighting.

`smo-materials.exe` and its bundled code are distributed under the MIT License. See `bin/THIRD_PARTY_NOTICES.md` for details. The material builder in `odyssey_toolkit/game_shaders` is copied from the OdysseyBlenderMaterials project. Make changes in that project and sync them here.

## Building a release with the tool

The executable is not committed to the repository. To include it in a release, pass a folder containing a published `smo-materials.exe` and its `THIRD_PARTY_NOTICES.md` to the package builder:

```text
python tools/build_package.py --source odyssey_toolkit --archive odyssey_toolkit.zip --game-shader-tool <folder>
```

For local development, copy those two files into `odyssey_toolkit/bin/`, which Git ignores.
