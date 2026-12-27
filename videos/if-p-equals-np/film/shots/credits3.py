"""The end credits: the title by itself, then what the film was read from, then what it was cut from. Small print on black, one card at a
time, and the lamp, which is last to go. args: card (title, papers, papers2, film), out (when the lamp goes), dur, lamp"""
import numpy as np
from kit.look import grain
from kit.riso import Layer, red

T = lambda s: (s, "print", 74)
B = lambda s: (s, "book", 47)
G = ("", "book", 18)
CARDS = dict(
    title=[("HARVEST", "print", 176)],
    papers=[T("Documents"), G, B("Kurt Gödel to John von Neumann, March 20, 1956"), B("Venona telegram 1699, December 2, 1944: NSA"), B("The note: bitcoin block 743,451, July 3, 2022"), B("Bitcoin research: Milk Sad, Arkham"), B("Harvey and van der Hoeven, 2019"), B("W. Gasarch, P versus NP poll, 2019")],
    papers2=[T("Documents"), G, B("United States v. Approximately 127,271 Bitcoin"), B("E.D.N.Y., 1:25-cv-05745: complaint; document 317"), B("FBI affidavit, United States v. St. Felix, M.D.N.C., 2023"), B("U.S. Department of Justice, September 13, 2024, and August 2025"), B("NSA minimization procedures, section 702, 2024"), B("NSA press release, December 2, 2026"), B("OpenAI and Anthropic, joint statement, December 5, 2026")],
    film=[T("Archive"), G, B("Arlington Hall, about 1943: U.S. Army. Public domain"), B("This Man Is Your Friend: U.S. National Archives. Public domain"), B("The Treasury Story, U.S. Treasury. CC0"), B("Defense Against the Spy, U.S. Department of Defense, 1967. CC0"), B("On Guard! The Story of SAGE, IBM, 1956. Public domain"), B("Operation Cue, U.S. Civil Defense, 1955. Public domain")])


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}; L = Layer(w, h); C = CARDS[a["card"]]; y = 540 - sum(s * 1.55 for *_, s in C) / 2
        for l, f, s in C:
            y += s * 1.55
            if l: L.text(l, f, s, 960, y - s * .45, "ms")
        self.m = L.f()[..., None]
        ink = np.where(self.m[..., 0].max(0) > .02)[0]; edge = w * .05  # a line wider than the title-safe area gets cut off
        assert edge < ink[0] and ink[-1] < w - edge, f"credits card {a['card']}: ink from {ink[0]} to {ink[-1]} of {w}, split its longest line"

    def frame(self, t, dt, spp, n):
        a, w, h = self.a, self.w, self.h; e = float(np.clip(t / .5, 0, 1) * np.clip((a["dur"] - t) / .45, 0, 1)); x = np.full((h, w, 3), .010, "f4") + self.m * e * np.array([.80, .77, .69], "f4"); red(x, *a["lamp"], h / 1080, 1. if t < a.get("out", 1e9) else 0., 5); return (np.clip(x + grain(h, w, .8, n)[..., None] * .010, 0, 1) * 255 + .5).astype("u1")
