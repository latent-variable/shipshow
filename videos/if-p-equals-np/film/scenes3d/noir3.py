"""HARVEST 3 drawn in ink: flat blocks, hard edges, brush lines."""
from ink import *
S = Split('h3'); sh = S.id.shape
INK, NIGHT, DEEP, BLUE, SKYB, ICE = map(hexc, ('#04050B', '#0A1224', '#10254A', '#1C5486', '#3E93BD', '#C6F0F2')); RUST, AMBER, CREAM, RED = map(hexc, ('#7A2E10', '#F29A1F', '#FFE3A0', '#FF2A1A'))
lap, amb, rim, sky = S.L('lap', 'sky'), S.L('amb', 'sky'), S.L('rim', 'sky'), S.L('sky')
# a brush does not follow a shadow's edge exactly: it feathers
fe = noise(sh, 7, 1, 62, 14) - .5; wob = noise(sh, 60, 2) - .5
def cut(x, t, soft=.05, f=.5): t = t * (1 + f * fe + .35 * wob); return sm(t * (1 - soft), t * (1 + soft), x)
a = np.ones(sh + (3,), np.float32) * INK
def lay(tags, steps, mask=None, s=2.2, f=.5):
    """steps: (light, level, colour) from the bottom up"""
    global a
    m = S.is_(*tags) if mask is None else mask
    c = np.ones_like(a) * INK
    for l, t, col in steps: c = mix(c, col, cut(within(l, m, s), t, f=f))
    a = np.where(m[..., None], c, a)
lay(('face',), [(rim, .035, DEEP), (lap, .055, DEEP), (lap, .17, BLUE), (lap, .42, SKYB), (lap, .80, ICE), (amb, .10, RUST), (amb, .24, AMBER), (amb, .80, CREAM)])
lay(('hair',), [(rim, .02, DEEP), (rim, .10, BLUE), (lap, .035, DEEP), (lap, .10, BLUE), (amb, .03, RUST), (amb, .10, AMBER)], s=1.5)
lay(('cloth',), [(rim, .02, NIGHT), (rim, .07, DEEP), (lap, .03, DEEP), (lap, .09, BLUE), (amb, .02, RUST), (amb, .075, AMBER)], s=4)
lay(('shirt',), [(lap, .08, BLUE), (lap, .3, SKYB), (lap, .55, ICE)], s=3)
lay(('eye',), [(lap, .02, BLUE), (lap, .09, ICE), (amb, .08, AMBER), (amb, .2, CREAM)], s=1)
lay(('seat',), [(rim, .012, NIGHT), (lap, .02, DEEP), (amb, .02, RUST), (amb, .06, AMBER)], s=5, f=.25)
lay(('shell', 'dash', 'wheel'), [(lap, .02, NIGHT), (lap, .06, DEEP), (amb, .05, AMBER)], s=5, f=.2)
lay(('lid',), [], s=3); lay(('glow',), [(sky * 0 + 1, .5, ICE)], s=1)
# the street behind
bg = S.id == 0; cm = S.is_('city'); yy, xx = np.mgrid[0:sh[0], 0:sh[1]].astype(np.float32)
a = np.where(bg[..., None], BLUE * .80, a); a = np.where(cm[..., None], mix(np.broadcast_to(DEEP, a.shape), AMBER, sm(.25, .5, sky)), a)
o, c = S.edges(3)
near = np.clip(1.6 / S.z, .35, 1.3); wn = .55 + .9 * noise(sh, 40, 5)
g = blur(o * S.is_('face', 'hair', 'cloth', 'shirt', 'wheel', 'seat', 'shell', 'dash', 'eye', 'lid'), 2.6) * 2.6 * near * wn; a = mix(a, INK, sm(.35, .75, g))
cr = blur(sm(.10, .40, c) * S.is_('face'), 1.6) * 1.9; a = mix(a, INK, sm(.35, .8, cr * wn))
# the red
r = S.is_('red'); a = np.where(r[..., None], RED, a)
ys, xs = np.nonzero(r)
if len(xs):
    vis = S.is_('city') | bg | S.named('Car ahead'); cx, cy = xs.mean(), ys.mean(); a = mix(a, RED * .62, (vis & ~r & (np.hypot((xx - cx) * .55, yy - cy) < 62 + 14 * fe)).astype(np.float32))
base = a.copy()
# water on the glass bends the picture and catches an edge of light
if 'id_x' in S.d:
    w = S.d['id_x'] > 0; n = S.d['nrm_x'].astype(np.float32); R = S.d['cam'][:3, :3].astype(np.float32); v = n @ R
    k = 74.0; mx, my = xx + v[..., 0] * k, yy - v[..., 1] * k; bent = cv2.remap(a, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    # the wiper has just been over: two fans stay clear
    p = S.d['pos_x']; wipe = np.zeros(sh, bool)
    keepout = blur(S.is_('face', 'eye', 'hair').astype(np.float32), 26) > .25
    w &= ~(keepout & (noise(sh, 90, 8) < .74))
    wf = blur(w, 1.1); a = mix(a, bent * .92, wf)
    a = mix(a, SKYB, w * sm(.45, .60, v[..., 1] * .7 - v[..., 0] * .7)); a = mix(a, INK, blur(w & (v[..., 1] * .7 - v[..., 0] * .5 < -.50), .8))
save('prev/h3-ink-clean.png', half(base))
# rain between us and the car
g_ = np.random.default_rng(4); L = np.zeros(sh, np.float32)
for _ in range(210):
    x, y, l = g_.uniform(-200, sh[1]), g_.uniform(-300, sh[0]), g_.uniform(60, 380); q = (int(x + l * .20), int(y + l)); cv2.line(L, (int(x), int(y)), q, 1.0, int(g_.integers(1, 5)), cv2.LINE_AA)
fc = blur(S.is_('face', 'eye').astype(np.float32), 10); a = mix(a, SKYB, L * (.80 - .72 * fc) * (noise(sh, 30, 6, 78, 5) > .3))
img = half(np.float32(a)); img *= (1 + .07 * (noise((H, W), 1.6, 9) - .5) + .06 * (noise((H, W), 120, 10) - .5))[..., None]
save('frame-3.png', img); cv2.imwrite(HERE + '/prev/h3-480.png', cv2.resize((np.clip(img, 0, 1)[..., ::-1] * 255).astype(np.uint8), (480, 270), interpolation=cv2.INTER_AREA))
