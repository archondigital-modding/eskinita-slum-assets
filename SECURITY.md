# Security

## Supported versions

Only the latest version on the `main` branch gets fixes.

## Report a problem

Please do not open a public issue for a security problem. Use **Security > Report a vulnerability** on this repository's GitHub page. Only the maintainer can read it.

Tell us which file it is about, what happens, how to repeat it, and what somebody could do with it. This is a hobby project of one person: expect a first answer within about a week.

## What is in here

- **The houses** (`Assets/`, `Originals/`) are models, pictures and settings. They contain no code.
- **`Add RealVision.bat`** is optional. It starts a PowerShell script, `AssetKit/realvision/add_realvision.ps1`, which reads your own copy of RealVision Decals and writes a new folder, `With RealVision`. It does not go online, does not need administrator rights, and changes neither `Assets` nor the pack. Windows blocks scripts by default, so the `.bat` file allows this one script for this one run. Your Windows settings stay as they are.
- **The Python scripts** (`AssetKit/*.py`) are only for building the houses yourself. They need `bpy`, `numpy`, `pillow` and `qrcode` from the Python Package Index.

Only run scripts that you got from this repository.

## Review

The scripts were last reviewed for security on 23 December 2026, as a part of the author's development workflow. That covered use of the network, files and other programs, handling of folder names and pictures, and secrets in the repository. No open problems were found.

The review was done with AI tools. It is not an audit by an independent company, and it does not cover the packages listed above.
