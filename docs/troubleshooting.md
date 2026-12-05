# Troubleshooting

## Blender does not show Odyssey Toolkit

If the extension is missing, check the following:

- Make sure you installed `odyssey_toolkit_v0.xx.x.zip` from the release assets. GitHub's **Source code (zip)** archive is not an installable extension.
- Open **Edit > Preferences > Get Extensions > Installed** and check that Odyssey Toolkit is enabled.
- Restart Blender after installing or updating.
- Check that you do not have both an extension installation and an extracted copy under `scripts\addons`.

If Blender still loads an old version, close all Blender processes and check these locations for leftover Odyssey Toolkit directories:

```text
%APPDATA%\Blender Foundation\Blender\<version>\extensions\user_default\odyssey_toolkit
%APPDATA%\Blender Foundation\Blender\<version>\scripts\addons\odyssey_toolkit
```

Remove only the leftover Odyssey Toolkit directories. Keep the surrounding Blender, `extensions`, `scripts` and `addons` directories.

## The stage list does not load

If the stage list is empty or fails to load:

- Select the ROMFS root directory itself.
- Check that it contains `SystemData\WorldList.szs`, `StageData` and `ObjectData`.
- Read the error below the ROMFS field.
- Select **Reload Stages** after changing or replacing the ROMFS.

Selecting a parent directory or `StageData` alone will not work.

A missing `oead` module usually means the wrong ZIP was installed or the release ZIP is incomplete. Download the attached release asset again and check its hash against `SHA256SUMS.txt`. Do not install a separate `oead` package as a workaround.

## An import is slow

The first import can spend most of its time decoding BNTX textures. The persistent texture cache, on by default in the add-on preferences, speeds up later imports. The `smo_performance_timings` and `smo_texture_cache` diagnostics show where the time was spent and whether the cache recorded hits or misses.

If the cached results look corrupt, use **Clear Cache** in the preferences and import again with an empty cache. This does not change the ROMFS or images already packed into a `.blend` file.

## Objects are fallbacks or materials look approximate

Check the selected import's **Diagnostics** summary first. Runtime-only actors, particles, cubemaps, texture arrays and exact game shader behaviour are outside the current supported scope, so some placeholders and approximations are expected.

For unexpected missing models, use **Export Current Stage Report** and check the resolution status. For texture, rig or normal problems, check `smo_texture_errors`, `smo_rig_errors` and `smo_custom_normal_failure_count` on the generated root.

## Game shaders

- **Blender 5.1 or later refuses to install the extension.** Use Blender 4.5 LTS or 5.0. Later versions use a newer Python than the bundled `oead` wheel supports.
- **Materials look plain or unlit in Cycles.** Game shaders only work in EEVEE. Untick **Game shaders** before importing to keep the Toolkit's own materials for Cycles.
- **The first Rendered view or render takes minutes.** Blender is compiling each material's shader. Later views of the same stage are fast.
- **Apply Game Shaders reports that OpenGL 4.5 is unavailable.** Use **Check Tool** in the Game Shaders preferences, and update your graphics driver.
- **Water or glass looks dotted on Blender 4.5.** Blender 4.5 with the Vulkan backend draws nothing for some blended materials, so the Toolkit dithers water and glass there instead. Switch **Preferences › System › Backend** to OpenGL, or use Blender 5.0, to see them blended.
- **Your antivirus flags or blocks `smo-materials.exe`.** The tool in the add-on's `bin` folder is not code-signed, which some antivirus programs distrust. Check the release ZIP's hash against `SHA256SUMS.txt`, then allow the file.

## Re-import failed or was cancelled

If a re-import fails or is cancelled, the previous successful result should remain in the scene. Check that its root still has `smo_import_status` set to `FINISHED`, then collect the latest attempt's status and the console traceback.

Keep the preserved result in the scene when reporting a reproducible failure.

## Report a bug

Read [Diagnostics](diagnostics.md), then open a [bug report](https://github.com/djfox11/Odyssey-Toolkit/issues/new/choose).

Do not upload ROMFS files, extracted game assets, encryption keys, texture-cache entries or `.blend` files containing Nintendo-owned assets.
