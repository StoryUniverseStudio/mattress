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

Then append one of these objects from the file you need:

| Object | Size | Cover |
|---|---|---|
| Mattress | 203 × 91 × 18 cm (80 × 36 × 7 in) | Blue nylon, some use |
| New mattress | The same | Blue nylon, clean and flat |
| Worn mattress | The same | Blue nylon, creased, with a deeper dip |
| Full mattress | 191 × 135 × 20 cm | Navy nylon |
| Vinyl mattress | 191 × 97 × 15 cm | Blue vinyl |

| File | For | Faces in each mattress |
|---|---|---|
| `<object> - Hero.blend` | Close-ups | About 197,000 to 269,000 |
| `Mattress - Standard.blend` | Normal shots | About 17,000 to 23,000 |
| `Mattress - Background.blend` | Filling a scene | About 1,100 to 1,250 |
| `Mattress.blend` | Changing it | Adjustable |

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

## Rebuilding it

`python3 asset-format/asset_tool.py fetch mattress --build` gets everything needed. Then, from this folder, run:

```
blender -b --factory-startup --python-exit-code 1 -P source/build.py
```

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

- **1.0.1:** now lists Powder coat 1.1.0. The Blender files are the same
- **1.0.0:** first version
