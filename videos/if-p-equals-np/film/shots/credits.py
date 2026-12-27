"""The end credits: small print on black, one card at a time, and the lamp, which is last to go. args: card, out (when the lamp goes), dur, lamp"""
import numpy as np
from kit.look import grain
from kit.riso import Layer, red

CARDS = dict(
    voice=[("HARVEST", "print", 150), ("", "book", 40), ("Narration: a blend of Kokoro-82M voices am_michael and am_fenrir (Apache 2.0),", "book", 41), ("performed by Fish Audio Drama 3 (built with Fish Audio). A synthetic voice.", "book", 41), ("", "book", 40), ("Music made for this film with ACE-Step 1.5 XL SFT (MIT)", "book", 41)],
    papers=[("Documents", "print", 66), ("", "book", 14), ("NSA press release, December 2, 2026", "book", 42), ("OpenAI and Anthropic, joint statement, December 5, 2026", "book", 42), ("NSA minimization procedures, section 702, 2024", "book", 42), ("United States v. Approximately 127,271 Bitcoin, 1:25-cv-05745, E.D.N.Y.", "book", 42), ("Venona telegram 1699, December 2, 1944: NSA", "book", 42), ("The note: bitcoin block 743,451, July 3, 2022", "book", 42), ("Bitcoin research: Milk Sad, Arkham", "book", 42), ("Prices: Coinbase daily candles", "book", 42)],
    film=[("Archive", "print", 66), ("", "book", 14), ("Arlington Hall, 1943: U.S. Army. Public domain", "book", 42), ("This Man Is Your Friend: U.S. National Archives. Public domain", "book", 42), ("The Treasury Story, U.S. Treasury. CC0", "book", 42), ("Defense Against the Spy, U.S. Department of Defense, 1967. CC0", "book", 42), ("On Guard! The Story of SAGE, IBM, 1956. Public domain", "book", 42), ("Operation Cue, U.S. Civil Defense, 1955. Public domain", "book", 42)],
    made=[("Every other picture was made for this film.", "print", 60), ("", "book", 14), ("Generated scenes: MOSS-Image SFT (Apache 2.0), one retouched with Qwen-Image 2.1,", "book", 42), ("moved with LTX-2.3 (LTX-2 Community License). Nobody in them is real.", "book", 42), ("", "book", 22), ("Type: Old Standard TT, Cutive Mono, IBM Plex Mono, Courier Prime,", "book", 42), ("Barlow Semi Condensed, Cedarville Cursive (SIL Open Font License 1.1)", "book", 42), ("", "book", 30), ("Made with ShipShow and Blender", "print", 60)])


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}; L = Layer(w, h); C = [(l, f, s * 1.13) for l, f, s in CARDS[a["card"]]]; y = 540 - sum(s * 1.55 for *_, s in C) / 2
        for l, f, s in C: y += s * 1.55; L.text(l, f, s, 960, y - s * .45, "ms") if l else None
        self.m = L.f()[..., None]

    def frame(self, t, dt, spp, n):
        a, w, h = self.a, self.w, self.h; e = float(np.clip(t / .5, 0, 1) * np.clip((a["dur"] - t) / .45, 0, 1)); x = np.full((h, w, 3), .010, "f4") + self.m * e * np.array([.80, .77, .69], "f4"); red(x, *a["lamp"], h / 1080, 1. if t < a.get("out", 1e9) else 0., 5); return (np.clip(x + grain(h, w, .8, n)[..., None] * .010, 0, 1) * 255 + .5).astype("u1")
