"""Fetch the public-domain stills and write down each one's rights record. Slow on purpose: the server asks for it."""
import json, os, re, time
import urllib.parse as p
import urllib.request as u
H = {"User-Agent": "film-research/1.0 (still photographs)"}
T = {"friend.jpg": "File:THIS MAN IS YOUR FRIEND. RUSSIAN - NARA - 515795.jpg", "arlington.jpg": "File:Arlington Hall 1943.jpg", "sis.png": "File:Ann Caracristi (right) at work at SIS.png"}
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
F = os.path.join(D, "stills.json")
out = json.load(open(F)) if os.path.exists(F) else {}
def get(url):
    for k in range(6):
        try:
            return u.urlopen(u.Request(url, headers=H), timeout=60).read()
        except u.HTTPError as e:
            if e.code != 429: raise
            time.sleep(int(e.headers.get("Retry-After") or 0) + 45 * (k + 1))
    raise SystemExit("still refused: " + url)
for f, t in T.items():
    if f in out and os.path.exists(os.path.join(D, f)): continue
    r = json.loads(get("https://commons.wikimedia.org/w/api.php?" + p.urlencode(dict(format="json", action="query", titles=t, prop="imageinfo", iiprop="url|extmetadata"))))
    i = list(r["query"]["pages"].values())[0]["imageinfo"][0]; m = i["extmetadata"]
    S = lambda k: re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", m.get(k, {}).get("value", "")))[:300].strip()
    time.sleep(8)
    open(os.path.join(D, f), "wb").write(get(i["url"].split("?")[0]))
    out[f] = {"title": t[5:], "page": "https://commons.wikimedia.org/wiki/" + t.replace(" ", "_"), "licence": S("LicenseShortName"), "credit": S("Credit"), "author": S("Artist"), "about": S("ImageDescription"), "date": S("DateTimeOriginal")}
    json.dump(out, open(F, "w"), indent=1); print(f, out[f], flush=True); time.sleep(8)
