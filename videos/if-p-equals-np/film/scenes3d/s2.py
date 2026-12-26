"""Moscow, 1942, in oils. Four places: the street, the hall, the delivery table, the fire. build(which); pose(which, t) with t from that shot's start."""
from bl import *; from sets import hand_at
import body
g = np.random.default_rng(42); ST = {}
D = {'snow': 2.3, 'hall': 3.0, 'table': 3.4, 'fire': 2.4}
def ease(t, a, b): u = min(1, max(0, (t - a) / (b - a))); return u * u * (3 - 2 * u)
def out(t, a, b, p=3): u = min(1, max(0, (t - a) / (b - a))); return 1 - (1 - u) ** p
RED = (1, .02, .012)


def sheet(name, nu, nv, m, tag, uv=True):
    """A grid whose points are set every frame; it carries its own flat coordinates for the painter, and a picture."""
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1)); k = (j * nu + i).ravel()
    F_ = np.stack([k, k + 1, k + nu + 1, k + nu], 1); o = raw(name, np.c_[u.ravel(), v.ravel(), u.ravel() * 0], F_, m, tag); me = o.data
    a = me.attributes.new('flat', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.c_[u.ravel(), v.ravel(), u.ravel() * 0].astype(np.float32).ravel()); o['flat'] = 1
    li = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.c_[u.ravel(), v.ravel()][li].astype(np.float32).ravel())
    return o, u.ravel(), v.ravel()
def setv(o, P): o.data.vertices.foreach_set('co', np.asarray(P, np.float32).ravel()); o.data.update()
def setflat(o, P): o.data.attributes['flat'].data.foreach_set('vector', np.asarray(P, np.float32).ravel())


def paper(name='paper', emit=0):
    k = N(name); im = k.n('TexImage'); im.image = bpy.data.images.load(HERE + '/tex/page.png'); im.extension = 'REPEAT'
    k.l(im.outputs[0], k.b.inputs['Base Color']); k.b.inputs['Roughness'].default_value = .8; ST[name] = im; return k.m


def lamp(at, power, r=.26, col=WARM):
    x, y, z = at; m = mat('shade', (.03, .05, .045), .4, .4); lathe('Shade', [(.03, .20), (.07, .17), (r * .7, .06), (r, 0), (r - .01, 0), (r * .66, .055), (.05, .16), (0, .17)], m, 'subject', loc=at); tubes('Flex', [([(x, y, z + .18), (x, y, z + 4)], .008)], m, 'set')
    ball('Bulb', (x, y, z + .03), .045, emis('bulb', (1, .66, .30), 30), 'glow'); spot((x, y, z + .0), (x, y, z - 1), power, col, 150, .35, .05)


def man(at, yaw, turn=0, nod=0, reach=(), scale=1.0, who='man'):
    """A worker: jacket, cap, and arms that go somewhere."""
    W = Matrix.Translation((*at, 0)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Scale(.01 * scale, 4); p = body.STAND['head'][0]
    H = W @ Matrix.Translation(Vector(p)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Rotation(math.radians(nod), 4, 'X'); head(H, who=who)
    ck = mat('coat', (.055, .060, .068), .85); npz('Jacket', 'jacket.npz', ck, 'cloth', M=W)
    cap = lathe('Cap', [(0, 13.6), (7, 13.2), (11.8, 11.4), (12.6, 9.2), (10.8, 7.2), (9.8, 5.6), (9.6, 4.6), (0, 4.6)], mat('cap', (.045, .043, .040), .9), 'cloth'); cap.matrix_world = H @ Matrix.Translation((0, 2.2, 0)) @ Matrix.Rotation(math.radians(-9), 4, 'X') @ Matrix.Diagonal((.92, 1.08, 1, 1))
    pk = raw('Peak', [(x, -8 - 6.4 * math.sqrt(max(0, 1 - (x / 9.0) ** 2)) * q, 5.2 - 1.6 * q) for q in (0, 1) for x in np.linspace(-9, 9, 13)], [(i, i + 1, i + 14, i + 13) for i in range(12)], bpy.data.materials['cap'], 'cloth'); pk.matrix_world = H @ Matrix.Translation((0, 1.2, 0))
    skirt = [(12, 72), (17.5, 74), (18.5, 90), (17, 112), (16, 122)]; o = lathe('Skirt', [(0, 40), (17, 40)] + skirt[1:], ck, 'cloth'); o.matrix_world = W @ Matrix.Diagonal((1.05, .72, 1, 1))
    for s, wr in reach:
        sh = W @ Vector((s * 20, 0, 137)); wr = Vector(wr); mid = (sh + wr) / 2 + Vector((0, 0, -.13)) + (W.to_3x3() @ Vector((s * 9, 3, 0))); q = [sh, sh.lerp(mid, .5) + Vector((0, 0, -.01)), mid, mid.lerp(wr, .5), wr]
        tubes('Sleeve', [(q, [.085, .078, .070, .060, .054])], ck, 'cloth', 20)
        d = (wr - mid).normalized(); R = d.to_track_quat('X', 'Z').to_matrix().to_4x4(); hand_at('grip', Matrix.Translation(wr + d * .02) @ R, mirror=s > 0, ring_=False)
    return W, H


# ---- the street
def snow_():
    wall = mat('brick', (.16, .085, .070), .9, bump=.4, bscale=3); st = mat('stone', (.13, .12, .125), .9); sn = mat('snow', (.62, .68, .80), .9, bump=.5, bscale=1.2)
    n = 120; xs, ys = np.meshgrid(np.linspace(-45, 45, n), np.linspace(-32, 22, n)); z = .55 * np.exp(-((ys - .2) / 1.4) ** 2) + .12 * np.sin(xs * .7 + ys * .4) + .10 * np.sin(ys * 1.3 - xs * .2) - .30 * np.exp(-((xs + ys * .16 - .6) / 1.3) ** 2) * (ys < -1)
    k = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None]).ravel(); raw('Ground', np.c_[xs.ravel(), ys.ravel(), z.ravel()], np.stack([k, k + 1, k + n + 1, k + n], 1), sn, 'ground', 'along:x')
    box('Works', (0, 7, 8), (54, 12, 16), wall, 'wall', flow='along:x'); box('Cornice', (0, .7, 16.1), (55, 1.0, .7), st, 'set'); box('Snow top', (0, .7, 16.6), (55, 1.2, .35), sn, 'set')
    lit = emis('lit', (1.0, .40, .08), .95); dim = emis('dim', (.80, .28, .06), .22); off = mat('off', (.015, .025, .04), .15); fr = mat('frame', (.02, .02, .025), .6)
    for f, z0 in enumerate((2.2, 7.0, 11.6)):
        for i in range(-8, 9):
            m = lit if (f == 0 and i in (-1, 0, 1, 2)) else dim if g.random() < (.28 if f else .4) else off; x = i * 3.0; h = 3.4 if f < 2 else 2.9
            box('Pane', (x, .98, z0 + h / 2), (1.9, .06, h), m, 'pane'); box('Sill', (x, .82, z0 - .1), (2.2, .4, .18), sn, 'set')
            for a in (-.32, .32): box('Bar', (x + a, .92, z0 + h / 2), (.07, .06, h), fr, 'bar')
            for a in np.linspace(.0, 1, 5)[1:-1]: box('Bar', (x, .92, z0 + h * a), (1.9, .06, .07), fr, 'bar')
            if f == 0 and i in (-1, 0, 1, 2): area((x, .7, 3.8), (x, -5, .0), (1.8, 3.2), 260, (1, .50, .18))
    for x, h in ((-15, 31), (12, 27)): lathe('Chimney', [(1.5, 0), (1.05, h), (1.25, h), (1.25, h + .7), (0, h + .7)], wall, 'set', loc=(x, 9, 0), flow='along:z')
    # a line of people going in to work
    for i, (x, y) in enumerate([(-8.6, -15.6), (-7.3, -14.6), (-5.9, -16.2), (-4.6, -14.9), (-3.5, -16.4), (-1.9, -14.4), (3.6, -11.5)]):
        n0 = set(bpy.data.objects.keys()); man((x, y), 90 if i < 6 else -90, 0, 24, who='src' if i % 2 else 'man', scale=1.0 + .03 * (i % 3)); R = bpy.data.objects.new('walker', None); link(R); new = [bpy.data.objects[k] for k in set(bpy.data.objects.keys()) - n0 if k != R.name]
        for o in new: m = o.matrix_world.copy(); o.parent = R; o.matrix_world = m
        ST.setdefault('p', []).append((R, x, i, y))
    ball('Red lamp', (3.0 * 1.5, .55, 6.2), .10, emis('red', RED, 1.7), 'red'); point((4.5, .1, 6.2), 70, RED, .05); box('Bracket', (4.5, .8, 6.2), (.06, .5, .06), fr, 'bar')
    area((-30, -30, 40), (0, 0, 0), 30, 5200, (.28, .42, .78)); bpy.context.scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.012, .022, .050, 1)
    ST['cam'] = camera((-9, -26, 2.2), (0, 0, 6), 28)
def snow_pose(t):
    e = (t / 2.3) ** 1.9; at = Vector((-7.5 + 9.0 * e, -27 + 23.0 * e, 1.5 + 2.2 * e)); aim(ST['cam'], at, Vector((-.5 + 2.0 * e, 1, 7.6 - 3.9 * e)), roll=-5 + 5 * e)
    for o, x, i, y in ST['p']: o.location.x = .62 * t * (1 if i < 6 else -1); X = x + o.location.x; o.location.z = -.42 + .12 * math.sin(X * .7 + y * .4) + .10 * math.sin(y * 1.3 - X * .2) - .30 * math.exp(-((X + y * .16 - .6) / 1.3) ** 2) + .04 * abs(math.sin(t * 5.5 + i))


# ---- the hall
def fillet(P, r=.16, n=8):
    P = [np.array(p, float) for p in P]; o = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b); k = min(r, .45 * np.linalg.norm(a - b), .45 * np.linalg.norm(c - b))
        for s in np.linspace(0, 1, n): o.append((1 - s) ** 2 * (b + u * k) + 2 * s * (1 - s) * b + s * s * (b + v * k))
    return np.array(o + [P[-1]])
def cyl(n, y, z, r, m, w=2.0, tag='metal'):
    o = lathe(n, [(0, -w / 2), (r * .9, -w / 2), (r, -w / 2 + .02), (r, w / 2 - .02), (r * .9, w / 2), (0, w / 2)], m, tag, 56, flow='around:z'); o.matrix_world = Matrix.Translation((0, y, z)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'); return o
def gear(x, y, z, r, n, m, sp):
    a = np.arange(n * 4) * 2 * np.pi / (n * 4); rr = np.where((np.arange(n * 4) % 4) < 2, r, r * .90); V_, F_ = [], []; K = n * 4
    for dx in (-.045, .045): V_ += [(dx, q * math.cos(b), q * math.sin(b)) for q, b in zip(rr, a)]
    for dx in (-.045, .045): V_ += [(dx, r * .74 * math.cos(b), r * .74 * math.sin(b)) for b in a]
    for i in range(K): j = (i + 1) % K; F_ += [(i, j, K + j, K + i), (K + i, K + j, 3 * K + j, 3 * K + i), (2 * K + i, 2 * K + j, j, i), (3 * K + i, 3 * K + j, 2 * K + j, 2 * K + i)]
    o = raw('Gear', V_, F_, m, 'metal', smooth=False); o.location = (x, y, z); ST.setdefault('gear', []).append((o, sp))
    for q in range(5):
        b = box('Spoke', (0, 0, 0), (.05, .09, r * .80), m, 'metal'); b.parent = o; b.location = (0, -math.sin(q * 1.2566) * r * .40, math.cos(q * 1.2566) * r * .40); b.rotation_euler = (q * 1.2566, 0, 0)
    h = cyl('Hub', 0, 0, r * .16, m, .16); h.parent = o; h.matrix_parent_inverse = Matrix(); h.matrix_basis = Matrix.Rotation(math.pi / 2, 4, 'Y')
def hall():
    iron = mat('iron', (.030, .040, .042), .42, .6); steel = mat('steel', (.35, .33, .30), .28, .9); ink = mat('inkroll', (.012, .012, .016), .12, coat=1); brass = mat('brass', (.50, .30, .10), .3, .9)
    box('Floor', (0, 15, -.05), (24, 60, .1), mat('floor', (.060, .045, .038), .35, vary=.12), 'ground', flow='along:y'); wl = mat('wall', (.10, .105, .10), .9)
    box('Wall R', (8, 15, 5), (.3, 60, 10), wl, 'wall', flow='along:y'); box('Wall end', (0, 43, 5), (24, .3, 10), wl, 'wall', flow='along:x'); box('Roof', (0, 15, 9.2), (24, 60, .2), mat('roof', (.03, .03, .032), .9), 'ground', flow='along:y')
    pane = emis('pane', (.13, .27, .50), .62); fr = mat('frame', (.015, .015, .018), .7); sn = mat('snow', (.62, .68, .80), .9)
    for i in range(9):
        y = -5 + i * 5; box('Pane', (-7.1, y, 4.6), (.06, 3.3, 6.2), pane, 'pane', flow='along:z'); box('Pier', (-7.0, y + 2.5, 5), (.7, 1.7, 10), wl, 'wall', flow='along:z'); box('Drift', (-7.0, y, 1.62), (.35, 3.2, .42), sn, 'set')
        for a in (-.55, .55): box('Bar', (-7.0, y + a, 4.6), (.07, .08, 6.2), fr, 'bar')
        for z in (2.9, 4.2, 5.5, 6.8): box('Bar', (-7.0, y, z), (.07, 3.3, .08), fr, 'bar')
        area((-6.7, y, 4.6), (0, y + 1.5, .4), (3.2, 6), 150, (.30, .50, 1.0)); box('Truss', (0, y + 2.5, 8.2), (16, .22, .5), fr, 'set', flow='along:x')
    P = [(-4.15, 1.06), (-2.9, 1.12)]; K = []; o = cyl('Reel', -4.15, .56, .50, mat('ream2', (.62, .56, .44), .9), 1.75, 'paper'); ST.setdefault('roll', []).append((o, .5)); o['paint_flow'] = 'along:z'; box('Reel stand', (0, -4.15, .1), (2.2, .5, .2), iron, 'metal', .02)
    for u in range(5):
        y = u * 5.2; box('Side', (1.22, y + .4, 1.15), (.16, 3.0, 2.3), iron, 'metal', .06, flow='along:z'); box('Side', (-1.22, y + .4, 1.15), (.16, 3.0, 2.3), iron, 'metal', .06, flow='along:z'); box('Bed', (0, y + .4, .2), (2.7, 3.2, .4), iron, 'metal', .05); box('Rail', (1.36, y + .4, 2.36), (.10, 3.1, .10), brass, 'metal', .02)
        for (yy, zz, r, m) in ((y - .35, 1.42, .52, steel), (y + .75, 1.42, .52, steel), (y + .2, 2.28, .22, ink), (y - .5, 2.18, .17, ink), (y + 1.0, 2.2, .17, ink)): o = cyl('Roller', yy, zz, r, m); ST.setdefault('roll', []).append((o, r))
        gear(1.42, y - .35, 1.42, .62, 34, iron, 1); gear(1.42, y + .82, 1.42, .55, 30, brass, -1.13); gear(1.42, y + .28, .55, .42, 24, iron, -1.48)
        for x in (1.22, -1.22): box('Post', (x, y + 1.9, 3.4), (.13, .13, 6.2 - .6), iron, 'metal', flow='along:z'); box('Post', (x, y - 1.2, 3.9), (.10, .10, 3.6), iron, 'metal', flow='along:z')
        P += [(y - 1.2, 2.55), (y - 1.2, 5.7), (y + .2, 4.4), (y + 1.9, 6.0), (y + 1.9, 2.6), (y + 2.9, 1.0)]; K += [(y - 1.2, 5.7), (y + .2, 4.4), (y + 1.9, 6.0), (y + 1.9, 2.6), (y - 1.2, 2.55)]
    for yy, zz in K: o = cyl('Guide', yy, zz - .02, .11, steel, 2.3); ST['roll'].append((o, .11))
    C = fillet(P, .28, 9); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; nv = int(L[-1] / .09); s = np.linspace(0, L[-1], nv); Q = np.c_[np.interp(s, L, C[:, 0]), np.interp(s, L, C[:, 1])]
    k = N('web'); im = k.n('TexImage'); im.image = bpy.data.images.load(HERE + '/tex/page.png'); mp = k.n('Mapping'); tc = k.n('TexCoord'); k.l(tc.outputs['UV'], mp.inputs[0]); k.l(mp.outputs[0], im.inputs[0]); mp.inputs['Scale'].default_value = (4, L[-1] / .62, 1); ST['map'] = mp
    k.l(im.outputs[0], k.b.inputs['Base Color']); k.b.inputs['Roughness'].default_value = .8; tr = k.n('BsdfTranslucent'); k.l(im.outputs[0], tr.inputs[0]); mx = k.n('MixShader'); mx.inputs[0].default_value = .35; k.l(k.b.outputs[0], mx.inputs[1]); k.l(tr.outputs[0], mx.inputs[2]); k.l(mx.outputs[0], k.out.inputs[0])
    o, u, v = sheet('Web', 13, nv, k.m, 'paper'); i = np.rint(v * (nv - 1)).astype(int); setv(o, np.c_[(u - .5) * 1.75, Q[i, 0], Q[i, 1]]); ST['web'] = (o, u, v, L[-1]); o['paint_flow'] = 'along:y'
    for x, y, h in ((3.4, 1.2, 1.1), (3.5, 2.6, .8), (4.7, 1.6, 1.4), (3.5, 6.4, 1.3), (4.8, 7.4, .9), (-3.3, 5.0, 1.0), (3.6, 11, 1.2)):
        box('Pallet', (x, y, .07), (1.1, 1.1, .14), mat('wood', (.10, .06, .035), .8), 'set')
        for j in range(int(h / .22)): box('Ream', (x + g.normal(0, .015), y + g.normal(0, .015), .25 + j * .22), (.92, .92, .205), mat('ream', (.58, .52, .40), .9), 'paper', .01, rot=(0, 0, g.normal(0, 2)), flow='along:x')
    lamp((.42, -2.1, 3.35), 1150); lamp((2.5, 2.4, 4.3), 620); lamp((2.4, 9.4, 4.6), 620); lamp((2.4, 18, 4.6), 620); lamp((2.4, 27, 4.6), 620)
    man((2.35, 13.2), 172, 0, 14, who='src'); man((3.0, 21.5), 200, 0, 10)
    ball('Red lamp', (1.36, -1.05, 2.56), .030, emis('red', RED, 1.7), 'red'); point((1.46, -1.12, 2.58), 5, RED, .02)
    ST['cam'] = camera((1, -2, 1.5), (0, 0, 1.5), 26)
def hall_pose(t):
    e = out(t, 0, 3.05, 3.2); at = Vector((.55 + 3.35 * e, -1.65 - 5.6 * e, 2.75 - 1.05 * e + .5 * math.sin(e * math.pi))); to = Vector((-.05 - .25 * e, .3 + 4.6 * e, 2.25 + .72 * e)); aim(ST['cam'], at, to, roll=16 * (1 - e) - 1)
    w = 2.4 * t; o, u, v, L = ST['web']; ST['map'].inputs['Location'].default_value = (0, -w / .62, 0); setflat(o, np.c_[u * 1.75, v * L - w, u * 0])
    for o, r in ST['roll']:
        if 'M' not in o: o['M'] = 1; ST[o.name] = o.matrix_world.copy()
        o.matrix_world = ST[o.name] @ Matrix.Rotation(w / max(r, .2), 4, 'Z')
    for o, sp in ST['gear']: o.rotation_euler = (w * 1.6 * sp, 0, 0)


# ---- the table the pages come out on: x across, y along the feed, z up
PW, PH = .150, .210; LAND = [(-.092, -.02, 3.0), (.088, -.028, -2.2)]; GO = [.12, 1.42]
def table():
    wood = mat('wood', (.040, .024, .016), .45, vary=.12, bump=.4, bscale=30); iron = mat('iron', (.030, .040, .042), .35, .7); steel = mat('steel', (.42, .39, .34), .25, .9)
    for i in range(7): box('Board', (-.36 + i * .12, -.05, -.012), (.118, .80, .02), wood, 'wood', .002, flow='along:y')
    o = cyl('Upper roll', .245, .078, .034, steel, .9); ST['roll'] = [(o, .034)]; ST[o.name] = o.matrix_world.copy(); o = cyl('Lower roll', .245, .010, .034, mat('inkroll', (.012, .012, .016), .15, coat=1), .9); ST['roll'].append((o, -.034)); ST[o.name] = o.matrix_world.copy()
    box('Bar', (0, .315, .10), (.95, .06, .10), iron, 'metal', .008, flow='along:x')
    for x in np.arange(-.36, .4, .12): lathe('Bolt', [(0, .012), (.009, .011), (.011, 0)], steel, 'metal', 16, (x, .30, .15))
    ST['pg'] = []
    for i in range(2): o, u, v = sheet('Page%d' % i, 15, 41, paper('paper%d' % i), 'page'); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .0004; ST['pg'].append((o, u, v))
    ball('Red lamp', (.205, .275, .152), .0045, emis('red', RED, 1.7), 'red'); point((.205, .255, .158), .16, RED, .004)
    a = area((-.62, .10, .40), (.0, -.02, 0), (.10, .10), 7.5, WARM); area((.5, -.9, .9), (0, 0, 0), .5, 1.6, (.30, .50, 1.0))
    X = hand_at('rest', Matrix(), mirror=False, ring_=False); ST['hand'] = (bpy.data.objects['Hand rest'], bpy.data.objects['Hand rest'].matrix_world.copy()); ck = mat('coat', (.055, .060, .068), .85)
    s = tubes('Cuff', [([(-.30, 0, .0), (-.16, 0, .0), (-.075, 0, .002)], [.062, .052, .044])], ck, 'cloth', 28); ST['cuff'] = s
    ST['cam'] = camera((0, -.1, .62), (0, 0, 0), 38)
def sheet_at(i, t):
    """A page comes out between the rolls with a curl, lets go, and settles."""
    o, u, v = ST['pg'][i]; x, y, a = LAND[i]; tt = t - GO[i]; feed = min(1, max(0, tt / .46)); fall = ease(tt, .40, .74); yy0 = .245; s = v * PH                   # s: from the leading edge (bottom of the page) back
    lead = yy0 - feed * (PH + .012); Y = lead + s; Y = np.minimum(Y, yy0 + (1 - feed) * .3 + s * 0 + .5); q = np.clip((yy0 - Y) / PH, 0, 1); sag = .042 * (1 - q ** 1.7) + .010 * np.sin(q * 5 + tt * 14) * (1 - fall) * q
    X_ = (u - .5) * PW; Z = sag * (1 - fall) + .0016 + fall * (.0045 * (1 - ease(tt, .7, 1.1)) * np.sin(v * 5) ** 2 + .010 * np.clip((v - .86) / .14, 0, 1) ** 2 * (u - .2) + .007 * np.clip((.12 - v) / .12, 0, 1) ** 2); Z = np.maximum(Z, .0010)
    c = np.array([0, lead + PH / 2]); ex = out(tt, .42, .80, 2); r = math.radians(a) * ex; cx = x; cy = c[1] + (y - c[1]) * ex; dy = Y - c[1]
    setv(o, np.c_[cx + X_ * math.cos(r) - dy * math.sin(r), cy + X_ * math.sin(r) + dy * math.cos(r), Z + .0008 * i]); o.hide_render = tt < 0.02
def table_pose(t):
    for i in (0, 1): sheet_at(i, t)
    for o, r in ST['roll']: o.matrix_world = ST[o.name] @ Matrix.Rotation(t * .5 / r, 4, 'Z')
    h, M0 = ST['hand']; k = ease(t, .82, 1.20) * (1 - ease(t, 1.72, 2.05)); at = Vector((-.205 - .30 * (1 - k), -.172 - .24 * (1 - k), .030 + .05 * (1 - k))); R = Matrix.Translation(at) @ Matrix.Rotation(math.radians(47), 4, 'Z') @ Matrix.Rotation(math.radians(-1), 4, 'Y') @ Matrix.Scale(.80, 4); h.matrix_world = R @ M0; ST['cuff'].matrix_world = R
    e = ease(t, 2.02, 2.46); z = .70 - .025 * t - .46 * e; hop = ease(t, 2.72, 2.90)                             # then down to the first five digits, and across to the same five
    A_ = Vector((-.134, .046, 0)); B_ = Vector((.036, .058, 0)); p = Vector((-.002, .030, 0)).lerp(A_.lerp(B_, hop), e); aim(ST['cam'], p + Vector((.0, -.10 * (1 - e) - .035 * e, z)), p + Vector((0, .0, 0)), roll=-5 + 5 * e + 7 * math.sin(hop * math.pi)); ST['cam'].data.lens = 36 + 14 * e


# ---- the page that is burned
def fire():
    k = N('burn'); im = k.n('TexImage'); im.image = bpy.data.images.load(HERE + '/tex/page.png'); at = k.n('Attribute', attribute_name='flat'); sx = k.n('SeparateXYZ'); k.l(at.outputs['Vector'], sx.inputs[0]); no = k.n('TexNoise', Scale=5.0, Detail=6.0); k.l(at.outputs['Vector'], no.inputs['Vector'])
    f = k.math('ADD', k.math('ADD', k.math('MULTIPLY', sx.outputs[1], .85), k.math('MULTIPLY', sx.outputs[0], -.10)), k.math('MULTIPLY', k.math('SUBTRACT', no.outputs['Fac'], .5), .34)); fr = k.n('Value'); ST['front'] = fr.outputs[0]; d = k.math('SUBTRACT', f, fr.outputs[0])
    cr = k.n('ValToRGB'); e = cr.color_ramp; e.elements[0].position = 0; e.elements[0].color = (.0, .0, .0, 1); e.elements[1].position = 1; e.elements[1].color = (1, 1, 1, 1)
    for p, c in ((.30, (.002, .002, .002)), (.36, (.02, .010, .006)), (.46, (.16, .07, .03)), (.62, (.62, .44, .28))): x = e.elements.new(p); x.color = (*c, 1)
    k.l(k.math('ADD', k.math('MULTIPLY', d, 2.2), .33), cr.inputs[0]); mu = k.n('MixRGB'); mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; k.l(im.outputs[0], mu.inputs[1]); k.l(cr.outputs[0], mu.inputs[2]); k.l(mu.outputs[0], k.b.inputs['Base Color']); k.b.inputs['Roughness'].default_value = .9
    glow = k.math('EXPONENT', k.math('MULTIPLY', k.math('POWER', k.math('ABSOLUTE', d), 2.0), -5200.0)); k.b.inputs['Emission Color'].default_value = (1, .20, .02, 1); k.l(k.math('MULTIPLY', glow, 9.0), k.b.inputs['Emission Strength'])
    tp = k.n('BsdfTransparent'); mx = k.n('MixShader'); k.l(k.math('GREATER_THAN', d, -.035), mx.inputs[0]); k.l(tp.outputs[0], mx.inputs[1]); k.l(k.b.outputs[0], mx.inputs[2]); k.l(mx.outputs[0], k.out.inputs[0])
    o, u, v = sheet('Page', 41, 57, k.m, 'page'); ST['pg'] = (o, u, v); iron = mat('stove', (.030, .032, .036), .5, .6, vary=.1); brick = mat('fire brick', (.20, .10, .065), .95, bump=.5, bscale=25)
    # the mouth of a stove: an iron front with an arch in it, the door swung back, brick inside, coals
    n = 33; w, h0, h1 = .165, -.135, .085; arch = [(-w, h0)] + [(-w * math.cos(t), h1 + .085 * math.sin(t)) for t in np.linspace(0, math.pi, n)] + [(w, h0)]; outer = [(-1.1, -.9)] + [(x * 6.7, .9) for x, _ in arch[1:-1]] + [(1.1, -.9)]; m = len(arch)
    V_ = [(x, 0, z) for x, z in arch] + [(x, 0, z) for x, z in outer] + [(x * .97, .34, z) for x, z in arch]; raw('Stove front', V_, [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)] + [(0, m, 2 * m - 1, m - 1)], iron, 'metal', 'form', smooth=False); raw('Inside', V_, [(i, 2 * m + i, 2 * m + i + 1, i + 1) for i in range(m - 1)], brick, 'metal', 'along:y')
    box('Stove back', (0, .345, 0), (.5, .02, .6), brick, 'Dark' and 'metal', flow='along:x'); box('Dark', (0, .30, -.140), (.5, .7, .02), mat('ash', (.05, .045, .04), .95), 'ground', flow='along:x'); tubes('Rim', [([(x, -.008, z) for x, z in arch], .010)], iron, 'metal', 10)
    for t in np.linspace(0, math.pi, 9): ball('Rivet', (-(w + .045) * math.cos(t), -.004, h1 + .130 * math.sin(t)), .0075, iron, 'metal', seg=16)
    D_ = Matrix.Translation((-w - .03, -.012, 0)) @ Matrix.Rotation(math.radians(-112), 4, 'Z'); dr = box('Door', (.17, 0, -.02), (.34, .018, .30), iron, 'metal', .006, flow='along:x'); dr.matrix_world = D_ @ dr.matrix_basis
    a = N('coal'); no = a.n('TexNoise', Scale=26.0, Detail=5.0); tc = a.n('TexCoord'); a.l(tc.outputs['Object'], no.inputs['Vector']); hot = a.math('MULTIPLY', a.math('MAXIMUM', a.math('SUBTRACT', no.outputs['Fac'], .50), 0.0), 9.0); a.b.inputs['Base Color'].default_value = (.012, .010, .010, 1); a.b.inputs['Emission Color'].default_value = (1, .13, .012, 1); a.l(hot, a.b.inputs['Emission Strength'])
    for i in range(52): r = float(g.uniform(.014, .030)); c = ball('Coal', (0, 0, 0), r, a.m, 'metal', seg=12); c.matrix_world = Matrix.Translation((g.uniform(-.15, .15), g.uniform(.05, .29), -.128 + g.uniform(0, .022))) @ Matrix.Rotation(g.uniform(0, 6), 4, 'X') @ Matrix.Rotation(g.uniform(0, 6), 4, 'Z') @ Matrix.Diagonal((1.3, .9, .7, 1))
    # flames: ragged ribbons, each edge torn by itself, some already loose from the paper
    n = 120; a = N('flame'); at = a.n('Attribute', attribute_name='flat'); sx = a.n('SeparateXYZ'); a.l(at.outputs['Vector'], sx.inputs[0]); cr = a.n('ValToRGB'); e = cr.color_ramp; e.elements[0].color = (1, .56, .10, 1); e.elements[1].color = (.40, .015, .001, 1); x = e.elements.new(.45); x.color = (1, .20, .012, 1)
    a.l(sx.outputs[1], cr.inputs[0]); em = a.n('Emission'); a.l(cr.outputs[0], em.inputs[0]); a.l(a.math('SUBTRACT', 1.7, a.math('MULTIPLY', sx.outputs[1], 1.3)), em.inputs[1]); a.l(em.outputs[0], a.out.inputs[0]); ST['fl'] = []
    for i in range(n): o, uu, vv = sheet('Flame%d' % i, 5, 27, a.m, 'flame'); o['paint_flow'] = 'along:y'; o.visible_diffuse = False; ST['fl'].append((o, uu, vv, (i * .618) % 1, float(g.uniform(0, 90)), float(np.clip(g.gamma(2.0, .36), .2, 1.9)), i % 4 == 3))
    ST['pt'] = [point((x, -.05, -.05), 1.0, (1, .42, .10), .02) for x in (-.05, .0, .05)]; point((0, .16, -.085), .5, (1, .22, .03), .05)
    area((-.7, -.9, .7), (0, 0, .1), .3, 5.0, (.30, .50, 1.0)); ball('Red lamp', (.236, -.02, .118), .0021, emis('red', RED, 2.2), 'red'); point((.236, -.040, .118), .022, RED, .003); ST['cam'] = camera((0, -.6, 0), (0, 0, 0), 45)
def wob(x, s): return .5 * np.sin(x * 1.0 + s) + .3 * np.sin(x * 2.3 + s * 1.7) + .2 * np.sin(x * 5.1 + s * 2.9)
def page_xyz(u, v, t, f):
    """Stood on the coals, leaning on the brick; it bows forward as it goes."""
    X = (u - .5) * PW * 1.12; Z = v * PH * 1.02; h = np.clip(1 - (v * .85 - u * .10 - f) / .5, 0, 1); sl = .30 + .05 * math.sin(t * 1.7); Y = .085 + Z * sl - .040 * h ** 2 + .009 * np.sin(u * 5 + t * 2.6) * (.3 + h) + .006 * np.sin(v * 6 - t * 4); a = math.radians(-7 - 5 * ease(t, .8, 2.4)); drop = -max(0, (f + .05) / .85 - .13) * PH * 1.0
    return np.c_[X * math.cos(a) - Z * math.sin(a) - .012, Y, X * math.sin(a) + Z * math.cos(a) - .112 + drop]
def fire_pose(t):
    f = -.10 + .66 * (t / 2.4) ** .9; ST['front'].default_value = f; o, u, v = ST['pg']; setv(o, page_xyz(u, v, t, f)); L = []
    for o, uu, vv, s, ph, h, loose in ST['fl']:
        vs = (f + .10 * s + .03 * math.sin(ph * 5 + t * 3)) / .85; on = 1.0 if -.08 < vs < 1.05 else 0.0; b = page_xyz(np.array([s]), np.array([max(0, vs)]), t, f)[0].copy(); L.append(b.copy()); up = 0.0; low = int(ph * 10) % 5 < 2
        if low: b = np.array([.27 * (s - .5), .055 + .15 * ((ph * .37) % 1), -.108]); on = 1.0; h = h * .72
        if loose: c = (t * (1.3 + .05 * (ph % 7)) + ph) % 1.0; up = .03 + .13 * c; h = h * .55 * math.sin(math.pi * c) + .02
        H_ = on * .088 * h * (.74 + .32 * float(wob(t * 13, ph))) * min(1, .35 + t * 1.3); w = .0085 * (.45 + .6 * h) * on; k = vv * 9 - t * 15
        l = np.sin(np.pi * np.clip(vv * .95 + .05, 0, 1)) ** .7 * (1 - vv) ** .80 * (.62 + .62 * wob(k * .9, ph)); r_ = np.sin(np.pi * np.clip(vv * .95 + .05, 0, 1)) ** .7 * (1 - vv) ** .80 * (.62 + .62 * wob(k * 1.1, ph * 3 + 1)); mid = .017 * wob(vv * 4.5 - t * 12, ph) * vv * (.5 + h) + .006 * wob(vv * 12 - t * 19, ph * 2) * vv
        tip = 1 - .30 * np.clip(wob(uu * 7 + t * 9, ph * 5), 0, 1) * vv                                            # no two parts of a tip reach the same height
        X_ = np.where(uu < .5, -np.maximum(l, .02) * (1 - 2 * uu), np.maximum(r_, .02) * (2 * uu - 1)) * w; setv(o, np.c_[b[0] + X_ + mid, b[1] - .008 - .005 * (ph % 3) + .010 * vv, b[2] - .003 + up + vv * tip * H_]); o.hide_render = not on
    for i, p in enumerate(ST['pt']): q = L[(14, 55, 95)[i]]; p.location = (q[0], q[1] - .045, q[2] + .035); p.data.energy = .62 * min(1, .3 + t) * (1 + .25 * math.sin(t * 23 + i * 2) + .15 * math.sin(t * 37 + i))
    e = t / 2.4; aim(ST['cam'], (.10 - .07 * e, -.86 + .27 * e ** 1.4, .10 - .03 * e), (.012, .05, .005 + .01 * e), roll=-4 + 6 * e); ST['cam'].data.lens = 45


BUILD = dict(snow=snow_, hall=hall, table=table, fire=fire); POSE = dict(snow=snow_pose, hall=hall_pose, table=table_pose, fire=fire_pose)
