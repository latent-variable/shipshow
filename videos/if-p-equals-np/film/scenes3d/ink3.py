"""Draws the mining hall in ink. ink3.py IN OUT OUTW"""
import sys, os, glob; import ink; from ink import *; import s3num as q
P_ = dict(INK='#04050B', NIGHT='#0A1326', DEEP='#112A52', BLUE='#1E5C90', SKYB='#46A0C8', ICE='#CDF3F4', RUST='#7A2E10', AMBER='#F29A1F', CREAM='#FFE3A0', RED='#FF2A1A', WINE='#5C0A12')
globals().update({k: hexc(v) for k, v in P_.items()})
def proj(p, cam, lens, w, h):
    v = (p - cam[:3, 3]) @ cam[:3, :3]; d = -v[:, 2]; k = lens / 36 * w / np.maximum(d, 1e-3); return v[:, 0] * k + w / 2, h / 2 - v[:, 1] * k, d, k
def draw(src, info, t):
    d = np.load(src); c = d['rgb'].astype(np.float32); h, w = c.shape[:2]; k = w / 1920; z = np.minimum(d['z'], 1e3); nr = d['nrm'].astype(np.float32) / 127; tag = info['tags'][d['id']]; is_ = lambda *a: np.isin(tag, a); cam = d['cam'].astype(np.float32); lens = float(d['lens'])
    sd = int(t * 12)                                              # the hand redraws on twos and a half
    fe = noise((h, w), 6 * k, 1 + sd % 3, 58, 12) - .5; wob = noise((h, w), 50 * k, 7 + sd % 3) - .5
    L = [blur(c[..., i], 1.6 * k) for i in range(3)]; cold, am, top = L; G = [1.0, 1.0, 1.7][q.shot(t)]; dk_ = q.ease(t, q.OFF - .05, q.OFF + .5); am = am * (1 - dk_); cold = cold * (1 - .80 * dk_); top = top * (1 - .72 * dk_)
    def cut(x, lv, f=.55): lv = lv * (1 + f * fe + .4 * wob); return sm(lv * .94, lv * 1.06, x)
    a = np.ones((h, w, 3), np.float32) * INK
    def lay(tags, steps, f=.5):
        nonlocal a
        m = is_(*tags)
        if not m.any(): return
        x = np.ones_like(a) * INK
        for l, lv, col in steps: x = mix(x, col, cut(l, lv, f))
        a = np.where(m[..., None], x, a)
    lay(('machine',), [(top, .030, NIGHT), (top, .09, DEEP), (cold, .07 * G, DEEP), (cold, .22 * G, BLUE), (cold, .8 * G, SKYB), (am, .035, RUST), (am, .10, AMBER), (am, .9, CREAM)])
    lay(('fan', 'rim'), [(top, .016, NIGHT), (top, .045, BLUE * .8), (cold, .08 * G, BLUE), (cold, .40 * G, SKYB), (am, .03, RUST), (am, .09, AMBER)], .3)
    lay(('shelf',), [(top, .020, NIGHT), (cold, .06 * G, DEEP), (cold, .20 * G, SKYB), (cold, 1.0 * G, ICE), (am, .02, RUST), (am, .08, AMBER)], .3)
    lay(('cable',), [(top, .03, DEEP), (cold, .07 * G, BLUE), (am, .02, RUST), (am, .06, AMBER)], .3)
    lay(('floor',), [(cold, .05, NIGHT), (cold, .16, DEEP), (cold, .60, BLUE), (cold, 2.2, SKYB), (am, .06, RUST), (am, .20, AMBER), (am, 1.4, CREAM)], .7)
    lay(('wall', 'truss'), [(cold, .10, NIGHT), (cold, .5, DEEP), (am, .10, RUST)], .4)
    a = np.where((tag == '')[..., None], NIGHT * .8, a)
    # brush lines, thick near and gone far off
    o = np.zeros((h, w), np.float32); idd = d['id'].astype(int)
    for ax in (0, 1):
        s0, s1 = [slice(None)] * 2, [slice(None)] * 2; s0[ax], s1[ax] = slice(0, -1), slice(1, None); s0, s1 = tuple(s0), tuple(s1)
        zz = np.minimum(z[s0], z[s1]); e = (np.abs(z[s0] - z[s1]) / zz > .035) | (idd[s0] != idd[s1]) | ((nr[s0] * nr[s1]).sum(-1) < .6); o[s0] = np.maximum(o[s0], e)
    wt = np.clip(2.6 / z, .0, 1.5) * (.55 + .9 * noise((h, w), 34 * k, 21 + sd % 3)); g = blur(o, 1.35 * k) * 2.3 * wt; a = mix(a, INK, sm(.35, .8, g))
    # one red light each
    on = q.lit(t); x, y, dd, kk = proj(info['led'].astype(np.float32), cam, lens, w, h); ok = (dd > .05) & (x > -80) & (x < w + 80) & (y > -80) & (y < h + 80); far = np.zeros((h, w), np.float32); big = []
    xi, yi = np.clip(x, 0, w - 1).astype(int), np.clip(y, 0, h - 1).astype(int); face = (cam[:3, 3][0] - info['led'][:, 0]) * q.M[:, 3] > 0; vis = ok & face & (z[yi, xi] > dd * .975 - .03)
    r = .0062 * kk
    if q.shot(t) == 2: r[q.LAST] = max(r[q.LAST], 3.4 * k * (.4 + .6 * dk_))
    for i in np.flatnonzero(vis):
        if r[i] < 1.6 * k: far[yi[i], xi[i]] += on[i] * max(.35, r[i] / k)
        else: big.append(i)
    # wet floor: the lights stand on their heads
    mir = info['led'].astype(np.float32).copy(); mir[:, 2] *= -1; mx, my, md, _ = proj(mir, cam, lens, w, h); fl = is_('floor'); m_ok = (md > .2) & (mx > 0) & (mx < w - 1) & (my > 0) & (my < h - 1) & face & (on > 0); rf = np.zeros((h, w), np.float32); j = np.flatnonzero(m_ok); j = j[fl[my[j].astype(int), mx[j].astype(int)]]; rf[my[j].astype(int), mx[j].astype(int)] += np.clip(9 / md[j], .2, 1.6)
    rf = cv2.GaussianBlur(rf, (0, 0), sigmaX=1.1 * k, sigmaY=11 * k) * 34 * k * k * fl; a = mix(a, WINE, sm(.55, .65, rf * (1 + fe))); a = mix(a, RED, sm(1.5, 1.75, rf * (1 + fe)))
    gl = blur(far, 7 * k) * 70 * k * k; a = mix(a, RED, sm(.16, .5, blur(far, 1.5 * k) * 8 * k * k))
    dead = vis & (on == 0)
    for i in big:
        if on[i]:
            R = r[i] * 4.6; x0, x1, y0, y1 = int(max(0, x[i] - R - 2)), int(min(w, x[i] + R + 2)), int(max(0, y[i] - R - 2)), int(min(h, y[i] + R + 2))
            if x1 <= x0 or y1 <= y0: continue
            yy, xx = np.mgrid[y0:y1, x0:x1]; dr = np.hypot(xx - x[i], yy - y[i]) * (1 + .5 * fe[y0:y1, x0:x1]); near = np.abs(z[y0:y1, x0:x1] - dd[i]) < .12 + .1 * dd[i]
            b = a[y0:y1, x0:x1]; b = mix(b, mix(b * .35, RED, .42), ((dr < R) & near).astype(np.float32)); b = mix(b, RED, (dr < r[i] * 1.7).astype(np.float32) * .9); a[y0:y1, x0:x1] = b
        q_ = (float(x[i]), float(y[i])); cv2.circle(a, (int(q_[0] * 16), int(q_[1] * 16)), int((r[i] * 1.35) * 16), tuple(map(float, INK)), -1, cv2.LINE_AA, 4); cv2.circle(a, (int(q_[0] * 16), int(q_[1] * 16)), int(r[i] * 16), tuple(map(float, (RED if on[i] else WINE * .5))), -1, cv2.LINE_AA, 4)
        if on[i]: cv2.circle(a, (int((q_[0] - r[i] * .25) * 16), int((q_[1] - r[i] * .25) * 16)), int(r[i] * .45 * 16), tuple(map(float, CREAM)), -1, cv2.LINE_AA, 4)
    # speed, drawn
    sp = [min(1, t / q.CUT1 * 1.3), max(0, 1 - (t - q.CUT1) / 1.5), max(0, 1 - (t - q.CUT2) / .7)][q.shot(t)]
    if sp > .05:
        g_ = np.random.default_rng(int(t * 30)); S = np.zeros((h, w), np.float32); n = int(70 * sp)
        for _ in range(n):
            if q.shot(t) == 1: yq = g_.uniform(0, h); xq = g_.uniform(-.2, 1) * w; l = g_.uniform(.15, .5) * w * sp; p0, p1 = (xq, yq), (xq + l, yq - l * .158)
            else: an = g_.uniform(0, 6.283); r0 = g_.uniform(.36, .6) * w; r1 = r0 + g_.uniform(.06, .3) * w; p0, p1 = [(w / 2 + rr * np.cos(an), h * .5 + rr * np.sin(an) * .8) for rr in (r0, r1)]
            cv2.line(S, tuple(int(v) for v in p0), tuple(int(v) for v in p1), 1., max(1, int(g_.integers(1, 4) * k)), cv2.LINE_AA)
        a = mix(a, SKYB if q.shot(t) == 1 else INK, S * .75)
    a *= (1 + .07 * (noise((h, w), 1.6 * k, 9 + sd % 4) - .5) + .06 * (noise((h, w), 120 * k, 10) - .5))[..., None]
    return np.clip(a, 0, 1)
def one(j):
    f, out, ow, src = j; n = int(os.path.basename(f)[:4]); im = draw(f, dict(np.load(src + '/info.npz')), n / 30); im = cv2.resize(im.astype(np.float32), (ow, ow * 9 // 16), interpolation=cv2.INTER_AREA); cv2.imwrite(f'{out}/{n:04d}.png', (im[..., ::-1] * 255 + .5).astype(np.uint8))
if __name__ == '__main__':
    src, out, ow = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(out, exist_ok=True); fs = sorted(glob.glob(src + '/[0-9]*.npz'))
    from multiprocessing import get_context
    with get_context('fork').Pool(8) as p: p.map(one, [(f, out, ow, src) for f in fs], chunksize=1)
