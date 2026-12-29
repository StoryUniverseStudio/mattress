"""Rebuilds every .blend file in this repository.

Run from the repository folder:
    blender -b --factory-startup --python-exit-code 1 -P source/build.py

It needs these repositories in folders beside this one: coated-fabric and powder-coat.
Change the shape in mattress.py, or the ready-made ones in READY_MADE below. Don't edit the .blend files by hand.
"""
import bmesh, bpy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('OUT', os.path.dirname(HERE)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import mattress as model
NAME = 'Mattress'; BESIDE = os.path.dirname(os.path.dirname(HERE)); TWIN = dict(Length=1.905, Width=.965); FULL = dict(Length=1.905, Width=1.346)
READY_MADE = {   # name: cover, settings. The usual size is a twin XL, 80 by 36 inches
    'Mattress': ('Blue coated nylon', dict()),
    'New mattress': ('Blue coated nylon', dict(Dip=0., Creases=.15, Puckers=.4, Edge_wear=.05, Dirt=.05, Springs_show=.1, Seed=2)),
    'Worn mattress': ('Blue coated nylon', dict(Dip=.028, Creases=.85, Puckers=.8, Edge_wear=.8, Dirt=.8, Springs_show=.45, Seed=3)),
    'Full mattress': ('Navy coated nylon', dict(**FULL, Height=.200, Seed=4)),
    'Vinyl mattress': ('Blue vinyl', dict(**TWIN, Height=.150, Fullness=.007, Seed=5))}
COVERS = sorted({c for c, _ in READY_MADE.values()}); VENT = 'Black powder coat'


def load(path, names):   # linked, so there is one copy of each material
    path = os.path.join(BESIDE, path + '.blend')
    if not os.path.exists(path): sys.exit(f'Missing {os.path.basename(path)}. Get it with asset_tool.py fetch, from the asset-format repository.')
    with bpy.data.libraries.load(path, link=True) as (src, dst):
        lost = set(names) - set(src.materials)
        if lost: sys.exit(f'{os.path.basename(path)} has no {sorted(lost)}')
        dst.materials = list(names)
    return dict(zip(names, dst.materials))


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.unit_settings.system = 'METRIC'
    return s, load('coated-fabric/Coated fabric', COVERS) | load('powder-coat/Powder coat', [VENT])


def make(s, g, m, name, level): cover, k = READY_MADE[name]; return model.new(name, g, s.collection, Detail=level, Top_cover=m[cover], Side_cover=m[cover], Piping=m[cover], Vent=m[VENT], **k)


def bake(o):   # swaps the modifier for the mesh it makes
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.name = o.name
    bm = bmesh.new(); bm.from_mesh(me); gaps = sum(len(e.link_faces) != 2 for e in bm.edges); vol = bm.calc_volume(signed=True); bm.free()
    if gaps or vol <= 0: sys.exit(f'{o.name} is not a closed surface: {gaps} gaps')
    if any(not me.materials[f.material_index] for f in me.polygons): sys.exit(f'{o.name} has faces with no material')
    keep = [x for x in me.materials if x]; to = []; at = 0
    for x in me.materials: to.append(at if x else 0); at += bool(x)
    idx = [to[f.material_index] for f in me.polygons]; me.materials.clear(); [me.materials.append(x) for x in keep]; me.polygons.foreach_set('material_index', idx)
    o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old); me.name = o.name; me.uv_layers.active = me.uv_layers['UVMap']; return [x.name for x in keep]


def save(name): bpy.data.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name + '.blend'), compress=True, relative_remap=True)


wanted = os.environ.get('LEVELS', 'Master Hero Standard Background').split()
if 'Master' in wanted: s, m = fresh(); g = model.build(); g.asset_mark(); o = make(s, g, m, NAME, 'Standard'); o.asset_mark(); save(NAME)
for level, names, file in [('Hero', [n], f'{n} - Hero') for n in READY_MADE] + [(v, list(READY_MADE), f'{NAME} - {v}') for v in ('Standard', 'Background')]:
    if level not in wanted or (level == 'Hero' and os.environ.get('ONLY', names[0]) != names[0]): continue
    s, m = fresh(); g = model.build(); y = 0.
    for n in names: o = make(s, g, m, n, level); slots = bake(o); o.location.y = y; y += 1.5; o.asset_mark(); print('MADE', level, n, len(o.data.polygons), [round(v * 1000) for v in o.dimensions], slots)
    bpy.data.node_groups.remove(g); save(file)
