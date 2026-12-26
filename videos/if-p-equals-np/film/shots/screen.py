"""The note, on the panel it is typed on. A long lens an inch from the glass; the red lamp is a reflection, far behind it."""
import numpy as np
from kit import gl, typeset
from kit.look import drift

W, H = 640, 360          # panel pixels in our piece of screen; one pixel is one unit / 100
SRC = """
uniform sampler2D scr;
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) {
  float t = -ro.z / rd.z;
  if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; vec2 q = p.xy * 100. + vec2(320., 180.);
    vec2 sm = p.xy * 1.7; float g = fbm(sm * vec2(1., 3.) + 4.) , dust = smoothstep(.987, 1., vn(p.xy * 190.)) * step(.80, vn(p.xy * 23.));
    vec3 n = normalize(vec3((vec2(vn(p.xy * 300.), vn(p.xy * 300. + 9.)) - .5) * .010, 1.));
    put(h, t, n, vec3(.0035) + dust * .30, .10 + .10 * smoothstep(.45, .75, g), .042);
    vec3 e = vec3(0); vec2 i = floor(q), f = fract(q);
    if (all(greaterThan(i, vec2(-1))) && i.x < 640. && i.y < 360.) { vec3 c = texelFetch(scr, ivec2(i.x, 359. - i.y), 0).rgb; e = pow(c, vec3(2.2)); }
    float ln = smoothstep(.04, .12, f.y) * smoothstep(.98, .90, f.y); float x = f.x * 3.; int k = int(x); float fx = fract(x);
    float bar = smoothstep(.10, .22, fx) * smoothstep(.95, .83, fx); vec3 m = vec3(k == 0, k == 1, k == 2) * 3.;
    m = vec3(1.0, .0, .0) * m.r + vec3(.04, 1., .03) * m.g + vec3(.03, .10, 1.) * m.b;
    h.emi = (e * P[1] + vec3(.0016, .0019, .0026)) * m * bar * ln * 1.45 * vec3(1., .97, .93); }
  vec3 n2; float t2;   // the room in the glass: a doorway's worth of grey, very far off
  if (rd.z > 0. && box(ro, rd, vec3(-14., 5., 40.), vec3(2.2, 5.0, .1), h.t, t2, n2)) { put(h, t2, n2, vec3(0), 1., 0.); h.emi = vec3(.010, .013, .018) * smoothstep(5.5, 1., abs(ro.y + rd.y * t2 - 5.)); }
}"""
NOTE = ["MSG from LB. To the whitehat", "who is saving our asset,", "you can contact us..."]
TEXT = "\n".join(NOTE)
SIZE, X0, Y0, LEAD = 30, 62, 142, 46
PITCH = 18


def strokes(t0, seed=5):
    """When each key goes down: quick inside a word, slower at a comma, a stop after the full stop."""
    r = np.random.default_rng(seed)
    t, out = t0, []
    for i, c in enumerate(TEXT):
        out.append(t)
        g = r.normal(.082, .020) + (.05 if c == " " else 0) + (.42 if c == "." and TEXT[i - 1] != "." and i < len(TEXT) - 3 else 0) + (.26 if c == "," else 0) + (.10 if c == "\n" else 0)
        t += max(.045, g)
    return out


def panel(text, cursor):
    a = np.zeros((H, W, 3), "f4")
    rows = text.split("\n")
    items = [(c, "screen", SIZE, X0 + i * PITCH, Y0 + j * LEAD, "ls") for j, s in enumerate(rows) for i, c in enumerate(s)]
    a = typeset.subpixels(items, W, H) * .92 if items else a
    if cursor:
        x, y = X0 + len(rows[-1]) * PITCH, Y0 + (len(rows) - 1) * LEAD
        a[y - 24:y + 7, x + 1:x + 16] = 1.
    return (a * 255).astype("u1")


def at(j, i, dy=0):
    """World place of a character cell."""
    return np.array([(X0 + (i + .5) * PITCH - 320) / 100, (180 - (Y0 + j * LEAD - 10 + dy)) / 100, 0.])


class Shot:
    """mode: 'date' or 'note'. The note's keys are at `keys` seconds from the start of the first note shot."""

    def __init__(self, w, h, a):
        self.a = a = dict(a, offset=-a["keys"]) if "keys" in a else a          # keys = the moment the first one goes down
        self.s = gl.Scene(SRC, w, h, {})
        self.k = strokes(0.) if a["mode"] == "note" else None
        self.look = dict(exposure=1.25, bloom=.10, halation=.10, vignette=.5, grain_=.026, lift=(.0008, .0009, .0012))
        self.last = None

    def frame(self, t, dt, spp, n):
        a = self.a; T = min(t + a.get("offset", 0), a.get("stop", 1e9))          # stop: the typing, held at this second
        if a["mode"] == "date":
            s = "JULY 2022"
            k = [a["type_at"] + i * .11 + (.10 if i > 4 else 0) for i in range(len(s))]
            m = sum(T >= x for x in k)
            txt, blink = s[:m], (T % 1.06 < .56) or any(0 <= T - x < .45 for x in k)
        else:
            m = sum(T >= x for x in self.k)
            txt = TEXT[:m]
            blink = (T < self.k[-1] + .4) or ((T - self.k[-1]) % 1.06 < .56)
        if (txt, blink) != self.last:
            self.s.set_tex("scr", panel(txt, blink), nearest=True)
            self.last = (txt, blink)
        rows = txt.split("\n")
        cam, lamp = CAMS[a["cam"]](self, t, T, rows)
        d = drift(t, .010, 3)
        def C(u):
            c, _ = CAMS[a["cam"]](self, u, u + a.get("offset", 0), rows)
            c["pos"] = np.array(c["pos"]) + drift(u, .010, 3)
            return c
        lx, ly, lz, lr, le = lamp
        x = self.s.render(C, t, dt, spp, [((-9, 1.5, .8), .6, (9, 10, 13), None, -1)], [0, 1.0, lx, ly, lz, lr], seed=n)
        on = .82 + .18 * np.cos(2 * np.pi * T / 2.4)        # it breathes; it does not blink here
        c = C(t)
        if a.get("lamp_at"):                                # hold it at a place in the frame, clear of the words
            return gl.lamp_at(x, c, *a["lamp_at"], power=on)
        return gl.lamp(x, c, (lx, ly, -lz), on)


def cursor_x(self, T):
    """Where the lens thinks the cursor is: a second behind the hand, and smooth."""
    i = np.interp(T - .10, self.k, np.arange(len(self.k)))
    return i


def cam_date(self, t, T, rows):
    p = at(0, 4.2 + .10 * t, 6)
    return dict(pos=p + [-.35 + .05 * t, .22, 4.1 - .13 * t], at=p + [.35, .17, 0], fov=31, focus=float(4.12 - .13 * t), ap=.030), (3.2, 2.15, 17, .055, 260)


def cam_follow(self, t, T, rows):
    i = min(cursor_x(self, T), 27)
    p = at(0, max(i, 3.0) - 1.4)
    pos = p + [1.05, -.42, 1.55]
    return dict(pos=pos, at=p + [-.03, .02, 0], fov=33, focus=float(np.linalg.norm(pos - p) * .99), ap=.040), (-6.6, 4.4, 12, .035, 330)


def cam_low(self, t, T, rows):
    k = np.interp(T - .10, self.k, np.arange(len(self.k))) - 29
    p = at(1, np.clip(k, 2, 23) - 2.2)
    pos = p + [-1.15, -.75, 1.35]
    return dict(pos=pos, at=p + [.10, .04, 0], fov=36, focus=float(np.linalg.norm(pos - p)), ap=.046, roll=.05), (10.2, 7.6, 10.5, .035, 300)


def cam_all(self, t, T, rows):
    p = np.array([.02, -.02, 0.])
    z = 5.75 - .05 * t
    return dict(pos=p + [.25 - .02 * t, -.12, z], at=p + [0, 0, 0], fov=33, focus=z, ap=.028), (3.4, 3.9, 15, .055, 330)


def cam_saving(self, t, T, rows):
    p = at(1, 11.2 + 1.9 * t)                                     # along "saving our asset", so near that the pixels show
    pos = p + [.62, -.42, 1.28]
    return dict(pos=pos, at=p + [.06, -.01, 0], fov=36, focus=float(np.linalg.norm(pos - p)), ap=.020, roll=-.06), (-3.2, 2.9, 9., .05, 300)


def cam_hat(self, t, T, rows):
    p = at(0, 23.9 + .10 * t)                                     # "whitehat", and nothing else in focus
    pos = p + [.30 - .05 * t, -.30, 1.62 - .05 * t]
    return dict(pos=pos, at=p + [0, -.02, 0], fov=36, focus=float(np.linalg.norm(pos - p)), ap=.034, roll=-.02), (-3.2, 2.9, 9., .05, 300)


CAMS = dict(hat=cam_hat, saving=cam_saving, date=cam_date, follow=cam_follow, low=cam_low, all=cam_all)
