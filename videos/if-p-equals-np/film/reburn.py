"""python3 reburn.py cut.toml ...    the subtitled version again, from pictures and sound already made (each file is checked to be there)"""
import re
import sys
from kit.cut import Cut
import subs

line = next(l for l in open("build.py").read().splitlines() if l.startswith("    enc = ["))
ns = {"final": True}
exec(line.strip(), ns)
for p in sys.argv[1:]:
    cut = Cut(p); tag = cut.d["film"].get("out", ""); lst = f"cache/list{tag}.txt"
    have = [re.search(r"cache/(.+)-[0-9a-f]{12}\.mkv", l).group(1) for l in open(lst)]
    assert have == [s["id"] for s in cut.shots], p + ": build it first"
    subs.burn(cut, lst, f"cache/mix{tag}.wav", "out/" + (tag or "cold-open") + "-subs.mp4", ns["enc"]); print(p, "subtitled", flush=True)
