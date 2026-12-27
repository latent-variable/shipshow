"""The robbery, objects: a drawn plate (a generated still put through the ink, see shots/robclip.py) with one thing on it that is ours and moves on a word. Times are seconds from the shot's start.
mode 'inbox'   a kitchen, a screen that wakes by itself and is read by nobody. args: wake, go, dur
mode 'goods'   a shop counter, two shadows: a clipboard and a vest. args: clip, vest, dur
mode 'handle'  the door from inside. args: shade (somebody stands against the light), turn [t0, t1], dur
mode 'rings'   a phone on a desk; the voice crosses everything, and at `knows` what it has touched turns orange. args: speak, knows, dur
mode 'login'   dots in a field. args: dots, dur
mode 'code'    six digits on a phone in a glove. args: digits, dur
mode 'card'    a blank card goes under a scanner's light. args: slide, scan [t0, t1], man, dur
mode 'pair'    two men from behind, one light; it goes from the first to the second. args: other, dur
mode 'tally'   the wall of shots/charcoal.py, forty-seven, and then nearly four more. args: from, to, more, dur
lamp [x, y] in 1920 x 1080. The stills are in $HARVEST_ROB"""
import os
import cv2
import numpy as np
from kit.look import grain
from kit.riso import Layer, red
from shots import robink as I
from shots.robclip import Shot as Clip

SRC = os.environ.get("HARVEST_ROB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "robbery", "src"))
quad = lambda *p: np.float32(p)


def lay(size, src, q, w, h):
    """A flat drawing onto four corners in the page. Returns it and its mask, in frame pixels."""
    sh, sw = src.shape[:2]; k = w / 1920; M = cv2.getPerspectiveTransform(quad((0, 0), (sw, 0), (sw, sh), (0, sh)), np.float32(q) * k)
    return cv2.warpPerspective(src.astype("f4"), M, (w, h), flags=cv2.INTER_AREA), cv2.warpPerspective(np.ones((sh, sw), "f4"), M, (w, h))


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}; self.k = h / 1080; self.m = m = a["mode"]; y, x = np.mgrid[0:h, 0:w].astype("f4"); self.x, self.y = x / self.k, y / self.k
        plate = dict(inbox=("laptop", dict(gain=(5., 1.6), gamma=1.5)), goods=("till", dict(gain=(2.4, 2.2), gamma=1.5)), handle=("handle", dict(gain=(9., 6.), gamma=1.35)), rings=("phone", dict(gain=(1, 1), warmth=9.)), code=("hold", dict(gain=(5., 1.6), gamma=1.35))).get(m)
        if plate:
            c = Clip(1920, 1080, dict(file=f"{SRC}/{plate[0]}-image.png", **plate[1])); self.C, self.W, self.l = (q.astype("f4") for q in c.split(c.still))
        if m == "goods": self.things()
        if m == "tally": from shots.charcoal import Shot as T; self.T = T(w, h, dict(mode="tally", dur=a["dur"], to=a["to"], lamp=[-400, -400], **{"from": a["from"]}))
        if m == "card": self.card_()

    def frame(self, t, dt, spp, n):
        if self.m == "tally": return self.tally(t, dt, spp, n)
        k = self.k; sd = I.boil(n); x = getattr(self, self.m)(t, sd); x = I.paper(x, sd, k)
        if self.a.get("lamp"): I.lamp(x, *self.a["lamp"], k)
        return I.out(x)

    def view(self, *f, z=(.5, .5, 1.), rot=0.):
        """The plate in the frame: centre and share of its width."""
        q = self.w / 1920 / z[2]; M = cv2.getRotationMatrix2D((z[0] * 1920, z[1] * 1080), rot, q); M[:, 2] += (self.w / 2 - z[0] * 1920, self.h / 2 - z[1] * 1080); self.M = M
        return [cv2.warpAffine(p.astype("f4"), M, (self.w, self.h), flags=cv2.INTER_AREA if q < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) for p in f]

    def draw(self, C, W, sd, l=None, dry=.5, soft=1.2, cools=I.COOL):
        k = self.k; x = I.paint(I.blur(C, soft * k), I.blur(W, soft * k), sd, k, dry, cools)
        if l is not None: d = I.blur(l, 1.6 * k) - I.blur(l, 4.5 * k); x = I.mix(x, I.INK, np.clip(I.sm(.016, .045, -d) * (.4 + .9 * I.noise(C.shape, 20 * k, 5 + sd)), 0, 1))
        return x

    # ---- the inbox
    def inbox(self, t, sd):
        a = self.a; on = I.sm(a["wake"], a["wake"] + .07, t); S, T = np.zeros((560, 820), "f4"), np.zeros((560, 820), "f4"); S[:] = 1.25
        row = (t - a["go"]) / .16; cv2.rectangle(S, (0, 0), (820, 52), .22, -1); cv2.rectangle(S, (0, 52), (170, 560), .50, -1)
        for i in range(4): cv2.rectangle(S, (24, 90 + i * 52), (24 + (110, 84, 98, 62)[i], 104 + i * 52), .10, -1)
        for i in range(8):
            y = 66 + i * 62; read = row > i; now = 0 <= row - i < 1 or (i == 7 and row >= 7)
            if now: cv2.rectangle(S, (170, y - 6), (820, y + 52), 0, -1); cv2.rectangle(T, (170, y - 6), (820, y + 52), .55, -1)
            c = 0. if now else (.50 if read else .06); P = T if now else S; e = (190, y + 8, 236, y + 38); cv2.rectangle(P, e[:2], e[2:], c, 3 if read and not now else -1)
            if now: cv2.fillPoly(P, [np.int32([(190, y + 8), (213, y - 12), (236, y + 8)])], c)
            else: cv2.polylines(P, [np.int32([(190, y + 8), (213, y + 26), (236, y + 8)])], False, .95 if not read else c, 3)
            r = np.random.default_rng(i); u = 256 + int(r.integers(90, 170)); cv2.rectangle(P, (256, y + 14), (u, y + 30), c, -1); cv2.rectangle(P, (u + 26, y + 14), (int(r.integers(620, 790)), y + 30), c if not read else .66, -1)
        q = quad((833, 451), (1092, 451), (1092, 613), (833, 613)); C, W = self.C.copy(), self.W.copy(); s, m = lay(None, S, q, 1920, 1080); o, _ = lay(None, T, q, 1920, 1080)
        room = .03 + .97 * on; gl = np.exp(-(((np.mgrid[0:1080, 0:1920][1] - 963) / 330.) ** 2 + ((np.mgrid[0:1080, 0:1920][0] - 560) / 190.) ** 2)).astype("f4"); yy, xx = np.mgrid[0:1080, 0:1920]; gl *= ~((xx > 706) & (xx < 802) & (yy > 536) & (yy < 640)); left = xx < 262; C = np.where(left, C, C * room + gl * .10 * on); C = C * (1 - m) + (s * on + .012) * m; W = W * (1 - m) + o * m * on
        u = t / a["dur"]; C, W = self.view(C, W, z=(.500 + .004 * u, .496, .40 - .05 * u), rot=-3.5); return self.draw(C, W, sd, None, soft=1.)

    def figure(self, name, x, y, z, ang=0, flip=False):
        """Somebody, as a flat shape: the top of his head at x, y in the 1920 x 1080 page."""
        q = cv2.resize(cv2.imread(f"{SRC}/{name}-image.png"), (1920, 1080), interpolation=cv2.INTER_AREA); q = q[:, ::-1] if flip else q; m = (cv2.GaussianBlur(q, (0, 0), 1.5).max(2) < 100).astype("u1"); f, L, S, _ = cv2.connectedComponentsWithStats(m); m = (L == 1 + int(S[1:, 4].argmax())).astype("f4"); m = np.vstack([m, np.repeat(m[-1:], 700, 0)])
        top = int(np.nonzero(m.any(1))[0][0]); cx = np.nonzero(m[top + 70])[0].mean(); M = cv2.getRotationMatrix2D((float(cx), float(top)), ang, z); M[:, 2] += (x - cx, y - top); return cv2.warpAffine(m, M, (1920, 1080), flags=cv2.INTER_AREA)

    # ---- the counter
    def things(self):
        self.o = {}; self.bare, self.lbare = self.C, self.l; self.men = np.maximum(self.figure("shade", 560, 470, 1.55, -7), self.figure("shade2", 1130, 250, 1.40, 9, True))
        for n in ("clip", "vest"):
            c = Clip(1920, 1080, dict(file=f"{SRC}/{n}-image.png", gain=(1.5, .95), gamma=1.5)); C, W, l = c.split(c.still); v = c.still.max(2) / 255; m = (cv2.GaussianBlur(v, (0, 0), 3) > dict(clip=.28, vest=.07)[n]).astype("u1"); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((41, 41), "u1")); f, L, S, _ = cv2.connectedComponentsWithStats(m); j = 1 + int(S[1:, 4].argmax()); cs, _ = cv2.findContours((L == j).astype("u1"), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m = cv2.drawContours(np.zeros_like(m), cs, -1, 1, -1)
            x, y, bw, bh = S[j, :4]; self.o[n] = (C, W, l, m.astype("f4"), (x + bw / 2, y + bh / 2), bh)

    def goods(self, t, sd):
        a = self.a; W = self.W.copy(); v = 1 - (1 - np.clip((t - .15) / .9, 0, 1)) ** 3; sh = lambda q, f=0: cv2.warpAffine(q, np.float32([[1, 0, -260 * (1 - v)], [0, 1, 1000 * (1 - v)]]), (1920, 1080), borderValue=f)          # they come up to the counter
        M0 = cv2.GaussianBlur(sh(self.men), (0, 0), 1.2); C = self.bare * (1 - M0) + .004 * M0; l = self.lbare * (1 - M0) + .02 * M0
        C0 = C.copy()
        for n, at, (cx, cy), H, ang, frm in (("clip", a["clip"], (905, 610), 640, -14, (500, -760)), ("vest", a["vest"], (690, 640), 640, 22, (-620, -900))):
            u = float(np.clip((t - at) / .20 + 1, 0, 1)); u = u * u
            if u <= 0: continue
            o = self.o[n]; b = .02 * np.exp(-max(t - at, 0) * 14) * np.sin(max(t - at, 0) * 50); z = H / o[5] * (1.55 - .55 * u + b); px, py = cx + frm[0] * (1 - u), cy + frm[1] * (1 - u); M = cv2.getRotationMatrix2D(o[4], ang + 30 * (1 - u), z); M[:, 2] += (px - o[4][0], py - o[4][1]); g = lambda q, dx=0, dy=0: cv2.warpAffine(q, M + np.float32([[0, 0, dx], [0, 0, dy]]), (1920, 1080), flags=cv2.INTER_AREA)
            s = g(o[3], 16 + 220 * (1 - u), 20 + 260 * (1 - u)); s = cv2.GaussianBlur(s, (0, 0), 1.5 + 14 * (1 - u)); C *= 1 - .96 * s; W *= 1 - .96 * s; m = g(o[3]); men = I.sm(.02, .07, cv2.GaussianBlur(C0, (0, 0), 3)); lit = .22 + .78 * np.maximum(men, 1 - u)          # their shadows fall over the goods as well
            fl = 1.; C = C * (1 - m) + g(o[0]) * lit * fl * m; W = W * (1 - m) + g(o[1]) * lit * m
            if n == "vest": band = g(((o[1] < .02) & (o[2] > .35)).astype("f4")) * m; glow = np.exp(-max(t - at - .25, 0) * 2.2) if t > at else 0; W = np.maximum(W, band * (glow > .3) * .95 * (.45 + .55 * lit)); C = C * (1 - band * (glow > .3))
            l = l * (1 - m) + g(o[2]) * m
        u = t / a["dur"]; C, W, l = self.view(C, W, l, z=(.45, .535, .90 - .05 * u), rot=2 - 1.5 * u); return self.draw(C, W, sd, l)

    # ---- the handle
    def handle(self, t, sd):
        a = self.a; C, W, l = self.C, self.W, self.l; y, x = np.mgrid[0:1080, 0:1920].astype("f4"); t0, t1 = a["turn"]; u = np.clip((t - t0) / (t1 - t0), 0, 1); q = .30 * I.ease(u / .3) + .12 * I.ease((u - .42) / .12) + .58 * I.ease((u - .62) / .38); an = -24 * q          # it goes down, stops, and goes on
        px, py = 1212., 505.; m = np.zeros((1080, 1920), "f4"); cv2.fillPoly(m, [np.int32([(973, 498), (1090, 493), (1178, 489), (1196, 479), (1215, 474), (1240, 484), (1249, 505), (1240, 527), (1218, 533), (1196, 527), (1182, 519), (1090, 520), (973, 518)])], 1); m = cv2.GaussianBlur(m, (0, 0), 1.5); out = []; W = m * np.clip(l * 5.5 - .5, 0, 1) * .8          # what little warmth there is in the room is on the lever
        M = cv2.getRotationMatrix2D((px, py), -an, 1.)
        for p in (C, W, l):
            g = p.copy(); f = np.where(x < 1128, p[540:546].mean(0)[None], np.where(x < 1158, p[532:538].mean(0)[None], p[534:538].mean(0)[None])); g = g * (1 - m) + f * m; mm = cv2.warpAffine(m, M, (1920, 1080)); sh = cv2.GaussianBlur(np.roll(np.roll(mm, 16, 0), -10, 1), (0, 0), 3); g = g * (1 - .75 * sh); out.append(g * (1 - mm) + cv2.warpAffine(p, M, (1920, 1080), flags=cv2.INTER_CUBIC) * mm)
        C, W, l = out; strip = I.sm(1290, 1293, x) * (1 - I.sm(1307, 1310, x)); s = I.ease((t - a["shade"]) / .7); body = s * I.sm(330 - 40 * s, 420 - 40 * s, y + 10 * np.sin(t * .9)); C = C * (1 - .97 * strip * body) + strip * (1 - body) * .55; C = C * (1 - .5 * s * (strip < .5) * I.sm(990, 1290, x))
        C = C + .030 * I.sm(780, 1290, x) * (x < 1292)
        z = t / a["dur"]; C, W, l = self.view(C, W, l, z=(.592 + .01 * z, .468, .56 - .09 * z), rot=2.); return self.draw(C, W, sd, l * 1.6)

    # ---- the voice
    def rings(self, t, sd):
        a = self.a; C = np.clip(self.l * 2.3, 0, 1) ** 1.35; y, x = np.mgrid[0:1080, 0:1920].astype("f4"); C = C * 1.
        cv2.fillPoly(C, [np.int32([(1512, 300), (1655, 212), (1890, 398), (1745, 552)])], .015)                                  # nothing in the frame
        q = quad((873, 415), (1035, 414), (1037, 730), (870, 730)); scr = np.full((540, 262), 1.25, "f4"); amp = np.abs(np.sin(t * 9.1) * .6 + np.sin(t * 23.7) * .4) * (t > a["speak"])
        for i in range(9): e = np.abs(np.sin(t * 13 + i * 1.7) * np.cos(t * 5.1 + i)) * (t > a["speak"]) + .05; hh = int(6 + 88 * e * np.exp(-((i - 4) / 2.6) ** 2)); cv2.rectangle(scr, (40 + i * 21, 230 - hh), (51 + i * 21, 230 + hh), .0, -1)
        cv2.circle(scr, (131, 455), 34, .0, -1); s, _ = lay(None, scr, q, 1920, 1080); rd = np.zeros((540, 262), 'f4'); cv2.rectangle(rd, (30, 0), (232, 540), 1, -1); cv2.rectangle(rd, (0, 30), (262, 510), 1, -1); [cv2.circle(rd, c_, 30, 1, -1) for c_ in ((30, 30), (231, 30), (30, 509), (231, 509))]; m, _ = lay(None, rd, q, 1920, 1080); C = C * (1 - m) + s * m; X, Y = (x - 953) / .62, (y - 572) / .51; X = np.where(np.abs(X) > 131, np.sign(X) * (np.abs(X) - 100), X * .24); Y = np.where(np.abs(Y) > 309, np.sign(Y) * (np.abs(Y) - 278), Y * .10); r = (np.abs(X) ** 2.6 + np.abs(Y) ** 2.6) ** (1 / 2.6) + 9 * (self.l - .15)          # rings leave the phone as a rounded box and lean on what they cross
        R = np.zeros_like(C); v = 330.; T0 = a["speak"]; i = 0
        while T0 + i * .48 < t:
            d = (t - T0 - i * .48) * v; g = .45 + .55 * abs(np.sin(i * 2.3)); wd = (5 + 11 * g) * (1 + d / 900); R = np.maximum(R, np.clip(1.5 - np.abs(r - d) / wd, 0, 1) * (d > 34) * (.55 + .4 * g)); i += 1
        out = 1 - m; front = I.ease((t - a["knows"]) / 1.0) * 1250; F = I.sm(front, front - 40, r) if t > a["knows"] else np.zeros_like(C); lift = .05 + 1.5 * C
        cold = C + R * out * (.16 + .55 * C); warm = (C * 1.7 + .13 + R * .75) * F * out; cold = cold * (1 - F * out)
        u = t / a["dur"]; cold, warm, l = self.view(cold, warm, self.l * out, z=(.505, .485, .78 - .05 * u), rot=5 - 1.5 * u); return self.draw(cold, warm, sd, l * 1.2)

    # ---- what it wants
    def login(self, t, sd):
        a = self.a; w, h, k = self.w, self.h, self.k; L = lambda: np.zeros((620, 1700), "f4"); C, W = L(), L(); C[:] = .055
        cv2.rectangle(C, (60, 60), (1640, 270), .55, 10); cv2.rectangle(C, (66, 66), (1634, 264), .015, -1); n = int(np.clip((t - a["dots"]) / .105 + 1, 0, 11)) if t >= a["dots"] else 0
        for i in range(n): u = np.clip((t - a["dots"] - i * .105) / .08, 0, 1); cv2.circle(W, (160 + i * 128, 165), int(40 * (1.5 - .5 * u)), .85, -1, cv2.LINE_AA); cv2.circle(C, (160 + i * 128, 165), int(44 * (1.5 - .5 * u)), 0, -1, cv2.LINE_AA)
        if n < 11 and int(t * 2.2) % 2 == 0: cv2.rectangle(C, (112 + n * 128, 105), (124 + n * 128, 225), .9, -1)
        for i in range(6): cv2.rectangle(C, (60 + i * 268, 350), (60 + i * 268 + 240, 575), .30, 8); cv2.rectangle(C, (66 + i * 268, 356), (54 + i * 268 + 240, 569), .015, -1)
        z = 1.06 + .05 * t / a["dur"]; q = (quad((190, 300), (1800, 120), (1770, 800), (230, 850)) - (960, 540)) * z + (960, 540); C, m = lay(None, C, q, w, h); W, _ = lay(None, W, q, w, h)
        glow = np.exp(-((self.x - 960) / 1000) ** 2 - ((self.y - 480) / 520) ** 2); C = np.maximum(C, 0) + .05 * glow * (1 - m) + .03 * glow; return self.draw(C, W, sd, soft=.9)

    def code(self, t, sd):
        a = self.a; C, W = self.C.copy(), self.W.copy(); S = Layer(600, 1080); S.u = 1.; Q = Layer(600, 1080); Q.u = 1.; q = quad((738, 96), (1156, 96), (1160, 962), (734, 962)); on = 0
        for i, c in enumerate("407193"):
            u = (t - a["digits"] - i * a.get("every", .13)) / .07; X, Y = 116 + (i % 3) * 184, 385 + (i // 3) * 330
            if u > 0: Q.text(c, "wheel", 330 * (1 + .35 * max(0, 1 - u)), X, Y, "mm"); on = i + 1
            else: S.rect(X - 66, Y + 128, 132, 12, 0, 150)
        s, m = lay(None, S.f(), q, 1920, 1080); g, _ = lay(None, Q.f(), q, 1920, 1080); C = C * (1 - m * .9) + (s * .5) * m; C = np.maximum(C, m * .042); C = C * (1 - g); W = W * (1 - m) + g * .82; y, x = np.mgrid[0:1080, 0:1920].astype("f4"); out = 1 - m
        W += out * np.clip(C - .05, 0, 1) * 1.2 * on / 6 * np.exp(-(np.abs(x - 948) - 200).clip(0) / 160); u = t / a["dur"]; C, W = self.view(C, W, z=(.51, .50, .90 - .05 * u), rot=-3); return self.draw(C, W, sd, None)

    # ---- the card
    def card_(self):
        S, P, B, V = (Layer(1720, 1080) for _ in range(4)); [setattr(q, "u", 1.) for q in (S, P, B, V)]; S.rect(0, 0, 1720, 1080, 70); P.rect(110, 250, 560, 700, 26)
        man = np.array([(0, 0)]); x0, y0 = 390, 560; M = Layer(1720, 1080); M.u = 1.; M.disc(x0, y0 - 60, 112, ry=140).rect(x0 - 62, y0 + 20, 124, 170).poly([(x0 - 62, y0 + 120), (x0 - 215, y0 + 200), (x0 - 262, y0 + 400), (x0 + 262, y0 + 400), (x0 + 215, y0 + 200), (x0 + 62, y0 + 120)]); cv2.ellipse(M.a, (x0, y0 - 92), (124, 118), 0, 180, 360, 255, -1); M.a[950:] = 0; self.man = M.f() * P.f()
        for i, (l, hh) in enumerate(((760, 60), (520, 34), (640, 34), (430, 34), (700, 34))): B.rect(760, 300 + i * 118 + (0 if i == 0 else 30), l, hh, 0)
        B.rect(0, 70, 1720, 96); V.poly([(x0 - 175, y0 + 178), (x0 - 105, y0 + 150), (x0 - 78, y0 + 300), (x0 - 146, y0 + 300)]).poly([(x0 + 175, y0 + 178), (x0 + 105, y0 + 150), (x0 + 78, y0 + 300), (x0 + 146, y0 + 300)]).rect(x0 - 262, y0 + 258, 524, 58); self.v = V.f() * self.man; w = Layer(1720, 1080); w.u = 1.
        for j in range(9): w.line([(x, 640 + j * 26 + 60 * np.sin(x / 150 + j * .22)) for x in range(720, 1690, 16)], 4)
        self.S, self.P, self.B, self.G = S.f(), P.f(), B.f(), w.f()

    def card(self, t, sd):
        a = self.a; k = self.k; x, y = self.x, self.y; u = I.ease((t - a["slide"]) / .55); s0, s1 = a["scan"]; b = np.clip((t - s0) / (s1 - s0), 0, 1); on = I.sm(s0 - .12, s0, t); off = 1 - .85 * I.sm(s1, s1 + .25, t); f = I.sm(a["man"], a["man"] + .10, t)
        bx = -150 + 2200 * b; q = quad((430, 250), (1500, 170), (1590, 830), (450, 925)) + np.float32((1500 * (1 - u), -330 * (1 - u))); z = 1 + .07 * t / a["dur"]; q = (q - (960, 540)) * z + (960, 540); L = lambda p: lay(None, p, q, self.w, self.h)[0]; S, P, B, G, M, V = map(L, (self.S, self.P, self.B, self.G, self.man, self.v))
        lx = bx + (y - 540) * -.10; d = x - lx; bar = np.exp(-(d / 26) ** 2) * on * off; halo = np.exp(-np.abs(d) / 230) * on * off; seen = I.sm(40, -60, d) * on          # what the light has been over stays read
        amb = .10 + .10 * np.exp(-((x - 700) / 900) ** 2 - ((y - 300) / 600) ** 2); bed = .018 + .30 * halo + 1.2 * bar + .030 * (np.abs(((y + x * .075) % 270) - 135) > 132); sh = I.blur(np.roll(np.roll(S, int(26 * k), 0), int(-22 * k), 1), 5 * k); bed = bed * (1 - .9 * sh)
        face = (.13 + .75 * halo + 2. * bar + .16 * seen) * (1 - .78 * B) * (1 - .45 * G * (1 - B)) * (1 - P * .55); C = bed * (1 - S) + face * S; C = C * (1 - M); W = np.zeros_like(C); warm = P * (1 - M) * seen; W += warm * .42; C = C * (1 - warm)
        W += V * f * 1.0; W += f * .13 * np.exp(-((x - 700) / 520) ** 2 - ((y - 640) / 420) ** 2) * (1 - M) * S * (1 - P); return self.draw(C, W, sd, None, soft=.9)

    # ---- the other man
    def pair(self, t, sd):
        """Two men from behind, and one light. It has been on the first; at `other` it goes to the second, and stays there."""
        a = self.a
        if not hasattr(self, "two"): self.two = self.figure("man", 610, 215, 1.62), self.figure("other", 1330, 165, 1.72); self.g = np.mgrid[0:1080, 0:1920].astype("f4")[::-1]
        x, y = self.g; u = I.ease((t - a["other"]) / .42); lx = 610 + 720 * u; A, B = self.two; m = np.maximum(A, B); on = I.sm(0, .12, t); d = np.abs(x - lx - (y - 500) * .10); pool = I.sm(300, 290, d);
        C = .034 + .075 * np.exp(-((x - 960) / 900) ** 2 - ((y - 330) / 430) ** 2); C = C * (1 - m); W = on * pool * (.30 + .62 * np.exp(-((y - 330) / 330) ** 2 - (d / 330) ** 2)) * (1 - m); C = C * (1 - pool * on)
        rim = np.clip(m - cv2.GaussianBlur(cv2.erode(m, np.ones((9, 9), "u1")), (0, 0), 2), 0, 1) * I.sm(400, 280, d) * on; W = np.maximum(W, rim * .95 * (y < 700)); C += rim * 0 + np.clip(m - cv2.erode(m, np.ones((5, 5), "u1")), 0, 1) * .10 * (1 - I.sm(400, 280, d))
        u = t / a["dur"]; C, W = self.view(C, W, z=(.5 + .012 * u, .5, .97 - .06 * u), rot=-1.); return self.draw(C, W, sd, None)

    # ---- the wall
    def tally(self, t, dt, spp, n):
        """charcoal.py's wall with its forty-seven, held; then somebody begins the next."""
        a, T = self.a, self.T; s = self.k; e = .36                    # forty-six months: three strokes, and most of a fourth
        if t > a["more"] and T.done < 47: T.frame(a["to"] + .1, dt, spp, n)
        if t > a["more"]:
            L = Layer(self.w, self.h); g = lambda c: 250 + c * 312
            for i, (p, q, b) in enumerate((((g(4) + 94, 578), (g(4) + 90, 782), 1.), ((g(4) + 136, 584), (g(4) + 141, 776), 1.), ((g(4) - 42, 748), (g(4) + 182, 616), 1.), ((g(4) + 262, 576), (g(4) + 265, 780), .83))):
                u = np.clip((t - a["more"] - i * e) / (e - .08), 0, 1); u = (1 - (1 - u) ** 2) * b
                if u > 0: L.line([p, (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u)], 11)
            keep = T.acc; T.acc = np.maximum(keep, L.f()); x = T.frame(t, dt, spp, n); T.acc = keep
        else: x = T.frame(t, dt, spp, n)
        x = x.astype("f4") / 255; red(x, *a["lamp"], s, .9, 5); return I.out(x)
