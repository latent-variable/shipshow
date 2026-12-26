"""Reads the cut list. A time is a number of seconds, or a word: "0-03:hacker -0.2" is two tenths before Fen says it."""
import json
import os
import re
import time
import tomllib

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 30


class Cut:
    def __init__(self, path=None):
        path = path or os.environ.get("CUT", "cut.toml")
        self.d = tomllib.load(open(os.path.join(HERE, path), "rb"))
        for k, v in self.d.get("places", {}).items():
            os.environ.setdefault(k, v)
        self.voice = {}
        for l in self.d["voice"]:
            c = json.load(open(self.path(self.d["film"]["voice"], l["id"] + ".check")))
            ss, slips, late = [[dict(w) for w in s["words"]] for s in c["timing"]["sentences"]], [], 0.
            for i, ws in enumerate(ss):                             # rests = [[1, 0.8]]: hold 0.8 s after his first sentence
                for w in ws:
                    w["at"] += late; w["end"] += late
                for k, r in l.get("rests", []):
                    if k == i + 1:
                        slips.append(((c["timing"]["sentences"][i]["words"][-1]["end"] + c["timing"]["sentences"][i + 1]["words"][0]["at"]) / 2, r)); late += r
            self.voice[l["id"]] = dict(at=self.t(l["at"]), gain=l.get("gain", 0), text=c["text"], words=sum(ss, []), slips=slips, file=self.path(self.d["film"]["voice"], l["id"] + ".wav"))
        self.shots = self.d["shot"]
        for s in self.shots:
            s["f0"] = round(self.t(s["at"]) * FPS)
        self.end = round(self.t(self.d["film"]["end"]) * FPS)
        for a, b in zip(self.shots, self.shots[1:] + [dict(f0=self.end)]):
            a["f1"] = b["f0"]
            assert a["f1"] > a["f0"], a["id"]
            a["args"] = self.when(a.get("args", {}), a["f0"] / FPS)
            if "cap" in a: a["cap"] = self.when(a["cap"], a["f0"] / FPS)          # [["words", from, to], ...]
            f = a["args"].get("file", "")                           # name.mp4 gives way to name-1080.mp4 once that has been finished for a minute
            big = f[:-4] + "-1080.mp4"
            if f.endswith(".mp4") and os.path.exists(os.path.expandvars(big)) and time.time() - os.path.getmtime(os.path.expandvars(big)) > 60:
                a["args"]["file"] = big

    def when(self, x, t0):
        """Inside a shot a word is a time too, counted from the shot's own start."""
        if isinstance(x, dict):
            return {k: self.when(v, t0) for k, v in x.items()}
        if isinstance(x, list):
            return [self.when(v, t0) for v in x]
        if isinstance(x, str) and x.split(":")[0] in self.voice and re.match(r"^[\w-]+:\S", x):
            return round(self.t(x) - t0, 4)
        return x

    @staticmethod
    def path(*p):
        q = os.path.expandvars(os.path.join(*p))
        return q if os.path.isabs(q) else os.path.join(HERE, q)

    def t(self, x):
        if not isinstance(x, str):
            return float(x)
        m = re.match(r"^([\w-]+):([^\s#]+)(?:#(\d+))?\s*([+-]\s*[\d.]+)?$", x)
        v = self.voice[m[1]]
        w = [q for q in v["words"] if re.sub(r"[^\w'-]", "", q["w"]).lower() == m[2].lower()] if m[2] not in ("start", "end") else None
        base = v["words"][0]["at"] if m[2] == "start" else v["words"][-1]["end"] if m[2] == "end" else w[int(m[3] or 1) - 1]["at"]
        return v["at"] + base + float((m[4] or "0").replace(" ", ""))
