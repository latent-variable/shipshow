"""The car in ink, moving. inkcar.py IN OUT OUTW"""
import sys, os, glob; from ink import *; import c3num as q
INK, NIGHT, DEEP, BLUE, SKYB, ICE = map(hexc, ('#04050B', '#0A1224', '#10254A', '#1C5486', '#3E93BD', '#C6F0F2')); RUST, AMBER, CREAM, RED = map(hexc, ('#7A2E10', '#F29A1F', '#FFE3A0', '#FF2A1A'))
_g = np.random.default_rng(4); RX, RY, RL, RW, RP = _g.uniform(-.1, 1, 230), _g.random(230), _g.uniform(.03, .18, 230), _g.integers(1, 5, 230), _g.random(230)
def draw(f, info, t):
    d = np.load(f); c = d['rgb'].astype(np.float32); h, w = c.shape[:2]; k = w / 3840; sh = (h, w); idd = d['id'].astype(int); tag = info['tags'][idd]; name = info['names'][idd]; is_ = lambda *a: np.isin(tag, a); z = np.minimum(d['z'], 1e3); nr = d['nrm'].astype(np.float32) / 127; cam = d['cam'].astype(np.float32); sd = int(t * 10) % 3
    skin = is_('face'); lap, amb, rim = (blur(np.maximum(c[..., i], 0) * np.where(skin, s_, 1), 1.0 * max(1, 2 * k)) for i, s_ in ((0, .71), (1, 1.15), (2, 1.62)))
    fe = noise(sh, 7 * k * 1.0, 1 + sd, 62, 14) - .5; wob = noise(sh, 60 * k, 2 + sd) - .5
    a = np.ones(sh + (3,), np.float32) * INK
    def cut(x, lv, f): lv = lv * (1 + f * fe + .35 * wob); return sm(lv * .95, lv * 1.05, x)
    def lay(tags, steps, s=2.2, f=.5):
        nonlocal a
        m = is_(*tags)
        if not m.any(): return
        x = np.ones_like(a) * INK
        for l, lv, col in steps: x = mix(x, col, cut(within(l, m, s * k), lv, f))
        a = np.where(m[..., None], x, a)
    lap = np.where(skin, lap * .66, lap)
    lay(('face',), [(rim, .035, DEEP), (lap, .055, DEEP), (lap, .17, BLUE), (lap, .42, SKYB), (lap, .80, ICE), (amb, .10, RUST), (amb, .24, AMBER), (amb, .80, CREAM)])
    lay(('hair',), [(rim, .02, DEEP), (rim, .10, BLUE), (lap, .035, DEEP), (lap, .10, BLUE), (amb, .03, RUST), (amb, .10, AMBER)], 1.5)
    lay(('cloth',), [(rim, .02, NIGHT), (rim, .07, DEEP), (lap, .03, DEEP), (lap, .09, BLUE), (amb, .02, RUST), (amb, .075, AMBER)], 4)
    lay(('shirt',), [(lap, .08, BLUE), (lap, .3, SKYB), (lap, .55, ICE), (amb, .1, AMBER)], 3)
    lay(('eye',), [(lap, .02, BLUE), (lap, .20, SKYB), (lap, .5, ICE), (amb, .08, AMBER), (amb, .2, CREAM)], 1, .2)
    lay(('seat',), [(rim, .012, NIGHT), (lap, .02, DEEP), (amb, .02, RUST), (amb, .06, AMBER)], 5, .25)
    lay(('shell', 'dash', 'wheel'), [(lap, .02, NIGHT), (lap, .06, DEEP), (amb, .05, AMBER)], 5, .2)
    bg = tag == ''; a = np.where(bg[..., None], BLUE * .80, a); cm = is_('city'); a = np.where(cm[..., None], mix(np.broadcast_to(DEEP, a.shape), AMBER, sm(.25, .5, blur(c.min(2), .8))), a); a = np.where(is_('glow')[..., None], ICE, a)
    # irises: ink, with one speck of the screen in them
    ir = is_('iris'); a = np.where(ir[..., None], INK, a)
    if ir.any():
        nl, lb, st, ce = cv2.connectedComponentsWithStats(ir.astype(np.uint8), connectivity=8)
        for i in range(1, nl):
            if st[i, 4] > 26 * k * k: cv2.circle(a, (int(ce[i, 0] - 5 * k), int(st[i, 1] + st[i, 3] * .62)), max(1, int(2.6 * k)), tuple(map(float, ICE if lap[int(ce[i, 1]), int(ce[i, 0])] >= amb[int(ce[i, 1]), int(ce[i, 0])] * .5 else CREAM)), -1, cv2.LINE_AA)
    o = np.zeros(sh, np.float32); cr = o.copy()
    for ax in (0, 1):
        s0, s1 = [slice(None)] * 2, [slice(None)] * 2; e_ = max(1, int(round(3 * k))); s0[ax], s1[ax] = slice(0, -e_), slice(e_, None); s0, s1 = tuple(s0), tuple(s1); st_ = np.abs(z[s0] - z[s1]) / np.minimum(z[s0], z[s1]) > .03
        o[s0] = np.maximum(o[s0], (idd[s0] != idd[s1]) | st_); cr[s0] = np.maximum(cr[s0], (1 - (nr[s0] * nr[s1]).sum(-1)) * ~st_)
    near = np.clip(1.6 / z, .35, 1.3); wn = .55 + .9 * noise(sh, 40 * k, 5 + sd)
    g = blur(o * is_('face', 'hair', 'cloth', 'shirt', 'wheel', 'seat', 'shell', 'dash', 'eye', 'iris', 'lid', 'wiper'), 2.6 * k) * 2.6 * near * wn; a = mix(a, INK, sm(.35, .75, g))
    a = mix(a, INK, sm(.35, .8, blur(sm(.10, .40, cr) * skin, 1.6 * k) * 1.9 * wn)); a = np.where(is_('wiper')[..., None], INK, a)
    r = is_('red'); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    if r.any():                                                            # the tail light is a point: draw what is behind it, then one small lamp where it really is
        ys, xs = np.nonzero(r); m = int(16 * k); Y, X = slice(max(0, ys.min() - m), ys.max() + m), slice(max(0, xs.min() - m), xs.max() + m); u = np.clip(a[Y, X] * 255, 0, 255).astype(np.uint8); a = a.copy(); a[Y, X] = cv2.inpaint(u, cv2.dilate(r[Y, X].astype(np.uint8), np.ones((int(7 * k) | 1,) * 2)), 5 * k, cv2.INPAINT_TELEA).astype(np.float32) / 255
    q_ = (np.array([-4.901, 16.062, 1.881]) - cam[:3, 3]) @ cam[:3, :3]; f_ = float(d['lens']) / 36 * w / -q_[2]; cx, cy = w / 2 + q_[0] * f_, h / 2 - q_[1] * f_; D = np.hypot(xx - cx, yy - cy) / k; out_ = (is_('red', 'city') | (tag == '')) & (z > 3)
    a = mix(a, hexc('#5C0A12'), out_ * sm(20, 13, D * (1 + .6 * fe))); a = mix(a, RED, out_ * sm(7.4, 5.8, D)); a = mix(a, hexc('#FFC9A8'), out_ * sm(2.8, 1.6, D))

    wid = d['wid'] > 0; v = (d['wnrm'].astype(np.float32) / 127) @ cam[:3, :3]; m = 74 * k; bent = cv2.remap(a, xx + v[..., 0] * m, yy - v[..., 1] * m, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    keep = blur(is_('face', 'eye', 'iris').astype(np.float32), 26 * k) > .25; wid &= ~(keep & (noise(sh, 90 * k, 8) < .60)); wid &= ~is_('wiper')
    hi = v[..., 1] * .7 - v[..., 0] * .7; a = mix(a, bent * .92, blur(wid, 1.1 * k)); a = mix(a, SKYB, wid * sm(.45, .60, hi)); a = mix(a, INK, blur(wid & (hi < -.50), .8 * k))
    # rain between us and the car
    L = np.zeros(sh, np.float32); ph = (RP * 7 + t * (4.2 + 2.5 * RP)); yr = (ph % 1.35) - .25; xr = (RX + np.floor(ph / 1.35) * .377) % 1.1 - .05
    for i in range(230):
        l = RL[i] * h * 1.25; x0, y0 = (xr[i] + yr[i] * .11) * w, yr[i] * h; cv2.line(L, (int(x0), int(y0)), (int(x0 + l * .20), int(y0 + l)), 1.0, max(1, int(RW[i] * k)), cv2.LINE_AA)
    fc = blur(is_('face', 'eye').astype(np.float32), 10 * k); a = mix(a, SKYB, L * (.80 - .72 * fc) * (noise(sh, 30 * k, 6 + sd, 78, 5) > .3))
    a *= (1 + .07 * (noise(sh, 3.2 * k, 9 + sd) - .5) + .06 * (noise(sh, 240 * k, 10) - .5))[..., None]; return np.clip(a, 0, 1)
def one(j):
    f, out, ow, src = j; n = int(os.path.basename(f)[:4]); im = draw(f, dict(np.load(src + '/info.npz')), n / 30).astype(np.float32); im = cv2.resize(im, (ow, ow * 9 // 16), interpolation=cv2.INTER_AREA); cv2.imwrite(f'{out}/{n:04d}.png', (im[..., ::-1] * 255 + .5).astype(np.uint8))
if __name__ == '__main__':
    src, out, ow = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(out, exist_ok=True); fs = sorted(glob.glob(src + '/[0-9]*.npz'))
    from multiprocessing import get_context
    with get_context('fork').Pool(6) as p: p.map(one, [(f, out, ow, src) for f in fs], chunksize=1)
