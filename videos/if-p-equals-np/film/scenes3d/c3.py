"""Two thieves in a parked car, moving. Laptop light is red, the passing car green, the street blue, for the ink pass."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *; from sets import *; from split import split
import body, json
S = body.STAND; HC = Vector(S['head'][0])


def bust(at, eye, yaw, turn, nod, tilt, who, coat, gaze, lean=0, scale=1.0):
    """at: x, y of the head in the car; eye: height of the eyes."""
    base = Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(lean), 4, 'X') @ Matrix.Scale(.01 * scale, 4)
    W = Matrix.Translation(Vector((*at, eye)) - base @ HC) @ base
    H = W @ Matrix.Translation(HC) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Rotation(math.radians(nod), 4, 'X') @ Matrix.Rotation(math.radians(tilt), 4, 'Y')
    parts = head(H, gaze, who=who, skin_tag='face')
    for o in parts: o['paint'] = {'Head': 'face', 'Eye+': 'eye', 'Eye-': 'eye', 'Iris': 'iris', 'Hair': 'hair', 'Loos': 'hair'}[o.name[:4]]
    if coat == 'jacket': npz('Jacket', 'jacket.npz', mat('jk', (.10, .10, .11), .6), 'cloth', M=W)
    else:
        npz('Chest', 'chest.npz', mat('ch', vcol=True), 'face', M=W); npz('Shirt', 'shirt.npz', mat('sh', (.5, .5, .5), .8), 'shirt', M=W); npz('Coat', 'robe-stand.npz', mat('co', (.10, .10, .11), .8), 'cloth', M=W)
    return W, H, parts


ST = {}
def build():
    ST['her'] = bust((-.335, .56), 1.135, 6, 12, 17, -3, 'her', 'coat', (5, -4))
    W_, Hm, parts = ST['him'] = bust((.335, .46), 1.19, -8, -13, 3, 4, 'man', 'jacket', (-20, 0), scale=1.05)
    blk = mat('blk', (.02, .02, .022), .6); trim = mat('trim', (.05, .05, .055), .5)
    # seats
    for x, y in ((-.36, .86), (.37, .80)):
        box('Headrest', (x, y, 1.17), (.27, .10, .19), trim, 'seat', .04); box('Seatback', (x, y + .03, .78), (.50, .14, .56), trim, 'seat', .05)
    # the shell: pillars, header, dash, doors, back window
    def bar(n, pts, r, tag='shell', sides=10): return tubes(n, [([Vector(p) for p in pts], r)], blk, tag, sides)
    for s in (-1, 1):
        bar('Pillar', [(s * .76, -.42, .88), (s * .70, -.12, 1.16), (s * .60, .18, 1.40), (s * .58, .6, 1.45)], .035)
        bar('B pillar', [(s * .80, .80, .5), (s * .74, .85, 1.1), (s * .60, .88, 1.44)], .05)
        bar('C pillar', [(s * .74, 1.9, .9), (s * .56, 1.62, 1.38)], .075); bar('Door top', [(s * .80, -.42, .90), (s * .81, .8, .93), (s * .78, 1.95, .95)], .045)
    bar('Header', [(-.62, .18, 1.405), (-.3, .13, 1.425), (.3, .13, 1.425), (.62, .18, 1.405)], .045); bar('Back header', [(-.6, 1.60, 1.38), (.6, 1.60, 1.38)], .05); bar('Back shelf', [(-.75, 1.95, .93), (.75, 1.95, .93)], .06)
    raw('Roof', [(-.62, .16, 1.43), (.62, .16, 1.43), (.6, 1.62, 1.41), (-.6, 1.62, 1.41)], [(0, 1, 2, 3)], blk, 'shell', smooth=False)
    v = [(x, y, .895 + .022 * math.cos(x * 2.6) - .10 * max(0, (y + .02)) * 3 + (.022 if .12 < x < .58 and y > -.22 else 0)) for y in np.linspace(-.45, .12, 12) for x in np.linspace(-.8, .8, 40)]
    raw('Dash', v, [(j * 40 + i, j * 40 + i + 1, (j + 1) * 40 + i + 1, (j + 1) * 40 + i) for j in range(11) for i in range(39)], blk, 'dash')
    raw('Dash front', [(-.8, .12, .87), (.8, .12, .87), (.8, .14, .4), (-.8, .14, .4)], [(0, 1, 2, 3)], blk, 'dash', smooth=False)
    # wheel, mirror
    T = Matrix.Translation((.355, .12, .86)) @ Matrix.Rotation(math.radians(-64), 4, 'X'); a = np.linspace(0, 2 * np.pi, 65)
    tubes('Wheel', [([T @ Vector((.185 * math.cos(t), .185 * math.sin(t), 0)) for t in a], .0145)] + [([T @ Vector((0, 0, -.02)), T @ Vector((.18 * math.cos(t), .18 * math.sin(t), 0))], .013) for t in (.1, math.pi - .1, -math.pi / 2)], trim, 'wheel', 10)
    box('Mirror', (0.0, .10, 1.345), (.215, .03, .062), blk, 'shell', .012, rot=(8, 0, -8)); bar('Mirror stem', [(0, .1, 1.35), (0, .13, 1.42)], .01)
    # his left hand over the top of the wheel
    tip = T @ Vector((.185 * math.cos(1.05), .185 * math.sin(1.05), .0))
    R = Matrix.Rotation(math.radians(-78), 4, 'Z') @ Matrix.Rotation(math.radians(24), 4, 'Y') @ Matrix.Rotation(math.radians(6), 4, 'X')
    M = Matrix.Translation(tip + Vector((0, 0, .022)) - R @ (Vector((9.6, .2, 0)) * .0105)) @ R @ Matrix.Scale(1.05, 4)
    hand_at('grip', M, ring_=False, tag='face'); npz('Sleeve', 'sleeve.npz', mat('jk2', (.10, .10, .11), .6), 'cloth', M=M @ CM)
    # laptop on her knees; we see the back of the lid
    L = Matrix.Translation((-.27, .30, .735)) @ Matrix.Rotation(math.radians(188), 4, 'Z') @ Matrix.Rotation(math.radians(6), 4, 'X')
    H_ = Matrix.Translation((-.300, .215, .80)) @ Matrix.Rotation(math.radians(8), 4, 'Z') @ Matrix.Rotation(math.radians(14), 4, 'X')
    o = box('Lid', (0, 0, .105), (.33, .006, .215), blk, 'lid', .003); o.matrix_world = H_ @ o.matrix_basis
    o = box('Glow', (0, .006, .1075), (.318, .001, .210), emis('glow', (0, 0, 0), 0), 'glow'); o.matrix_world = H_ @ o.matrix_basis; o.visible_diffuse = False
    # outside

    area((-.16, .335, .865), (-.16, .56, 1.12), (.30, .19), 4.2, (1, 0, 0), 170); s_ = area((-1.6, 2.6, 2.1), (0, .5, 1.15), (.6, .5), 120, (0, 0, 1))
    area((.06, .16, .93), (.30, .44, 1.17), .10, .42, (1, 0, 0), 120)
    ST['amb'] = area((3, -1.5, 1.95), (0, .5, 1.2), (.05, .05), 260, (0, 1, 0)); ST['cards'] = []
    for q in (1, -1):
        o = raw('Card', [(-.9, -.45, 0), (.9, -.45, 0), (.9, .45, 0), (-.9, .45, 0)], [(0, 1, 2, 3)], blk, 'card', smooth=False); o.visible_camera = o.visible_diffuse = o.visible_glossy = False; ST['cards'].append(o)
    ST['Hm'] = Hm.copy(); ST['Hf'] = ST['her'][1].copy()
    O = Matrix.Translation((0, -.40, .90)) @ Matrix.Rotation(math.radians(-52), 4, 'X'); w = mat('water', (1, 1, 1), .0, trans=1, ior=1.33); ST['wet'] = wet_glass(O, w)
    blade = tubes('Wiper', [([(0, -.012, 0), (0, -.02, .30), (0, -.012, .66)], .009), ([(0, -.006, .12), (0, -.004, .70)], .006)], blk, 'wiper', 6); ST['wiper'] = blade; ST['O'] = O
    city((0, 6), ground=-3, near=26, far=700, clear=lambda x, y: y < 20 or abs(x) > y + 40, mats=city_mat('city', .16, 3.0, [(1, 1, 1)], haze=(0, 0, 0), hazed=400, size=(3.4, 3.6)), seed=11, tall=1.3)
    red = [box('Tail light', (-1.55, 10.2, 1.12), (.26, .05, .12), emis('red', (0, 0, 0), 0), 'red'), box('Tail light 2', (-2.95, 10.2, 1.12), (.26, .05, .12), emis('red2', (0, 0, 0), 0), 'red')]
    box('Car ahead', (-2.25, 11.5, .85), (1.85, 2.4, .75), blk, 'shell', .1); box('Car ahead top', (-2.25, 11.9, 1.3), (1.45, 1.4, .5), blk, 'shell', .15)
    ST['cam'] = camera((.50, -1.12, .985), (.035, .55, 1.155), 54, roll=-6)


from c3num import *


def wet_glass(O, w):
    """Beads that gather again after the wiper, and runs that slide."""
    g = np.random.default_rng(5); n = 1700; S, R = 12, 6; th = np.arange(S) * 2 * np.pi / S; ph = np.linspace(0, np.pi / 2, R)
    x, z = g.uniform(-.82, .82, n), g.uniform(-.02, .84, n); r = g.gamma(2.0, .00065, n) + .0007
    unit = np.array([(math.cos(p) * math.cos(t), -.55 * math.sin(p), math.cos(p) * math.sin(t) * (1.5 if math.sin(t) < 0 else 1.1)) for p in ph for t in th])
    F_ = [(o + i * S + j, o + i * S + (j + 1) % S, o + (i + 1) * S + (j + 1) % S, o + (i + 1) * S + j) for o in range(0, n * S * R, S * R) for i in range(R - 1) for j in range(S)]
    ob = raw('Beads', np.zeros((n * S * R, 3)), np.array(F_), w, 'water', M=O); runs = []
    for i in range(46):
        x0 = g.uniform(-.8, .8); L = g.uniform(.10, .42); m = 26; zz = -np.linspace(0, L, m)
        o = tubes('Run', [(np.stack([np.cumsum(g.normal(0, .0009, m)), np.full(m, -.0004), zz], 1), g.uniform(.0009, .002) * np.interp(np.linspace(0, 1, m), [0, .85, 1], [.15, .8, 2.0]))], w, 'water', 8); runs.append((o, x0, g.uniform(0, 1.5), g.uniform(.05, .22)))
    return dict(ob=ob, x=x, z=z, r=r, unit=unit, born=g.uniform(0, 1, n), runs=runs)


def wiped(x, z, t):
    """Seconds since a wiper last crossed this spot of glass (99 if none has)."""
    out = np.full(np.shape(x), 99.0)
    for px in PIV:
        a = np.degrees(np.arctan2(-(x - px), z + .05)); rr = np.hypot(x - px, z + .05); ok = (rr < .70) & (rr > .10) & (a > A0) & (a < A1)
        for t0 in WIPES:
            for hit in (t0 + (a - A0) / (A1 - A0) * SW, t0 + SW * 2 - (a - A0) / (A1 - A0) * SW): out = np.where(ok & (t >= hit), np.minimum(out, t - hit), out)
    return out


def pose(t):
    wt = ST['wet']; O = ST['O']; ago = wiped(wt['x'], wt['z'], t); gr = np.clip((ago - wt['born'] * 5.5) / .5, 0, 1) * wt['r']
    v = wt['unit'][None] * gr[:, None, None]; v[..., 0] += wt['x'][:, None]; v[..., 2] += wt['z'][:, None]; me = wt['ob'].data; me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.update()
    for o, x0, z0, sp in wt['runs']:
        z = (z0 - t * sp) % 1.5 - .25; o.matrix_world = O @ Matrix.Translation((x0, 0, z)); a_ = wiped(np.array([x0]), np.array([z - .05]), t)[0]; o.hide_render = bool(a_ < 1.6)
    a = wiper(t); ST['wiper'].matrix_world = O @ Matrix.Translation((PIV[0], 0, -.05)) @ Matrix.Rotation(math.radians(-a), 4, 'Y'); ST['wiper'].hide_render = bool(a <= A0)
    # his head comes round to the light; she only breathes
    turn = -9 * (1 - ease(t, 3.55, 4.7)) - 5 * ease(t, 6.4, 7.4); nod = 3 * (1 - ease(t, 3.55, 4.7)); br = .0022 * math.sin(t * 1.5)
    for who, H0_, R_ in (('him', ST['Hm'], Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Rotation(math.radians(nod), 4, 'X')), ('her', ST['Hf'], Matrix.Rotation(math.radians(1.2 * math.sin(t * .9)), 4, 'X'))):
        H = Matrix.Translation((0, 0, br * (1 if who == 'him' else -.8))) @ H0_ @ Matrix.Translation((0, 3, -9)) @ R_ @ Matrix.Translation((0, -3, 9))
        for o in ST[who][2]:
            if 'rel' not in o: o['rel'] = [c for r_ in (H0_.inverted() @ o.matrix_world) for c in r_]
            m = Matrix([o['rel'][i:i + 4] for i in (0, 4, 8, 12)])
            if who == 'her' and o.name[:4] in ('Iris', 'Eye+', 'Eye-'): m = m @ Matrix.Rotation(math.radians(READ(t)), 4, 'Z')
            o.matrix_world = H @ m
    # the light of a passing car, let through a slit, sliding across both of them
    p = Vector(slit(t)); src = Vector((3.0, -1.5, 1.95)); d = (src - p).normalized(); mid = p + d * .55; sd = Vector((0, 0, 1)).cross(d).normalized(); upv = d.cross(sd); rl = Matrix.Rotation(math.radians(24), 4, d); sd, upv = rl @ sd, rl @ upv
    ST['amb'].matrix_world = Matrix(); aim(ST['amb'], src, p); ST['amb'].data.energy = 260 * bright(t)
    for o, q in zip(ST['cards'], (1, -1)):
        c = mid + upv * q * (wide(t) + .45); o.matrix_world = Matrix((( sd.x, upv.x, d.x, c.x), (sd.y, upv.y, d.y, c.y), (sd.z, upv.z, d.z, c.z), (0, 0, 0, 1)))
    k = ease(t, -1, 9.5); aim(ST['cam'], (.56 - .10 * k, -1.16 + .07 * k, .985), (.035, .55, 1.155), roll=-6)
LAYER = lambda: [ST['wet']['ob']] + [o for o, *_ in ST['wet']['runs']]
