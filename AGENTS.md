# Mattress: notes for AI agents

One adjustable mattress, with five ready-made versions. `README.md` explains it to people. This file covers what you need to use or change it.

## Files

| File | What it is |
|---|---|
| `Mattress.blend` | One adjustable object |
| `<object> - Hero.blend` | One mattress each, as a plain mesh |
| `Mattress - Standard.blend`, `- Background.blend` | All five, as plain meshes |
| `source/mattress.py` | The node group. **This is the master** |
| `source/build.py` | The ready-made list, and rebuilds every `.blend` here |
| `asset.json` | The version, and which other repositories this needs, at the exact versions used. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Mattress.blend", link=False) as (src, dst):
    dst.objects = ["Mattress"]
mattress = dst.objects[0]
bpy.context.scene.collection.objects.link(mattress)

modifier = mattress.modifiers["Mattress"]
ids = {s.name: s.identifier for s in modifier.node_group.interface.items_tree if s.item_type == "SOCKET" and s.in_out == "INPUT"}
getattr(modifier.properties.inputs, ids["Width"]).value = 0.965
getattr(modifier.properties.inputs, ids["Dip"]).value = 0.02
mattress.update_tag()
```

- **Keep the folders** listed under `open` in `asset.json` beside this one, or it has no materials.
- Units are metres.

## What to rely on

- **Ready-made objects:** `Mattress`, `New mattress`, `Worn mattress`, `Full mattress`, `Vinyl mattress`.
- **Origin:** the middle of the underside. The length runs along X.
- **UVs:** `UVMap`, in metres. The side cover is one strip, joined at one back corner.
- **Attributes:** `wear` and `cavity`, on points, 0 to 1.

## Known traps

- **Objects in the shared files sit in a row,** so set the location after appending.
- **It doesn't follow a bed.** Set its height yourself. Dorm bed's notes give the height of its springs.
- **The underside is flat** and doesn't sag into springs or slats.
- **Bulging sides make it a few millimetres bigger** than Length and Width.
- **Standard and Hero have creases. Background doesn't.**

## Change it

1. Edit `source/mattress.py`, or `READY_MADE` in `source/build.py`. New settings go last.
2. Get every repository it needs with `asset_tool.py fetch mattress --build`.
3. Run `blender -b --factory-startup --python-exit-code 1 -P source/build.py`. It stops if any surface has gaps.
4. Render a corner, a long side and the whole top in low light.
5. Keep object names, setting names and origins the same, because other scenes depend on them. If one has to change, make it a new major version.

## Rules for changes

- Keep everything CC0. Only add textures or models that are CC0 themselves, and link each one in the readme.
- Say in the readme that AI was used, and name the model.
- Don't put personal details, private project names or folder paths in any file. Blender writes your folder path into every `.blend` it saves, so search the uncompressed file for it before committing.
- Keep each file under 100 MB, which is GitHub's limit.
- Add a line to **Versions** in the readme, change `version` in `asset.json`, and tag the release to match.
- Keep the rest of `asset.json` true. After a rebuild, set each dependency to the version you built with. If you add or remove a texture, change `sources`.
