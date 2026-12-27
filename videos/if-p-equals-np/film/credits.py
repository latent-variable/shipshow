"""Every source in the cut and what lets us use it. A shot whose source has no entry here stops the build."""
import json
import os
import re

FONTS = {"Old Standard TT": "dates, title, subtitles", "Cutive Mono": "typed paper, drawer cards", "IBM Plex Mono": "the note on the screen", "Courier Prime": "the printed ledger", "Barlow Semi Condensed": "the register's wheels", "Cedarville Cursive": "chalk and handwriting"}



def tidy(s):
    return re.sub(r"\s*\([^()]*show [^()]*\)", "", s)


def made(name, still_only=False):
    """The models behind a generated clip, and their licences, from the record kept beside the clips."""
    for c in json.load(open(os.path.expandvars("$HARVEST_GEN/manifest.json")))["clips"]:
        if os.path.basename(c["file"]) == name:
            r = dict(picture=dict(model=c["still"]["model"], licence=tidy(c["still"].get("license", ""))))
            if c.get("still_edit"):
                r["picture_edit"] = dict(model=c["still_edit"]["model"], note="one still retouched")
            if not still_only:
                r["movement"] = dict(model=c["clip"]["model"], licence=tidy(c["clip"].get("license", "")))
            return r
    raise SystemExit("no model or licence on record for " + name)


def write(cut, out):
    st = json.load(open("data/stills.json"))
    blk = json.load(open("data/block.json"))
    r = []
    def one(id, make, a):
        e = dict(shot=id, made_by=f"shots/{make}.py", licence="original to this film")
        if make == "photo":
            s = st[os.path.basename(a["still"])]
            e.update(source=s["title"], page=s["page"], credit=s["credit"] or s["author"], date=s["shown_date"], shows=s["shows"], licence=s["licence"], note="real photograph or poster, filmed as a print")
        elif make == "ledger":
            e.update(source=f"bitcoin block {blk['block_height']}, 3 July 2022, printed byte for byte; the note is in it", page="https://mempool.space/tx/" + blk["txid"], licence="public ledger data; the picture is original")
        elif make == "screen" and a["mode"] == "note":
            e.update(source="the text of the note, first of its two parts, as sent on 3 July 2022", page="https://mempool.space/tx/" + blk["txid"])
        elif make == "cipher" and a["mode"] in ("page", "pad", "word"):
            e.update(note="random digits; no real telegram is shown or implied")
        elif make == "telegram":
            e.update(source="New York 1699 to Moscow, 2 December 1944, as translated and issued in 1952; NSA's own scan of the declassified page, untouched", page="https://www.nsa.gov/portals/75/documents/news-features/declassified-documents/venona/dated/1944/2dec_manhattan_project_scientists.pdf", licence="US government work, public domain")
        elif make == "desk" and a["mode"] == "doc":
            e.update(source="New York 1699 to Moscow, 2 December 1944, as translated and issued in 1952; in Venona: Soviet Espionage and the American Response 1939-1957 (NSA and CIA, 1996), document 74", page="https://www.cia.gov/resources/csi/static/Venona-Soviet-Espionage-and-the-American-Response-1939-1957.pdf", licence="US government work, public domain; the photograph of it is ours", note="real document, toned as paper")
        elif make in ("desk", "tiles", "pane", "tape", "wall", "plates", "latework"):
            e.update(note="our own paper; the digits, messages and worksheets are made up for the film, and the arithmetic is true")
        elif make in ("handset", "blinds"):
            e.update(note="the companies, names, messages and amounts are invented")
        elif make == "city":
            e.update(source="invented city: a still generated with MOSS text-to-image; the camera is ours", licence="Apache-2.0", **made("city-01.mp4", True))
        elif make == "clause":
            e.update(source="NSA minimization procedures under section 702, dated July 19, 2024, released May 2, 2025; the sentence is quoted, the page is ours", page="https://www.intelligence.gov/assets/documents/702-documents/declassified/2024/2024_Sep_702_Cert_Amended_NSA_Minimization_Procedures_Redacted.pdf", licence="US government work, public domain; the picture is original")
        elif make in ("glide", "night", "still", "cheque", "charcoal", "takes", "mended") and a.get("file", "").startswith("$HARVEST_GEN"):
            n = os.path.basename(a["file"])
            seen = "a drawing made for this film of a moment Meredith Gardner recalled; nobody's likeness, no face shown; " if n.startswith("gardner") else "invented scene, generated for this film; nobody in it is real; "
            e.update(source=seen + n, licence="see picture and movement", **made(a.get("from", n), make == "still"))
        elif make in ("glide", "still", "dawn", "another", "mended", "lastlamp"):
            e.update(source="our own 3D" + (", painted over in oil by our own code" if "move-2" in a["file"] else "") + ", " + os.path.basename(a["file"]))
        elif make in ("robdraw", "robflat", "robclip"):
            e.update(source="our own ink drawing over pictures generated for this film", picture=dict(model="MOSS-Image SFT", licence="Apache-2.0"), note="no real person, place or evidence is shown; told from an FBI affidavit and court records")
            if make == "robclip":
                e["movement"] = dict(model="LTX-2.3 22B", licence="LTX-2 Community License")
        elif make == "stencil":
            e.update(source="NSA press release, December 2, 2026; the sentence is quoted, the steel is ours", page="https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/", licence="US government text; the picture is original")
        elif make == "azulejo":
            e.update(source="OpenAI and Anthropic, joint statement, December 5, 2026; the words are quoted, the tiles are ours")
        elif make == "stairs":
            e.update(source="Coinbase daily candles, BTC-USD, UTC", page="https://api.exchange.coinbase.com/products/BTC-USD/candles")
        elif make == "filing":
            e.update(source="verified complaint in rem, 1:25-cv-05745 (E.D.N.Y.), October 14, 2025, page 2; the page itself, relit", page="https://www.justice.gov/usao-edny/media/1416266/dl", licence="US government work, public domain")
        elif make == "answer":
            e.update(source="the text of the note, first of its two parts, as sent on 3 July 2022", page="https://mempool.space/tx/" + blk["txid"])
        elif make == "sent":
            e.update(note="the message is invented")
        elif make == "sign":
            e.update(source="the first line of the note as sent on 3 July 2022", page="https://mempool.space/tx/" + blk["txid"], licence="public ledger data; the picture is original")
        elif make == "film" and a["file"].startswith("$HARVEST_NOIR"):
            e.update(source="our own 3D, " + os.path.basename(a["file"]))
        elif make == "blackout":
            e.update(source="invented city: a still generated with MOSS text-to-image, its lights put out in our own code; " + os.path.basename(a["file"]), licence="Apache-2.0", **made("city-01.mp4"))
        elif make in ("film", "plate", "reel"):
            lib = json.load(open(os.path.join(os.path.dirname(os.path.expandvars(a["file"])), "library.json")))
            lib = lib if isinstance(lib, list) else lib.get("clips", lib)
            m = [c for c in (lib if isinstance(lib, list) else lib.values()) if os.path.basename(a["file"]) in json.dumps(c)]
            assert m, "no rights record for " + a["file"]
            e.update(source=m[0], licence=m[0]["licence"])
        r.append(e)
    for s in cut.shots:
        a = s.get("args", {})
        if s["make"] == "split":
            for side in ("left", "right"):
                one(s["id"] + " " + side, a[side]["make"], a[side].get("args", {}))
        else:
            one(s["id"], s["make"], a)
    json.dump(dict(film=cut.d["film"].get("title", "HARVEST, cold open"),
        narration="Narration: a blend of Kokoro-82M voices am_michael and am_fenrir (Apache 2.0), performed by Fish Audio Drama 3 (built with Fish Audio). A synthetic voice.",
        music=[dict(file=os.path.basename(m["file"]), source="made for this film with ACE-Step 1.5 XL SFT", licence="MIT, commercial use allowed") for m in cut.d.get("music", [])],
        sound="every effect is synthesized in sound.py; original",
        fonts=[dict(name=k, used_for=v, licence="SIL Open Font License 1.1") for k, v in FONTS.items()], shots=r), open(out, "w"), indent=1)
