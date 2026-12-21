"""Legacy reader for archived sample projects. Production builds do not use this module."""
import csv, os

MEDIA = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".gif", ".mp4", ".mov", ".webm", ".mkv", ".wav",
         ".mp3", ".flac", ".ogg", ".m4a", ".svg", ".geojson"}
COLS = ["file", "title", "creator", "source", "url", "licence", "used_as", "notes"]


def read(d):
    p = os.path.join(d, "sources.csv")
    if not os.path.exists(p):
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return [{k: (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]


def template(d):
    p = os.path.join(d, "sources.csv")
    if not os.path.exists(p):
        with open(p, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(COLS)
    return p


def check(d):
    """-> list of (level, message). Media in assets/ with no row."""
    rows = read(d)
    logged = {r.get("file", "") for r in rows}
    out = []
    a = os.path.join(d, "assets")
    if os.path.isdir(a):
        for root, _, files in os.walk(a):
            for fn in sorted(files):
                if os.path.splitext(fn)[1].lower() in MEDIA:
                    rel = os.path.relpath(os.path.join(root, fn), d).replace(os.sep, "/")
                    if rel not in logged and fn not in logged:
                        out.append(("warn", f"{rel} is not in sources.csv"))
    return out


def description(d):
    """The block to paste under the video: one line per source, grouped, attribution where the licence asks."""
    rows = read(d)
    if not rows:
        return ""
    lines = ["Sources and credits:"]
    for r in rows:
        bits = [r.get("title") or r.get("file")]
        if r.get("creator"):
            bits.append(r["creator"])
        if r.get("source"):
            bits.append(r["source"])
        lic = {"public-domain": "public domain", "us-gov": "public domain (US government work)", "cc0": "CC0",
               "cc-by": "CC BY", "cc-by-sa": "CC BY-SA", "own": "made for this film"}.get(r.get("licence", ""), r.get("licence", ""))
        if lic:
            bits.append(lic)
        if r.get("url"):
            bits.append(r["url"])
        lines.append("- " + " · ".join(b for b in bits if b))
    return "\n".join(lines)
