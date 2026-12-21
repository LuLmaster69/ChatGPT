"""Move a film's timing onto a new take of nearly the same script.

Every time in film.json (shot starts, hits, sound cues, audit times) is tied to
the nearest spoken word of the old take, then moved by however far that word
moved in the new take. Words are matched by alignment, so a few changed or
dropped words are fine. Duration grows or shrinks with the end of the speech.

    python3 scripts/retime.py projects/<slug>/film.json OLD.words.json NEW.words.json
"""
import argparse, difflib, json, re


def words(path):
    d = json.load(open(path))
    w = d["words"] if isinstance(d, dict) else d
    return w


def norm(t):
    return re.sub(r"[^\w']", "", t.lower().replace("\u2019", "'"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("film")
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--write", action="store_true", help="save film.json (otherwise only print)")
    a = ap.parse_args()
    f = json.load(open(a.film))
    delay = f.get("delayMs", 0) / 1000
    old, new = words(a.old), words(a.new)
    sm = difflib.SequenceMatcher(a=[norm(w["text"]) for w in old], b=[norm(w["text"]) for w in new], autojunk=False)
    pairs = []
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            pairs.append((blk.a + k, blk.b + k))
    anchors = [(old[i]["start"] + delay, new[j]["start"] + delay) for i, j in pairs]
    anchors += [(old[i]["end"] + delay, new[j]["end"] + delay) for i, j in pairs]
    anchors.sort()
    tail_old, tail_new = old[-1]["end"] + delay, new[-1]["end"] + delay

    def move(t):
        if t >= tail_old:
            return round(t - tail_old + tail_new, 3)
        o, n = min(anchors, key=lambda p: abs(p[0] - t))
        return round(max(0.0, t - o + n), 3)

    log = []
    for s in f["shots"]:
        if s["at"] > 0:
            v = move(s["at"]); log.append((s["kind"], s["at"], v)); s["at"] = v
        for k, t in list(s.get("hits", {}).items()):
            v = move(t); log.append((s["kind"] + "." + k, t, v)); s["hits"][k] = v
    for c in f.get("cues", []):
        end = c["t"] + c.get("duration", 0)
        c["t"] = move(c["t"])
        if "duration" in c:
            c["duration"] = round(max(0.2, move(end) - c["t"]), 3)
    f["audit"] = [move(t) for t in f.get("audit", [])]
    shift = tail_new - tail_old
    f["duration"] = int(round(f["duration"] + shift)) if abs(shift) > 0.4 else f["duration"]
    for c in f.get("cues", []):
        if "duration" in c:
            c["duration"] = round(min(c["duration"], f["duration"] - c["t"]), 3)
    for row in log:
        print("%-18s %7.2f -> %7.2f" % row)
    print("speech end", round(tail_old, 2), "->", round(tail_new, 2), "duration", f["duration"])
    if a.write:
        json.dump(f, open(a.film, "w"), indent=2)


if __name__ == "__main__":
    main()
