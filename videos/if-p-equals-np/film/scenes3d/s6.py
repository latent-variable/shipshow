"""Charcoal. A man at a desk, and who is behind his chair. A bulb and the other chair. A chair, and what was left by it."""
from bl import *; from sets import hand_at, chair, lamp as desklamp
import s6num as q, s2
ST = {}; g = np.random.default_rng(9)
def grab(fn):
    n0 = set(bpy.data.objects.keys()); r = fn(); return [bpy.data.objects[k] for k in bpy.data.objects.keys() if k not in n0], r
def group(new, name):
    R = bpy.data.objects.new(name, None); link(R)
    for o in new:
        if o.parent is None: m = o.matrix_world.copy(); o.parent = R; o.matrix_world = m
    return R
def person(at, yaw, turn=0, nod=0, reach=(), scale=1.0, who='man', hat=None):
    """s2's worker, bareheaded or in a brimmed hat; a dark suit."""
    new, (W, H) = grab(lambda: s2.man(at, yaw, turn, nod, reach, scale, who))
    for o in [o for o in new if o.name.startswith(('Cap', 'Peak'))]: bpy.data.objects.remove(o); 
    new = [o for o in bpy.data.objects if o.name in {n.name for n in new if n is not None and _ok(n)}]
    if hat:
        h = lathe('Hat', [(0, 16.4), (5, 16.2), (8.4, 15.0), (9.6, 11), (10.2, 7.6), (10.4, 6.9), (13, 6.3), (16.6, 6.9), (16.8, 6.5), (13, 5.8), (0, 6)], mat('felt', (.05, .05, .05), .9), 'cloth'); h.matrix_world = H @ Matrix.Translation((0, 2.4, 0)) @ Matrix.Rotation(math.radians(7), 4, 'X') @ Matrix.Diagonal((.90, 1.10, 1, 1)); new.append(h)
    return new, W, H
def _ok(o):
    try: o.name; return True
    except ReferenceError: return False
def build():
    dark = mat('desk', (.16, .13, .10), .5); wall = mat('plaster', (.42, .41, .40), .95); pap = mat('pap', (.85, .83, .78), .9); blk = mat('blk', (.03, .03, .03), .6); st = mat('steel', (.24, .25, .25), .45, .3)
    # ---- the desk
    box('Desk', (0, -.22, .735), (1.7, .86, .05), dark, 'desk', .006); box('Desk front', (0, -.60, .36), (1.6, .03, .70), dark, 'desk')
    for x, y, a, z in ((.10, -.26, 4, 0), (-.16, -.34, -12, .001), (.44, -.20, 17, .001), (.36, -.44, -7, .002), (-.52, -.46, 9, 0)):
        o, u, v = s2.sheet('Sheet', 2, 2, s2.paper('pg%d' % len(bpy.data.objects)), 'paper'); s2.setv(o, np.c_[(u - .5) * .20, (v - .5) * .28, u * 0]); o.matrix_world = Matrix.Translation((x, y, .7612 + z)) @ Matrix.Rotation(math.radians(a), 4, 'Z')
    for j in range(16): box('File', (.62 + g.normal(0, .006), -.36 + g.normal(0, .006), .768 + j * .013), (.24, .31, .011), pap, 'paper', rot=(0, 0, g.normal(0, 3)))
    desklamp((-.44, -.12), 30, t=.76, r=.12, h=.30, lean=(.09, -.04)); ST['A'] = [o for o in bpy.data.objects if o.type == 'LIGHT']
    person((.02, .42), 0, -6, 27, reach=((-1, (-.12, -.16, .815)), (1, (.17, -.10, .815))), who='src')
    tubes('Pencil', [([(-.137, -.262, .772), (-.085, -.205, .905)], [.0012, .0038])], blk, 'line', 8)
    for x in (-.24, .24): tubes('Chair post', [([(x + .02, .74, .3), (x + .02, .80, 1.12)], .021)], dark, 'desk', 10)
    for z in (1.10, .98, .86): tubes('Chair rail', [([(-.23, .79, z), (.02, .83, z), (.27, .79, z)], .024)], dark, 'desk', 10)
    person((.30, 1.30), 0, 7, 9, reach=((-1, (.10, .93, 1.175)), (1, (.37, .95, 1.145))), who='man', scale=1.08, hat=1)
    box('Back wall', (0, 4.2, 1.6), (9, .1, 3.4), wall, 'wall'); box('Floor A', (0, 1, -.02), (9, 8, .04), mat('fl', (.20, .18, .16), .5), 'floor')
    for i in range(7): x = -3.5 + i * .62; box('Cabinet', (x, 3.8, .75), (.58, .7, 1.5), st, 'set', .01); [box('Drawer', (x, 3.44, .22 + j * .36), (.52, .02, .32), st, 'set', .006) for j in range(4)]
    box('Doorway', (2.1, 4.13, 1.1), (1.0, .02, 2.2), emis('door', (1, 1, 1), .035), 'door'); box('Jamb', (1.56, 4.1, 1.1), (.08, .1, 2.3), blk, 'set'); box('Jamb', (2.64, 4.1, 1.1), (.08, .1, 2.3), blk, 'set')
    ball('Red lamp', (2.1, 4.02, 2.42), .035, emis('red', (1, 0, 0), 3), 'red'); a = [area((-2.2, 2.4, 2.5), (.3, 1.2, 1.55), .5, 110), area((2.1, 3.9, 1.6), (.4, 1.1, 1.4), (.9, 2.0), 60), area((-.10, -.30, .80), (.0, .25, 1.45), (.4, .3), 5.5), area((-.9, 2.6, .5), (-.2, 4.2, 1.5), (1.2, .4), 70)]; ST['A'] += a
    # ---- the bulb
    X = 50; box('Table', (X, 0, .74), (1.15, .75, .04), dark, 'desk', .004); tubes('Table legs', [([(X + x, y, 0), (X + x, y, .74)], .025) for x in (-.52, .52) for y in (-.32, .32)], dark, 'desk', 8)
    box('Floor B', (X, 0, -.02), (7, 7, .04), mat('flb', (.26, .24, .22), .7), 'floor'); box('Wall B', (X, 2.5, 1.6), (7, .1, 3.4), wall, 'wall'); box('Wall B2', (X - 2.6, 0, 1.6), (.1, 7, 3.4), wall, 'wall')
    chair((X - .30, -.72), 180); person((X - .30, -.62), 180, 5, 12, reach=((-1, (X - .12, -.18, .80)), (1, (X - .44, -.16, .80))), who='src', scale=.97)
    n1, _ = grab(lambda: chair((X + .16, .62), 0)); n2, *_ = person((X + .16, 1.32), 0, 0, 12, reach=((-1, (X - .01, .93, .965)), (1, (X + .33, .93, .965))), who='man', scale=1.06); ST['pull'] = group(n1 + n2, 'Pull')
    ST['bulb'] = ball('Bulb B', (0, 0, 0), .036, emis('bb', (1, 1, 1), 25), 'glow'); ST['cord'] = tubes('Cord', [([(0, 0, 0), (0, 0, 1.6)], .005)], blk, 'line', 6); cap = lathe('Holder', [(0, .09), (.018, .088), (.022, .03), (.016, .025)], blk, 'line', 20); ST['cap'] = cap
    ST['B'] = [point((X, 0, 2), 210, (1, 1, 1), .03)]; box('Note', (X + .1, -.05, .762), (.21, .29, .002), pap, 'paper', rot=(0, 0, 8)); ball('Red lamp', (X + 2.2, 2.43, 2.3), .028, emis('red', (1, 0, 0), 3), 'red')
    # ---- what was left
    X = 100
    for i in range(26): box('Board', (X - 3.1 + i * .24, .6, -.02), (.236, 7, .04), mat('brd%d' % (i % 3), (.30 + .05 * (i % 3), .28, .26), .65), 'floor', .003)
    box('Wall C', (X, 2.3, 1.5), (7, .1, 3.2), wall, 'wall'); box('Skirting', (X, 2.23, .09), (7, .04, .18), wall, 'wall'); chair((X + .30, .95), 205)
    a = np.linspace(.25, 2 * np.pi - .05, 60); loop = [(X - .26 + .046 * math.cos(t), -.30 + .040 * math.sin(t), .006 + .012 * (1 + math.sin(t * 1 + .8))) for t in a]; tail = [(X - .26 + .046 * math.cos(.25), -.30 + .040 * math.sin(.25), .012), (X - .19, -.292, .010), (X - .13, -.31, .016), (X - .075, -.345, .005)]
    tubes('Tie', [(loop, .0030), (tail, .0026)], mat('nylon', (.75, .75, .75), .35), 'tie', 8); box('Tie head', (X - .213, -.291, .012), (.012, .010, .010), bpy.data.materials['nylon'], 'tie', .001)
    ST['C'] = [area((X - 3.3, -1.1, 1.35), (X + .15, .55, .25), (.10, 1.5), 95, spread=34)]; ST['who'] = box('Passer', (0, 0, .9), (.34, .30, 1.8), blk, 'x', .1); ST['who'].visible_camera = False; ball('Red lamp', (X + 1.35, 2.20, 1.75), .022, emis('red', (1, 0, 0), 3), 'red')
    bpy.context.scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.010, .010, .010, 1); ST['cam'] = camera((0, -2, 1), (0, 0, 1), 35)
def pose(t):
    s = q.shot(t); c = ST['cam']
    for i, k in enumerate('ABC'):
        for l in ST[k]: l.hide_render = i != s
    if s == 0:
        e = q.ease(t, .9, 4.1); e = e ** .85; j = .0035 * math.sin(t * 9) * (1 - e); at = Vector((-.02, -.62, 1.02)).lerp(Vector((.62, -3.05, 1.42)), e); aim(c, at, Vector((-.10 + j, -.235, .77)).lerp(Vector((.20, .7, 1.24)), min(1, e * 1.25)), roll=-9 * (1 - e)); c.data.lens = 42 - 9 * e
        w = .012 * math.sin(t * 11) + .006 * math.sin(t * 23); o = bpy.data.objects['Pencil']; o.location = (w + .010 * t, .004 * math.sin(t * 17), .0015 * abs(math.sin(t * 11)))
    elif s == 1:
        t -= q.CUT1; X = 50; a = .30 * math.cos(t * 2.45 + .4) * math.exp(-t * .10); L = 1.62; top = Vector((X + .02, .10, 3.2)); at = top + Vector((math.sin(a) * L, .25 * math.sin(a * .7) * L, -math.cos(a) * L)); ST['bulb'].location = at; ST['B'][0].location = at - Vector((0, 0, .04)); R = (top - at).to_track_quat('Z', 'Y').to_matrix().to_4x4(); ST['cap'].matrix_world = Matrix.Translation(at) @ R; ST['cord'].matrix_world = Matrix.Translation(at) @ R
        p = .62 * q.ease(t, .95, 1.35) + .38 * q.ease(t, 1.75, 2.15); ST['pull'].location = (0, .34 * p, .012 * math.sin(p * math.pi * 3)); aim(c, (X + .92 - .07 * t, -2.0 + .05 * t, 1.16), (X + .02, .75, .90), roll=-3); c.data.lens = 34
    else:
        t -= q.CUT2; X = 100; e = q.ease(t, 0, 3.2); aim(c, (X - .50 + .12 * e, -1.02 + .07 * e, .30 - .05 * e), (X - .02, .30, .21), roll=-3 + 2 * e); c.data.lens = 27; ST['who'].location = (X - 3.0, -2.2 + 2.6 * max(0, t - 1.35), .9)
