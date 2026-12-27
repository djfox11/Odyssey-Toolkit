# Changelog

This file records notable changes in each Odyssey Toolkit release.

## Unreleased

### Added

- Added support for Blender 5.1 and 5.2 LTS. The extension now also bundles the unmodified `oead` 1.3.0 CPython 3.13 wheel. Blender 4.5 LTS and 5.0 keep using `oead` 1.2.9.post4.

## 0.43.0 - 2026-12-05

### Added

- Added **Game Shaders**, which rebuilds an imported stage's materials for EEVEE using the game's shader programs, along with the scenario's lighting, sky, fog and tone mapping. It runs the bundled `smo-materials.exe` in the background and can be applied from the Stage Importer panel or after each import. The Game Shaders preferences let you choose and check the tool.
  - Sun shadows, with a **Shadow strength** slider.
  - Skies and cloud layers drawn in the game's order around the camera.
  - Translucent materials blended as the game blends them, with water and glass showing the scene behind them.
  - Light-pool decals, such as Metro's concert floor lights, brighten the floor under them.
- Added game shaders for standalone models. The **Game Shaders** box under **Assets & Animations** lights them with a stage's scenario, any graphics preset or neutral lighting, and **After import** applies them to each standalone import.
- Added a **Lighting** choice to the Stage Importer: the stage's own, another stage's scenario, a graphics preset or neutral. It lights both the Toolkit's stage lights and game shaders.
- Added **Material animations**: stages play each model's own material animations (scrolling water and lava, waving flags), looping over the timeline, with or without game shaders. Applying game shaders to an animated model moves its clip onto the new materials.
- Added English graphics preset names, grouped by kingdom. The **Original preset names** preference shows the game's Japanese names instead.
- Added **Copy Debug Info** to the Diagnostics panel. It copies the Toolkit build, Blender, GPU and the importer settings for bug reports, with no file paths or game data.
- Added the source archive name to imported meshes through `smo_source_archive`.

### Changed

- These are now on by default for new installations: **Import armatures and skin weights**, **Use persistent texture cache**, **Game shaders** for stage imports, and **After import** for standalone game shaders. Existing installations keep their saved preferences.
- The stage pickers show a submenu per kingdom. Typing still searches every stage.
- The scale-compensation helper bones of imported rigs are kept in a hidden **SMO Scale Compensation** bone collection.
- Supported Blender versions are 4.5 LTS and 5.0. Blender 5.1 and later refuse the extension, as they use a newer Python than its bundled `oead` wheel.

### Fixed

- Fixed stage imports leaving brown placeholder materials when a model's textures are in a shared archive not named after it, such as Metro's citizens (`CityManTexture.szs`) and building interior. Stage imports now search the closest-named texture archive, as standalone imports already did, and Metro's map-object texture archive (`CityWorldHomeStageTextureMapObj.szs`) for its chairs and signs. This showed whenever game shaders were off.
- Fixed **Copy Debug Info** failing on Blender 5.0.

### Release engineering

- Release ZIPs bundle the pinned `smo-materials.exe` and its notices under `bin/`, checked against the SHA-256 checksums in `tools/game_shader_tool.json`. `tools/build_package.py` takes `--game-shader-tool` and stamps each ZIP with its commit in `build_info.json`.
- The package validator requires `blender_version_max` in the manifest.

## 0.42.1 - 2026-09-19

### Fixed

- Gave each placed stage object its own `[ID] ObjectName` collection. Shared placement metadata is stored on that collection instead of being duplicated on every generated mesh object.

## 0.42.0 - 2026-09-14

### Added

- Grouped imported stage objects into stable source-asset collections under their existing category collections. This made all occurrences of an asset easier to select and replace from the Outliner.

### Fixed

- Added support for FMAT blend coefficient-map routes and saturating post operations, restoring poison surface colour blends and nested lava emission chains.
- Corrected the operand order in FMAT blend equation 1 and the missing coefficient in equation 2. Reproduced the view-dependent `sphere_const_color*` modulation used by Luncheon lava instead of treating every HDR constant as an unconditional emission contribution.

## 0.41.3 - 2026-08-31

### Added

- Added searchable selectors for stages, scenarios, BFRES animations and BFRES camera animations.

### Changed

- Standalone models now import directly into the active collection, with their generated objects selected. They no longer create a wrapper collection and root used only for testing.
- Cached compatible BFRES animation choices for imported armatures.

## 0.41.2 - 2026-08-29

### Fixed

- Restored global stage lighting for stages whose generated Lighting collection was empty before the World and Sun were created.

## 0.41.1 - 2026-08-28

### Fixed

- Fixed textureless and base-colour materials failing to pass on the experimental cloth option. This could abort an entire static-model archive import, leaving out ground, scenery and procedural ocean geometry.

## 0.41.0 - 2026-08-27

### Changed

- Renamed the extension package and manifest ID from `smo_kingdom_importer` to `odyssey_toolkit` ahead of 1.0.
- Kept the existing `smo.*` Blender operator IDs and generated scene metadata for compatibility.
- Updated cache storage, installation instructions and tagged-release packaging for the Odyssey Toolkit name, while keeping support for finding legacy caches.
- Reduced the repository to the core add-on, release metadata and one self-contained tagged-release workflow.

## 0.40.0 - 2026-08-27

### Changed

- Renamed the public extension from Super Mario Odyssey Kingdom Importer to Odyssey Toolkit. The `smo_kingdom_importer` package ID, `smo.*` operators, preferences and generated metadata were preserved.
- Organised the interface around stage, asset, animation and diagnostic workflows.
- Removed the experimental labels from BFRES custom normals and armatures.
- Enabled validated BFRES custom normals by default for new installations.
- Kept armatures and skin weights optional because they increase stage import cost.
- Added an experimental cloth NoV/Fresnel approximation, disabled by default, while retaining the parsed shader metadata.
- Made visual stage categories the default. Audio, Technical and Unclassified placements remain available as optional diagnostic categories.
- Added a visible Diagnostics panel with current-stage report export and a summary of the selected import.
- Set the supported runtime to Blender 4.5 LTS on Windows x64.
- Bundled the unmodified `oead` 1.2.9.post4 CPython 3.11 wheel so installation does not require a separate download.

### Release engineering

- Added the GPL 2.0 licence text, release glossary, compatibility decision record, release package builder and release-candidate checklist.
- Kept the existing 38-script Blender regression matrix and static source/ZIP checks.

## 0.39.1 - 2026-08-23

- Fixed shader and stage-import regressions introduced by the 0.39 material translation changes.

## 0.39.0 - 2026-08-23

- Expanded FMAT translation to handle packed-mask channels, AO, SSS, glass transmission, alpha and render states, face culling and inactive-output diagnostics.

## 0.38.0 - 0.38.4

- Added native material animation, animated texture matrices and BFRES segment-scale compensation that preserves the hierarchy.

## 0.37.0

- Added native FSCN/FCAM camera animation and improved FSKA scale inheritance.

## 0.36.0 - 0.36.6

- Added native skeletal and bone-visibility animation, companion animation packages and the first experimental cloth NoV translation.

## 0.35.0 - 0.35.3

- Added validated FSKL armatures, skin weights and deformation, and corrected the source bone axes.

## 0.34.0 and earlier

- Added stage and scenario importing, nested zones, model resolution, BFRES/BNTX decoding, materials, textures, sky, approximate lighting, the actor registry, diagnostics, cancellation and performance measurements.
