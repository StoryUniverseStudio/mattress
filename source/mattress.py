"""Builds the Mattress node group: a sprung or foam mattress with a tight cover, piped edges and air vents. Imported by build.py."""
import bpy, math

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi, self.made = g, 0, None, {}; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.name = f'{self.n}'; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = int(v) if s.type == 'INT' else v
        else: self.L(v, s)
    def m(self, op, *a):
        if all(isinstance(v, (int, float)) for v in a) and op in ('ADD', 'MULTIPLY', 'SUBTRACT', 'DIVIDE'): return {'ADD': lambda x, y: x + y, 'MULTIPLY': lambda x, y: x * y, 'SUBTRACT': lambda x, y: x - y, 'DIVIDE': lambda x, y: x / y}[op](*a)
        return self.once(('m', op, *a), lambda: self.fill(self.N('ShaderNodeMath', operation=op), a))
    def once(self, key, make):   # the same sum is only worked out once
        key = tuple(v.as_pointer() if hasattr(v, 'as_pointer') else v for v in key)
        if key not in self.made: self.made[key] = make()
        return self.made[key]
    def fill(self, n, a): [self.put(v, n.inputs[i]) for i, v in enumerate(a)]; return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        return self.once(('xyz', a, b, c), lambda: self.fill(self.N('ShaderNodeCombineXYZ'), (a, b, c)))
    def sep(self, v): return self.once(('sep', v), lambda: self.fill(self.N('ShaderNodeSeparateXYZ'), (v,)).node.outputs[:3])
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])
    def curve(self, v, vals):   # a smooth line through evenly spaced values, as v goes from 0 to 1
        return self.once(('curve', v, *vals), lambda: self.curve_(v, vals))
    def curve_(self, v, vals):
        n = self.N('ShaderNodeFloatCurve'); c = n.mapping; c.use_clip = False; p = c.curves[0].points; k = len(vals) - 1
        p[0].location = (0., vals[0]); p[1].location = (1., vals[-1])
        for i in range(1, k): p.new(i / k, vals[i])
        for q in p: q.handle_type = 'AUTO'
        c.update(); self.L(self.cl(v), n.inputs['Value']); return n.outputs[0]
    def vm(self, op, a, b=None, scale=None):
        n = self.N('ShaderNodeVectorMath', operation=op); self.put(a, n.inputs[0]); self.put(b, n.inputs[1]) if b is not None else None; self.put(scale, n.inputs['Scale']) if scale is not None else None
        return n.outputs['Value'] if op in ('LENGTH', 'DOT_PRODUCT', 'DISTANCE') else n.outputs[0]
    def hold(self, geo, **vals):   # like keep, for vectors
        c = self.N('GeometryNodeCaptureAttribute'); [c.capture_items.new('VECTOR', k) for k in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[k]) for k, v in vals.items()]; return c.outputs[0], c.outputs
    def index(self): return self.once(('GeometryNodeInputIndex',), lambda: self.N('GeometryNodeInputIndex').outputs[0])
    def here(self): return self.once(('GeometryNodeInputPosition',), lambda: self.N('GeometryNodeInputPosition').outputs[0])
    def normal(self): return self.once(('GeometryNodeInputNormal',), lambda: self.N('GeometryNodeInputNormal').outputs[0])
    def flip(self, geo): n = self.N('GeometryNodeFlipFaces'); self.L(geo, n.inputs[0]); return n.outputs[0]
    def on_surface(self, geo, uv, value, at):   # the value of a surface at a place on its map
        n = self.N('GeometryNodeSampleUVSurface', data_type='FLOAT_VECTOR'); self.L(geo, n.inputs['Mesh']); self.L(value, n.inputs['Value']); self.L(uv, n.inputs['UV Map'] if 'UV Map' in n.inputs else n.inputs['Source UV Map']); self.L(at, n.inputs['Sample UV']); return n.outputs[0]



def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def swap(q, f, a, b):
    n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(f, n.inputs[0]); q.L(a, n.inputs[1]) if a else None; q.L(b, n.inputs[2]) if b else None; return n.outputs[0]


def join(q, *geo):
    j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]


def build():
    g, I, S = group('Mattress')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', 2.032, .3, 4., 'DISTANCE', 'Along X'); S(p, 'Width', 'Float', .914, .2, 3., 'DISTANCE'); S(p, 'Height', 'Float', .178, .03, .6, 'DISTANCE'); S(p, 'Corner radius', 'Float', .045, .010, .3, 'DISTANCE', 'Seen from above')
    p = I.new_panel('Cover'); S(p, 'Fullness', 'Float', .010, 0., .05, 'DISTANCE', 'How far the top swells above its seam'); S(p, 'Piping width', 'Float', .008, .001, .03, 'DISTANCE', 'The cord round the top and bottom edges'); S(p, 'Puckers', 'Float', .5, 0., 1., 'FACTOR', 'Little gathers along the seams'); S(p, 'Creases', 'Float', .4, 0., 1., 'FACTOR', 'Loose folds in the cover'); S(p, 'Vents', 'Int', 4, 0, 20, tip='Air holes along each long side'); S(p, 'Vent width', 'Float', .014, .004, .05, 'DISTANCE')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000); S(p, 'Dip', 'Float', .012, 0., .12, 'DISTANCE', 'How far the middle has sunk from being slept on'); S(p, 'Springs show', 'Float', .2, 0., 1., 'FACTOR', 'Faint rows of coils under the cover'); S(p, 'Edge wear', 'Float', .35, 0., 1., 'FACTOR'); S(p, 'Dirt', 'Float', .3, 0., 1., 'FACTOR', 'Dust along the seams')
    p = I.new_panel('Materials'); S(p, 'Top cover', 'Material'); S(p, 'Side cover', 'Material'); S(p, 'Piping', 'Material'); S(p, 'Vent', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi = q.gi; add, mul, sub, div, sw = q.add, q.mul, q.sub, q.div, q.sw; lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); menu.default_value = 'Hero'; pi = math.pi; cos, sin = (lambda v: q.m('COSINE', v)), (lambda v: q.m('SINE', v)); fine = lambda *v: q.pick(lvl, *v); hero, mid = fine(1., 0., 0.), fine(1., 1., 0.)
    H = gi['Height']; pipe = q.mn(gi['Piping width'], mul(H, .25)); sunk = q.mn(gi['Dip'], mul(H, .45)); pr = mul(pipe, .5); hx, hy = sub(mul(gi['Length'], .5), pr), sub(mul(gi['Width'], .5), pr); full = q.mn(gi['Fullness'], mul(H, .3)); low = mul(pr, 1.5); high = sub(H, full); R = q.mn(gi['Corner radius'], mul(q.mn(hx, hy), .9))
    # start from a box with its points packed towards the edges
    step = fine(.0055, .020, .12); many = lambda size, least: q.mx(q.m('ROUND', div(size, step)), least); cube = q.N('GeometryNodeMeshCube'); cube.inputs['Size'].default_value = (2., 2., 2.); [q.L(v, cube.inputs[n]) for n, v in (('Vertices X', many(gi['Length'], 8.)), ('Vertices Y', many(gi['Width'], 6.)), ('Vertices Z', many(mul(H, 1.3), 3.)))]
    ux, uy, uz = q.sep(q.here()); fc = q.N('GeometryNodeCaptureAttribute', domain='FACE'); fc.capture_items.new('VECTOR', 'side'); q.L(cube.outputs[0], fc.inputs[0]); q.L(q.normal(), fc.inputs['side']); pack = lambda u, k: div(sin(mul(u, k)), math.sin(k)); geo, C = q.keep(fc.outputs[0], dict(x=mul(pack(ux, 1.25), hx), y=mul(pack(uy, 1.25), hy), z=uz)); side = q.sep(fc.outputs['side'])
    x, y, z = C['x'], C['y'], C['z']; sx, sy = q.m('SIGN', x), q.m('SIGN', y); dx, dy = q.mx(sub(q.ab(x), sub(hx, R)), 0.), q.mx(sub(q.ab(y), sub(hy, R)), 0.); far = q.m('SQRT', add(mul(dx, dx), mul(dy, dy), 1e-12)); pull = div(q.mx(dx, dy), far); ox, oy = mul(dx, pull), mul(dy, pull)
    px, py = mul(sx, add(q.mn(q.ab(x), sub(hx, R)), ox)), mul(sy, add(q.mn(q.ab(y), sub(hy, R)), oy)); corner = mul(q.gt(dx, 0.), q.gt(dy, 0.)); e = q.mx(sw(corner, q.mn(sub(hx, q.ab(px)), sub(hy, q.ab(py))), sub(R, q.m('SQRT', add(mul(ox, ox), mul(oy, oy), 1e-12)))), 0.)   # e is the distance in from the seam
    nx, ny = div(mul(sx, ox), q.mx(q.m('SQRT', add(mul(ox, ox), mul(oy, oy))), 1e-6)), div(mul(sy, oy), q.mx(q.m('SQRT', add(mul(ox, ox), mul(oy, oy))), 1e-6)); endish = q.gt(q.ab(side[0]), .5); nx = sw(corner, mul(sx, q.gt(sub(q.ab(x), hx), -1e-5)), nx); ny = sw(corner, mul(sy, q.gt(sub(q.ab(y), hy), -1e-5)), ny)   # straight out from the side
    def wander(a, b, o): return mul(q.noise((a, b, 0.), 5., 1., o), .0016, mid)   # the whole edge is never quite straight
    def dip(a, b): u, v = div(a, mul(hx, .62)), div(b, mul(hy, .62)); return mul(sunk, q.gauss(q.m('POWER', q.mx(q.ab(u), 1e-5), 1.5)), q.gauss(q.m('POWER', q.mx(q.ab(v), 1e-5), 1.5)))
    top, bottom = q.gt(z, .9999), q.lt(z, -.9999); wall = sub(1., q.mx(top, bottom)); rise = lambda s: sub(1., q.m('EXPONENT', mul(s, -1.)))
    # gathers run in from the seam. They follow whichever edge is nearest
    nearx = q.cl(add(.5, mul(sub(sub(hy, q.ab(py)), sub(hx, q.ab(px))), 14.))); g1, g2 = q.noise((px, py, z), (52., 5., .5), 2., 3.), q.noise((px, py, z), (5., 52., .5), 2., 7.); gath = sw(nearx, g1, g2); amp = mul(q.cl(add(.4, mul(q.noise((px, py, 0.), 4., 1., 11.), .8)), .05, 1.3), gi['Puckers'], mid)
    puck = mul(gath, amp, .0052, q.m('EXPONENT', div(e, -.032)), rise(div(e, .004)))
    warp = add(px, mul(q.noise((px, py, 0.), 3., 1., 21.), .10)); fold = lambda f, o, pw: q.m('POWER', q.mx(sub(1., mul(q.ab(q.noise((warp, py, 0.), f, 1., o)), 2.2)), 0.), pw); slack = mul(add(mul(fold((7., 2.2, 1.), 31., 6.), .0062), mul(fold((3., 9., 1.), 37., 7.), .0048)), q.cl(add(.35, mul(q.noise((px, py, 0.), 2.3, 1., 41.), .9))), gi['Creases'], mid, rise(div(e, .05)))
    coil = mul(cos(mul(px, 2 * pi / .075)), cos(mul(py, 2 * pi / .075)), .0006, gi['Springs show'], mid, rise(div(e, .06)))
    ztop = add(high, wander(px, py, 51.), mul(full, rise(div(e, .030))), puck, slack, coil, mul(dip(px, py), -1.)); zbot = mul(low, sub(1., rise(div(e, .012)))); f = mul(add(z, 1.), .5); t = f; lo, hi = low, add(high, wander(px, py, 51.), mul(dip(px, py), -1.)); zside = add(lo, mul(t, sub(hi, lo)))
    s1, s2 = q.noise((px, py, z), (46., 46., .35), 2., 13.), q.noise((px, py, z), (13., 13., .55), 1., 17.); rim = mul(sub(1., mul(z, z)), 1.); near = q.pw(q.ab(z), 3.); out = mul(wall, rim, add(mul(q.mn(H, .3), .035), mul(s1, amp, .0050, add(.35, near)), mul(q.pw(q.mx(sub(1., mul(q.ab(s2), 2.)), 0.), 4.), .0036, gi['Creases'], mid)))
    edgew = add(mul(q.noise((px, py, 0.), 6., 1., 61.), .0010, mid)); pos = q.xyz(add(px, mul(nx, add(out, mul(edgew, sub(1., rise(div(e, .02))))))), add(py, mul(ny, add(out, mul(edgew, sub(1., rise(div(e, .02))))))), sw(top, sw(bottom, zside, zbot), ztop))
    seam = sw(wall, q.m('EXPONENT', div(e, -.006)), q.m('EXPONENT', div(mul(sub(1., q.ab(z)), H, .5), -.006))); nap = q.cl(add(.6, mul(q.noise((px, py, z), 30., 2., 71.), .6))); rubbed = mul(add(mul(top, div(dip(px, py), q.mx(sunk, 1e-5)), .45), mul(q.m('EXPONENT', div(e, -.02)), sub(1., bottom), .5)), nap)
    geo, D = q.keep(geo, dict(px=px, py=py, pz=zside, seam=seam, rub=rubbed)); geo = q.move(geo, pos); flat = q.gt(q.ab(side[2]), .5); cx, cy = sub(hx, mul(R, .293)), sub(hy, mul(R, .293)); u = sw(flat, sw(endish, sw(q.gt(side[1], 0.), D['px'], add(cx, mul(cy, 2.), sub(cx, D['px']))), sw(q.gt(side[0], 0.), sub(mul(add(cx, cy, D['py']), -1.), 0.), add(cx, cy, D['py']))), D['px'])   # the side cover is one strip, joined at one back corner
    v = sw(flat, D['pz'], D['py'])
    geo = q.store(geo, 'UVMap', q.xyz(add(u, q.rnd(81, 0., 3.), mul(flat, 4.)), add(v, q.rnd(82, 0., 3.)), 0.), 'FLOAT2', 'CORNER'); geo = q.store(geo, 'wear', q.cl(mul(D['rub'], gi['Edge wear'], 1.4))); geo = q.store(geo, 'cavity', q.cl(mul(D['seam'], gi['Dirt'], 1.3, nap))); body = q.paint(q.paint(geo, 'Side cover'), 'Top cover', q.gt(side[2], .5))

    def cord(z0, sinks):   # a cord sewn round an edge
        quad = q.N('GeometryNodeCurvePrimitiveQuadrilateral'); q.L(mul(add(hx, mul(pr, .35)), 2.), quad.inputs[0]); q.L(mul(add(hy, mul(pr, .35)), 2.), quad.inputs[1]); fil = q.N('GeometryNodeFilletCurve'); fil.inputs['Limit Radius'].default_value = True; q.L(quad.outputs[0], fil.inputs[0]); q.L(add(R, mul(pr, .35)), fil.inputs['Radius'])
        for s in fil.inputs:
            if s.name == 'Mode': s.default_value = 'Poly'
            if s.name == 'Count': s.default_value = 12
        ln = q.N('GeometryNodeCurveLength'); q.L(fil.outputs[0], ln.inputs[0]); long = ln.outputs[0]; rows, cols = q.mx(q.m('ROUND', div(long, fine(.004, .016, .10))), 16.), fine(14., 7., 4.); gr = q.N('GeometryNodeMeshGrid'); gr.inputs[0].default_value = gr.inputs[1].default_value = 1.; q.L(add(rows, 1.), gr.inputs[2]); q.L(add(cols, 1.), gr.inputs[3])
        a, b, _ = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); i, j = q.m('ROUND', mul(add(a, .5), rows)), q.m('ROUND', mul(add(b, .5), cols)); sc = q.N('GeometryNodeSampleCurve', mode='FACTOR', data_type='FLOAT', use_all_curves=False); q.L(fil.outputs[0], sc.inputs[0]); q.L(div(q.m('MODULO', i, rows), rows), sc.inputs['Factor']); cx, cy, _ = q.sep(sc.outputs['Position']); tx, ty, _ = q.sep(sc.outputs['Tangent']); ph = mul(div(q.m('MODULO', j, cols), cols), 2 * pi)
        fat = mul(pr, add(1., mul(q.noise((cx, cy, z0 if isinstance(z0, float) else 0.), 60., 2., 91.), .10, mid))); push = mul(q.noise((cx, cy, 0.), 6., 1., 61.), .0010, mid); lift = sub(wander(cx, cy, 51.), dip(cx, cy)) if sinks else 0.; ring = mul(fat, cos(ph)); at = q.xyz(add(cx, mul(ty, add(ring, push))), add(cy, mul(tx, -1., add(ring, push))), add(z0, lift, mul(fat, sin(ph))))
        m, K = q.keep(gr.outputs[0], dict(u=mul(div(i, rows), long), v=mul(div(j, cols), pi, pipe), o=cos(ph), n=q.noise((cx, cy, 0.), 30., 2., 95.))); m = q.move(m, at); m = q.store(m, 'UVMap', q.xyz(add(K['u'], q.rnd(83, 0., 3.)), add(K['v'], q.rnd(84, 0., 3.)), 0.), 'FLOAT2', 'CORNER'); m = q.store(m, 'wear', q.cl(mul(q.mx(K['o'], 0.), gi['Edge wear'], add(.9, mul(K['n'], .7))))); m = q.store(m, 'cavity', q.cl(mul(q.mx(mul(K['o'], -1.), 0.), gi['Dirt'])))
        md = q.N('GeometryNodeMergeByDistance'); md.inputs['Distance'].default_value = 1e-6; q.L(m, md.inputs[0]); return q.paint(md.outputs[0], 'Piping')

    # air vents: a small pressed eyelet with a dark middle, set on the surface of each long side
    n = gi['Vents']; line = q.N('GeometryNodeMeshLine'); q.L(q.mx(mul(n, 2.), 1.), line.inputs['Count']); k = q.index(); pair, s = q.m('FLOOR', div(k, 2.)), sub(mul(q.m('MODULO', k, 2.), 2.), 1.); vx = mul(hx, 1.7, sub(div(add(pair, .5), q.mx(n, 1.)), .5)); vz = mul(add(low, high), .5); start = q.xyz(vx, mul(s, gi['Width']), vz); ray = q.N('GeometryNodeRaycast', data_type='FLOAT'); q.L(body, ray.inputs[0]); q.L(start, ray.inputs['Source Position']); q.L(q.xyz(0., mul(s, -1.), 0.), ray.inputs['Ray Direction']); ray.inputs['Ray Length'].default_value = 10.
    pts, P = q.hold(line.outputs[0], at=ray.outputs['Hit Position'], way=q.xyz(mul(s, -pi / 2), 0., 0.)); vr = mul(gi['Vent width'], .5); shape = [(0., .07), (.42, .07), (.50, .34), (.62, .46), (.80, .38), (1., .02), (.96, -.30), (0., -.30)]; edge = [0., 0., .5, 1., 1., .4, 0., 0.]; rows, cols = len(shape) - 1, fine(32., 14., 6.)
    gr = q.N('GeometryNodeMeshGrid'); gr.inputs[0].default_value = gr.inputs[1].default_value = 1.; gr.inputs[2].default_value = rows + 1; q.L(add(cols, 1.), gr.inputs[3]); a, b, _ = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); i, j = q.m('ROUND', mul(add(a, .5), rows)), q.m('ROUND', mul(add(b, .5), cols)); ph = mul(div(q.m('MODULO', j, cols), cols), 2 * pi); r, h = mul(vr, q.pick(i, *[c[0] for c in shape])), mul(vr, q.pick(i, *[c[1] for c in shape])); m, K = q.keep(gr.outputs[0], dict(w=q.pick(i, *edge), d=q.lt(i, 1.5), r=r)); m = q.move(m, q.xyz(mul(r, cos(ph)), mul(r, sin(ph)), h)); X, Y, _ = q.sep(q.here()); m = q.store(m, 'UVMap', q.xyz(X, Y, 0.), 'FLOAT2', 'CORNER'); m = q.store(m, 'wear', q.cl(mul(K['w'], gi['Edge wear']))); m = q.store(m, 'cavity', K['d'])
    md = q.N('GeometryNodeMergeByDistance'); md.inputs['Distance'].default_value = 1e-7; q.L(m, md.inputs[0]); ins = q.N('GeometryNodeInstanceOnPoints'); q.L(q.move(pts, P['at']), ins.inputs['Points']); q.L(q.paint(md.outputs[0], 'Vent'), ins.inputs['Instance']); eu = q.N('FunctionNodeEulerToRotation'); q.L(P['way'], eu.inputs[0]); q.L(eu.outputs[0], ins.inputs['Rotation']); rl = q.N('GeometryNodeRealizeInstances'); q.L(ins.outputs[0], rl.inputs[0]); vents = swap(q, q.gt(n, 0.), None, rl.outputs[0])
    q.finish(join(q, body, cord(high, True), cord(low, False), vents), q.gt(mid, -1.), 1.0); return g
