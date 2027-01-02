# Mattress

An adjustable mattress for Blender with a wipe-clean cover, piped edges and air vents, as found in dorms and hostels.

![New, worn, full-size and vinyl mattresses](images/preview.jpg)

- **Any size:** from a cot to a double, without stretching the fabric
- **New or well used:** creases, gathered seams, a dip in the middle, and dirt
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

The materials come from other repositories, so those folders have to sit beside this one. This gets everything, at the right versions:

```
git clone https://github.com/StoryUniverseStudio/asset-format
git clone https://github.com/StoryUniverseStudio/mattress
python3 asset-format/asset_tool.py fetch mattress
```

These are the common ones:

| Object | Size | Cover |
|---|---|---|
| Mattress | 203 × 91 × 18 cm (80 × 36 × 7 in) | Blue nylon, some use |
| New mattress | The same | Blue nylon, clean and flat |
| Worn mattress | The same | Blue nylon, creased, with a deeper dip |
| Full mattress | 191 × 135 × 20 cm | Navy nylon |
| Vinyl mattress | 191 × 97 × 15 cm | Blue vinyl |

| Level | For | Faces in each mattress |
|---|---|---|
| Hero | Close-ups | About 197,000 to 269,000 |
| Standard | Normal shots | About 17,000 to 23,000 |
| Background | Filling a scene | About 1,100 to 1,250 |

All five are settings of the one mattress in `Mattress.blend`, listed under `presets` in [asset.json](asset.json). To make one into a finished shape, get [Asset format](https://github.com/StoryUniverseStudio/asset-format) and run:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "mattress:Hero"
```

The first three fit [Dorm bed](https://github.com/StoryUniverseStudio/dorm-bed). Made and tested in Blender 5.3. Older versions haven't been tested.

![Creases in a worn mattress](images/worn.jpg)

## Changing it

Open `Mattress.blend`, select it and change the settings in its **Mattress** modifier:

| Setting | What it does |
|---|---|
| Length, Width, Height | The size, up to 4 × 3 × 0.6 m |
| Corner radius | Seen from above |
| Fullness | How far the top swells above its seam |
| Piping width | The cord round the top and bottom edges |
| Puckers | Little gathers along the seams |
| Creases | Loose folds in the cover |
| Vents, Vent width | Air holes along each long side |
| Seed | A different one for each number |
| Dip | How far the middle has sunk |
| Springs show | Faint rows of coils under the cover |
| Edge wear, Dirt | Rubbed edges, and dust along the seams |
| Top cover, Side cover, Piping, Vent | The materials |
| Detail | Hero, Standard or Background |

On a very thin mattress, the dip and piping are limited to fit.

![Close-up of vinyl, piping and a vent](images/close-up.jpg)

## Where the design comes from

The main size is the one US universities commonly use. The piping, vents and colours are typical of wipe-clean mattresses. The details are estimates, and it isn't a copy of any maker's mattress.

## What it's made from

| Part | Repository |
|---|---|
| Cover and piping | [Coated fabric](https://github.com/StoryUniverseStudio/coated-fabric) |
| Vents | [Powder coat](https://github.com/StoryUniverseStudio/powder-coat) |

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None. Nothing here uses any image files.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.1.1:** now lists Coated fabric 1.2.0. The Blender files are the same
- **1.1.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.0.1:** now lists Powder coat 1.1.0. The Blender files are the same
- **1.0.0:** first version
