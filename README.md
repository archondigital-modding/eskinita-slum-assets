# Eskinita Slum Assets (beta)

**Version 0.7.1-beta**, for the Eskinita mod 0.7.0-beta ([what is new](CHANGELOG.md))

**[Subscribe on Paradox Mods](https://mods.paradoxplaza.com/mods/173600/Any)**, together with [Eskinita](https://mods.paradoxplaza.com/mods/173601/Any).

Light, matte shanty houses for Cities: Skylines II, modelled on informal settlements in the Philippines. Made for the
[Eskinita](https://github.com/archondigital-modding/eskinita) mod, which arranges them into whole settlements.

![All the houses](docs/houses.jpg)

| Folder names | What they are | Triangles, close up |
|---|---|---|
| `ESKKubo`, `ESKBarong`, `ESKBakuran`, `ESKPatong` | single houses, one to three floors | 126 to 542 |
| `ESKTindahan` | sari-sari stores | 134 to 488 |
| `ESKHilera`, `ESKLooban`, `ESKKumpol`, `ESKPurok` | rows and clusters, up to 36 homes | 212 to 6,632 |
| `ESKTatlo` | ten three-floor houses, 5.4 x 4.4 x 8.8 m | 104 to 174 |
| `ESKHalo` | twenty houses of one to four floors, no two alike in outline: roof decks, overhangs, balconies, outside stairs, towers, unfinished tops | 96 to 434 |
| `ESKKanto01`, `ESKKanto02` | two-floor houses with a triangular plan (45 and 30 degrees), for the corners between lanes | 188 and 116 |
| `ESKTubigan` | eight homes on stilts, for shallow water and steep ground | 168 to 244 |
| `ESKEntablado01` | a platform on posts: Eskinita puts it under any other house | 100 |
| `ESKSiksik`, `ESKKerb01` | shacks for the gaps, a piece of broken kerb | 30 to 100 |

Every one has three levels of detail, and all share one texture (`ESKAtlas`), so a whole settlement costs the memory of one house.

![The eight big clusters](docs/mixed-heights.jpg)
![Sari-sari stores](docs/stores.jpg)
![The two corner houses, front and long side](docs/corner-houses.jpg)
![Homes on stilts](docs/stilts.jpg)
![Three-floor houses](docs/three-floors.jpg)

## Model index

Every model with its name and its triangles at the three levels of detail, not counting the window panes of 0.7.1-beta:
[single homes and stores](docs/model-index-1.jpg), [mixed homes and corner houses](docs/model-index-2.jpg),
[rows, lanes and clusters](docs/model-index-3.jpg), [tall homes, shacks and stilt houses](docs/model-index-4.jpg).

`Originals/` holds the author's earlier houses (names with `PH`). They are heavier (about 10,000 to 60,000 triangles, a texture each) and are here for completeness.

## Install

Import the folders in `Assets/` with the game's asset editor. Keep `ESKAtlas` next to them. The mod finds them by name, so do not rename them.
Nothing else is required.

The files ending in `_Wif` are the windows that light up at night. The editor gives them a neutral light by default. The version on Paradox Mods uses `#F5C27A` at a
brightness of 0.40, which you can set for each of these files in the import panel.

## Optional: more wear with RealVision

[RealVision Decals](https://github.com/MiguelRita/RealVision-Decals) by Miguel Rita can add extra rust, mud and graffiti to the walls and roofs.
**The houses are complete without it.** The pack is not included here; the tool below uses your own copy. Windows only, nothing else to install:

1. Subscribe to **RealVision Decals** on Paradox Mods and start the game once, so that it is downloaded.
2. Double-click **`Add RealVision.bat`**. If it does not find the pack, drag the pack's folder onto it.
3. In the game's asset editor, choose the new folder `With RealVision` as the project folder and import its `Assets`, instead of the `Assets` here.

Your `Assets` folder is not changed, so you can go back by importing it again: the houses are replaced, not doubled, as long as the folder you import is called `Assets`
and lies directly in the project folder.

Keep `With RealVision` for your own game. Please do not publish it: see the licensing table.

## Build the houses yourself

These scripts make the houses as they were in version 0.6.1-beta. The new textures, the shop counters, the patched roofs and the two corner houses of 0.7.0-beta were
added afterwards and are only in `Assets/`, so build into another folder if you want to keep them.

```
pip install bpy numpy pillow qrcode
python AssetKit/build_atlas.py && python AssetKit/build_kit.py MyAssets
```

| Option for `build_atlas.py` | Result |
|---|---|
| none | with the ad boards |
| `--plain` | made-up signs, no real brands |
| `--realvision FOLDER` | extra wear like `Add RealVision.bat`, into `AssetKit/atlas_local/`; can be combined with `--plain` |

## AI disclosure

The scripts that build the houses in `Assets/`, and the texts here, were written with AI, using the agentic AI workflow that I also use for my clients as a professional developer. Some of the pictures
used for the textures were made with an image generator. The newer textures and the two corner houses were made with Meshy. The older houses in `Originals/` were made with Meshy, an AI 3D generator, and Blender. The scripts have been through a security review, also done with AI tools: see [SECURITY.md](SECURITY.md).

## Licensing

| Part | Terms | You may share or reuse it? |
|---|---|---|
| Models, textures, pictures by archondigital | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Yes, with credit: "Eskinita Slum Assets by archondigital" and a link here |
| Scripts: `AssetKit/*.py`, `AssetKit/realvision/`, `Add RealVision.bat` | GPL-3.0 | Yes, under the same licence |
| **Advertisements** (GCash, Maya, and the Globe, Smart, TNT, TM, Sun and DITO logos) | Belong to their owners. **No licence is given** | Not from us: ask the owners, or build with `--plain` |
| RealVision Decals (optional, not included) | CC0 according to its author, who also lists Google street and aerial imagery among the sources | Get it from its own page. Because of those sources, we do not pass on anything made from it |

**About the ads.** Sari-sari stores in the Philippines are covered in these boards, so they are here as street scenery. They are
promotional artwork that the brands give to stores for display. The names, logos and pictures still belong to their owners. This project is free, is not
made for or paid by any of these companies, and none of them has endorsed it. The ads are in `AssetKit/ads/`, on part of the shared texture in `Assets/ESKAtlas/`, and on
`Originals/PHtinda3flr03`. If you own one and want it removed, open an issue and it will be taken out.

**Reusing the houses in your own mod?** The CC BY licence does not cover the ads. Use `--plain` if you want to be sure that everything you ship is
licensed to you.

**Other signs** (store names, "Bawal umihi dito") are made up. Some of the pictures in `AssetKit/source/` were made with an image generator. The QR code on the
stores is a mock: it opens nothing.

If you like the houses: [buymeacoffee.com/archondigital](https://buymeacoffee.com/archondigital).
