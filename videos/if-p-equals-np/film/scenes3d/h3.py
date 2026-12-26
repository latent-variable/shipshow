"""HARVEST 3: two thieves in a parked car."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *; from sets import *; from split import split
import body, json
A = sys.argv[sys.argv.index('--') + 1:]
fresh(samples=64)
S = body.STAND; HC = Vector(S['head'][0])


def bust(at, eye, yaw, turn, nod, tilt, who, coat, gaze, lean=0, scale=1.0):
    """at: x, y of the head in the car; eye: height of the eyes."""
    base = Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(lean), 4, 'X') @ Matrix.Scale(.01 * scale, 4)
    W = Matrix.Translation(Vector((*at, eye)) - base @ HC) @ base
    H = W @ Matrix.Translation(HC) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Rotation(math.radians(nod), 4, 'X') @ Matrix.Rotation(math.radians(tilt), 4, 'Y')
    parts = head(H, gaze, who=who, skin_tag='face')
    for o in parts: o['paint'] = {'Head': 'face', 'Eye+': 'eye', 'Eye-': 'eye', 'Hair': 'hair', 'Loos': 'hair'}[o.name[:4]]
    if coat == 'jacket': npz('Jacket', 'jacket.npz', mat('jk', (.10, .10, .11), .6), 'cloth', M=W)
    else:
        npz('Chest', 'chest.npz', mat('ch', vcol=True), 'face', M=W); npz('Shirt', 'shirt.npz', mat('sh', (.5, .5, .5), .8), 'shirt', M=W); npz('Coat', 'robe-stand.npz', mat('co', (.10, .10, .11), .8), 'cloth', M=W)
    return W, H


bust((-.335, .56), 1.135, 6, 12, 17, -3, 'her', 'coat', (5, -9))
_, Hm = bust((.335, .46), 1.19, -8, -13, 3, 4, 'man', 'jacket', (-20, 0), scale=1.05)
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
o = box('Glow', (0, .006, .1075), (.318, .001, .210), emis('glow', (1, 1, 1), .8), 'glow'); o.matrix_world = H_ @ o.matrix_basis; o.visible_diffuse = False
# outside
bpy.context.scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.03, .03, .03, 1)
lap = [area((-.235, .335, .865), (-.16, .56, 1.12), (.30, .19), 4.2, (1, 1, 1), 170)]
lap[0].data.use_shadow = True
amb = [area((3.2, -1.1, 1.75), Hm @ Vector((0, -4, -2)), (.35, .35), 330)]
src, eyes = Vector((3.0, -1.5, 1.95)), Hm @ Vector((1.5, -7.5, -1.2)); d_ = (src - eyes).normalized(); mid = eyes + d_ * .55
amb = [area(src, eyes, (.05, .05), 260)]
up_ = (Matrix.Rotation(math.radians(24), 4, d_) @ Vector((0, 0, 1)).cross(d_).cross(d_).normalized() * -1).normalized(); sd = d_.cross(up_)
for q, g0 in ((1, .040), (-1, .034)):
    c_ = mid + up_ * q * (g0 + .45); o = raw('Card', [c_ + sd * i * .9 + up_ * j * .45 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], blk, 'card', smooth=False); o.visible_camera = o.visible_diffuse = o.visible_glossy = False
rim = [area((-1.6, 2.6, 2.1), (0, .5, 1.15), (.6, .5), 120)]
g = np.random.default_rng(3); rain_on_glass  # the glass itself is a separate layer
O = Matrix.Translation((0, -.40, .90)) @ Matrix.Rotation(math.radians(-52), 4, 'X')
n0 = set(bpy.data.objects.keys())
rain_on_glass(seed=5, area_=(-.80, .80, 0, .80), n=1500, runs=46)
wet = [bpy.data.objects[k] for k in set(bpy.data.objects.keys()) - n0]
for o in wet: o.matrix_world = O
city((0, 6), ground=-3, near=26, far=700, clear=lambda x, y: y < 20 or abs(x) > y + 40, mats=city_mat('city', .16, 3.0, [(1, .62, .25)], haze=(.02,) * 3, hazed=400, size=(3.4, 3.6)), seed=11, tall=1.3)
red = [box('Tail light', (-.70, 10.2, 1.02), (.46, .05, .17), emis('red', (1, .02, .01), 4), 'red'), box('Tail light 2', (-2.1, 10.2, 1.02), (.46, .05, .17), emis('red2', (1, .02, .01), 4), 'red')]
box('Car ahead', (-1.4, 11.5, .85), (1.85, 2.4, .75), blk, 'shell', .1); box('Car ahead top', (-1.32, 11.9, 1.3), (1.45, 1.4, .5), blk, 'shell', .15)
camera((.50, -1.12, .985), (.035, .55, 1.155), 54, roll=-6)
if 'quick' in A:
    for o in wet: o.hide_render = True
    save('prev/h3.png', (960, 540))
else:
    split('h3', {'sky': [], 'lap': lap, 'amb': amb, 'rim': rim}, samples=160, extra=None if False else [o.name for o in wet], hide=wet)
