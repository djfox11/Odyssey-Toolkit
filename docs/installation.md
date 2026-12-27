# Installation

Odyssey Toolkit supports Blender 4.5 LTS to 5.2 LTS on Windows 10/11 x64. Blender will refuse to install it in later versions. You will also need a legally obtained Super Mario Odyssey ROMFS. The extension does not include game data or tools for obtaining it.

## Download the extension

1. Open the [Odyssey Toolkit releases page](https://github.com/djfox11/Odyssey-Toolkit/releases).
2. Open the release you want to install.
3. Under **Assets**, download `odyssey_toolkit_v0.xx.x.zip`.

Make sure you download the attached release ZIP. GitHub's **Source code (zip)** and **Source code (tar.gz)** downloads are repository snapshots and cannot be installed as Blender extensions.

Each release also includes `SHA256SUMS.txt`. To check your download, put both files in the same directory and run these commands in PowerShell:

```powershell
Get-FileHash .\odyssey_toolkit_v0.xx.x.zip -Algorithm SHA256
Get-Content .\SHA256SUMS.txt
```

Compare the ZIP's hash with its entry in `SHA256SUMS.txt`. They must match, although letter case does not matter.

## Install in Blender

1. Open **Edit > Preferences > Get Extensions**.
2. Open the top-right menu and choose **Install from Disk...**.
3. Select the downloaded release ZIP.
4. Enable Odyssey Toolkit if Blender asks, then restart Blender.
5. In the 3D Viewport, press <kbd>N</kbd> and open the **Odyssey** tab.

The release includes a compatible `oead` wheel for each supported Blender version, so you do not need to install `oead` separately into Blender.

## Select the ROMFS

Choose your extracted ROMFS directory in the Odyssey sidebar. It must contain at least the following:

```text
romfs\
├── ObjectData\
├── StageData\
└── SystemData\
    └── WorldList.szs
```

Once the directory passes validation, choose a stage and scenario, then select **Import Stage**. Use **Reload Stages** if you change the ROMFS contents.

## Update or remove

For versions 0.41.0 and later, use **Install from Disk...** to install the newer release ZIP. If Blender will not replace the installed extension, remove Odyssey Toolkit from the **Installed** extensions list, restart Blender and install the new ZIP.

If you are upgrading from 0.40.0 or earlier, remove the old `smo_kingdom_importer` package first. Imported scene data and the existing `smo.*` operators remain compatible.

Removing the extension does not delete meshes, materials, images or other data already saved in a `.blend` file.

See [Troubleshooting](troubleshooting.md) if Blender loads an unexpected version or does not accept your ROMFS.
