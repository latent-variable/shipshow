"""Two close looks at the archive: SHOT=wire, a barb with the lamp behind it; SHOT=ribs, the wall as stripes under the passing headlights."""
import os; from s1 import *; import s1
def build():
    s1.build()
    if os.environ['SHOT'] != 'wire': return
    bpy.data.objects['Fence'].hide_render = True; w = mat('old wire', (.20, .17, .15), .42, .8, bump=.5, bscale=900, vary=.4); C = []
    for z0, y0, bx in ((3.900, 13.03, -6.150), (3.722, 13.20, -6.31)):
        x = np.linspace(-7.2, -5.2, 900); sag = -.012 * np.sin((x + 7) * 1.4)
        for p in (0, math.pi): C.append((np.c_[x, y0 + .0030 * np.cos(x * 95 + p), z0 + sag + .0030 * np.sin(x * 95 + p)], .0031))          # two strands, twisted
        for b in (bx - .30, bx, bx + .30):
            zc = z0 - .012 * math.sin((b + 7) * 1.4)
            for k, (a0, dx, l0, l1) in enumerate(((.5, -.004, .020, .023), (2.3, .005, .022, .018))):                                                   # two short wires wound round it, four cut points
                a = np.linspace(a0, a0 + 4 * math.pi, 70); r = .0088; q = np.c_[b + dx + (a - a.mean()) * .00085, y0 + r * np.cos(a), zc + r * np.sin(a)]
                def end(i, sg, l, up): d = np.array([sg * .55, -.35, up]); d /= np.linalg.norm(d); return q[i] + np.linspace(0, 1, 14)[1:, None] * d * l + np.linspace(0, 1, 14)[1:, None] ** 2 * np.array([0, 0, -.002])
                e0, e1 = end(0, -1, l0, .9 - 1.7 * k), end(-1, 1, l1, -.8 + 1.7 * k); P = np.r_[e0[::-1], q, e1]; rr = np.full(len(P), .0024); rr[:5] = np.linspace(.0002, .0024, 5); rr[-5:] = rr[:5][::-1]; C.append((P, rr))
    tubes('Wire', C, w, 'fence', 12); area((-6.9, 12.3, 4.5), (-6.2, 13, 3.9), .35, 1.1, (.55, .72, 1.0)); point((-6.45, 13.6, 4.02), .10, (1, .05, .02), .02)
def pose(t):
    s1.pose(t); c = s1.ST['cam']
    if os.environ['SHOT'] == 'wire': c.data.lens = 75; c.data.clip_start = .02; c.matrix_world = Matrix.Identity(4); aim(c, (-6.115, 12.45, 3.845), (-150, 1260, 158), roll=-5)
    else: c.data.lens = 250; c.matrix_world = Matrix.Identity(4); aim(c, (0, 60, 5), (98, 1185, 64))
