"""Review the seconds actually available after a reveal or camera move."""

import re
from math import ceil


def report(f, captions=""):
    rows = []

    def add(kind, t, end, need, text):
        actual = (ceil(end * f["fps"] - 1e-6) - ceil(t * f["fps"] - 1e-6)) / f["fps"]
        rows.append(
            dict(
                kind=kind,
                at=round(t, 3),
                until=round(end, 3),
                available=round(actual, 3),
                suggested=round(need, 2),
                review=actual + 1e-5 < need,
                text=text,
            )
        )

    for i, s in enumerate(f["shots"]):
        cut = f["shots"][i + 1]["at"] if i + 1 < len(f["shots"]) else f["duration"]
        if s["kind"] == "counter":
            add(
                "number", s["land"], cut, 3.5, str(s["value"]) + " " + s.get("unit", "")
            )
        if cut - s["at"] < 3 and not s.get("accent"):
            add("short shot", s["at"], cut, 3, s["kind"])
        for a in s.get("read", []):
            t = a["ready"]
            end = a.get("until", cut)
            if not s["at"] <= t < end <= cut:
                raise ValueError("Reading window outside shot " + s["kind"])
            reason = a.get("type", "text")
            base = {
                "text": 2.5,
                "number": 3.5,
                "comparison": 6,
                "reveal": 3,
                "anticipation": 2,
            }.get(reason, 2.5)
            target = max(base, 0.8 + len(a["text"]) / 13)
            add(reason, t, end, a.get("minimum", target), a["text"])

    def sec(t):
        h, m, s, ms = map(int, re.split("[:,]", t))
        return 3600 * h + 60 * m + s + 0.001 * ms

    if captions:
        for block in re.split(r"\n\s*\n", captions.strip().replace("\r", "")):
            lines = block.splitlines()
            a, b = map(sec, lines[1].split(" --> "))
            words = " ".join(lines[2:])
            add("subtitle", a, b, max(1.25, len(words) / 16), words)
    return rows


def summary(rows):
    warnings = [r for r in rows if r["review"]]
    for r in warnings:
        print(
            "Review {at:6.2f}s  {kind}  {available:.2f}s available / {suggested:.2f}s suggested   {text}".format(
                **r
            )
        )
    print(
        f"{len(rows)} checks, {len(warnings)} to review. Watch the cut at 1x to assess motion and comprehension."
    )
