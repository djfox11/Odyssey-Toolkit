# Diagnostics

Odyssey Toolkit stores information on generated objects to help you work out whether a problem comes from unsupported game content or an importer failure. Include the relevant diagnostics when reporting a problem, with private filesystem paths removed.

## Diagnostics panel

In the 3D Viewport, press <kbd>N</kbd>, open the **Odyssey** tab and expand **Diagnostics**. Select an object from an imported stage to see its summary. This includes the placement and generated mesh-object counts, diagnostic cube fallbacks, unsupported assets, texture errors and custom-normal failures.

**Copy Debug Info** copies a short summary for bug reports: the Toolkit build, the game shader tool's version, Blender, Windows, your GPU and its backend, the render and compositor setup, and the Stage Importer and Game Shaders settings. It contains no file paths and nothing from the game. Paste it into your report.

A fallback does not always mean something went wrong. Runtime-created actors, collision, particles and other unsupported systems can appear as diagnostic placeholders.

## Generated root properties

For more detail, select the generated stage root and open **Object Properties > Custom Properties**. The following fields are useful when investigating a problem:

- `smo_import_status`, `smo_stage_name` and `smo_scenario`.
- `smo_placement_count` and `smo_static_mesh_object_count`.
- `smo_cube_fallback_count` and `smo_unsupported_assets`.
- `smo_texture_errors`, `smo_rig_errors` and `smo_custom_normal_failure_count`.
- `smo_performance_total_seconds` and `smo_performance_timings`.
- `smo_texture_cache`.

Re-importing replaces the previous generated result only when the new import succeeds. If it fails or is cancelled, the previous finished result stays in the scene, and the latest attempt is recorded separately.

## Model-resolution report

Choose **Export Current Stage Report** in the Diagnostics panel, or run **Export Model Report** from Blender's <kbd>F3</kbd> search.

The JSON report includes placement classifications, nested-zone paths, composed transforms and model resolution results. ObjectData paths are relative to the ROMFS, so the report does not store the absolute ROMFS path.

Do not attach ROMFS files, extracted assets, texture caches or `.blend` files containing game assets to a public issue.

## Console output

On Windows, open **Window > Toggle System Console** before reproducing the problem. Completed imports print a timing summary there. If an import fails, the exception and traceback are usually the most useful information to include.

When reporting a bug, please include:

- The **Copy Debug Info** text, which covers your Odyssey Toolkit, Blender and Windows versions.
- The affected workflow, stage and scenario, or asset type.
- The shortest exact set of steps that reproduces the problem.
- The Diagnostics summary and relevant root properties.
- The traceback or warning text, with private paths removed.
- Whether the same operation worked in an earlier Toolkit version.

Check [Troubleshooting](troubleshooting.md) for common fixes before opening an issue.
