"""Kinetic typography: words appear on (estimated) word timings, laid out in centred blocks.

Markup inside a line:  *word* accent colour,  ^word bigger,  _word smaller/lighter,  | forces a new row.
"""
import math, re
from .core import Canvas, ss, eout, back, clamp, lin


def syllables(w):
    w = re.sub(r"[^a-z0-9]", "", w.lower())
    if not w:
        return 0.5
    if w.isdigit():
        return 1.2 * len(w)
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and n > 1:
        n -= 1
    return max(1, n)


def word_times(text, a, b):
    """Spread words of a spoken line over [a, b] by syllables; commas/periods add a pause."""
    words = [w for w in text.replace("|", " ").split()]
    weights = []
    for w in words:
        k = syllables(w.strip("*^_")) + 0.25
        weights.append(k)
    pauses = [0.6 if re.search(r"[,;:]$", w.strip("*^_")) else 1.0 if re.search(r"[.!?]$", w.strip("*^_")) else 0 for w in words]
    tot = sum(weights) + sum(pauses)
    t, out = a, []
    for w, k, p in zip(words, weights, pauses):
        out.append(t)
        t += (b - a) * (k + p) / tot
    return out


def parse(text):
    rows, cur = [], []
    for tok in text.split():
        if tok == "|":
            rows.append(cur)
            cur = []
            continue
        style = "n"
        if tok.startswith("*") and tok.rstrip(".,!?;:'\"").endswith("*"):
            style, tok = "acc", tok.replace("*", "")
        elif tok.startswith("^"):
            style, tok = "big", tok[1:]
        elif tok.startswith("_"):
            style, tok = "small", tok[1:]
        cur.append((tok, style))
    rows.append(cur)
    return rows


class Block:
    """One on-screen text block for one spoken line."""

    def __init__(self, text, a, b, size=54, width=760, fnt="inter-k", colors=None, y=240, lead=1.15,
                 display=None):
        self.a, self.b = a, b
        self.colors = colors or {"n": "#141414", "acc": "#ff5a1f", "big": "#141414", "small": "#6a6a6a"}
        self.fnt = fnt
        shown = display if display is not None else text
        rows_in = parse(shown)
        times = word_times(text, a, b)
        mult = {"n": 1.0, "acc": 1.0, "big": 1.6, "small": 0.6}
        tmp = Canvas("#ffffff", size=(8, 8))
        # wrap long rows to width
        rows = []
        for r in rows_in:
            line, lw = [], 0
            for w, st in r:
                ww = tmp.tsize(w, size * mult[st], fnt)[0]
                sp = size * 0.28 * mult[st]
                if line and lw + sp + ww > width:
                    rows.append(line)
                    line, lw = [], 0
                line.append((w, st, ww, sp))
                lw += (sp if len(line) > 1 else 0) + ww
            rows.append(line)
        self.items = []
        k = 0
        hs = [max(size * mult[st] for _, st, _, _ in r) if r else size for r in rows]
        total_h = sum(h * lead for h in hs)
        yy = y - total_h / 2
        for r, h in zip(rows, hs):
            lw = sum(ww for _, _, ww, _ in r) + sum(sp for _, _, _, sp in r[1:])
            x = 427 - lw / 2
            for j, (w, st, ww, sp) in enumerate(r):
                if j:
                    x += sp
                ti = times[min(k, len(times) - 1)] if display is None else a + (b - a) * k / max(1, sum(len(q) for q in rows))
                self.items.append(dict(w=w, st=st, x=x + ww / 2, y=yy + h * lead / 2, size=size * mult[st], t=ti))
                x += ww
                k += 1
            yy += h * lead

    def draw(self, c, t, out_t=None, dy_out=-60, style="pop"):
        out = 0.0 if out_t is None else eout(t, out_t, out_t + 0.35)
        if out >= 1:
            return
        for it in self.items:
            u = clamp((t - it["t"] + 0.05) / 0.28)
            if u <= 0:
                continue
            if style == "pop":
                sc = 0.6 + 0.4 * back(t, it["t"] - 0.05, it["t"] + 0.25)
                dy = 14 * (1 - eout(t, it["t"] - 0.05, it["t"] + 0.3))
            else:  # slide
                sc = 1.0
                dy = 30 * (1 - eout(t, it["t"] - 0.05, it["t"] + 0.35))
            a = ss(u, 0, 1) * (1 - out)
            c.text(it["x"], it["y"] + dy + dy_out * out, it["w"], it["size"] * sc, self.fnt,
                   self.colors[it["st"]], a)
