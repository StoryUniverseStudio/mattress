# Mattress: notes for AI agents

One adjustable mattress, with five presets. `README.md` explains it to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Mattress.blend` | One adjustable object |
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

- **Origin:** the middle of the underside. The length runs along X.
- **UVs:** `UVMap`, in metres. The side cover is one strip, joined at one back corner.
- **Attributes:** `wear` and `cavity`, on points, 0 to 1.

## Known traps

- **It doesn't follow a bed.** Set its height yourself. Dorm bed's notes give the height of its springs.
- **The underside is flat** and doesn't sag into springs or slats.
- **Bulging sides make it a few millimetres bigger** than Length and Width.
- **Standard and Hero have creases. Background doesn't.**

## Change it

The script is `mattress/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Render a corner, a long side and the whole top in low light, at all three detail levels.
