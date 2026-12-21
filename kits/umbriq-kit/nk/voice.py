"""Captions from line timings. The narration itself comes from pipeline/tts.py (Fish Audio web app or a recording)."""


def _fmt(t):
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


def srt(lines, timings, path, maxc=42, hold=1.0):
    """Captions: a long line is split into balanced chunks (no stranded last word), timed by character share;
    each line's last chunk stays up to `hold` s into the pause after it, so short lines are readable."""
    import math
    out, n = [], 1
    for idx, (item, (a, b)) in enumerate(zip(lines, timings)):
        s = (item if isinstance(item, str) else item[0]).replace("\n", " ")
        words = s.split()
        parts = max(1, math.ceil(len(s) / maxc))
        while True:
            target = len(s) / parts
            chunks, cur = [], ""
            for w in words:
                if cur and len(cur) + 1 + len(w) > target * 1.15 and len(chunks) < parts - 1:
                    chunks.append(cur)
                    cur = w
                else:
                    cur = (cur + " " + w).strip()
            if cur:
                chunks.append(cur)
            if all(len(c) <= maxc for c in chunks) or parts > 8:
                break
            parts += 1
        nxt = timings[idx + 1][0] if idx + 1 < len(timings) else b + hold
        end = min(b + hold, nxt - 0.05)
        tot = sum(len(c) for c in chunks)
        t = a
        for j, c in enumerate(chunks):
            d = (b - a) * len(c) / tot
            stop = end if j == len(chunks) - 1 else t + d
            out.append(f"{n}\n{_fmt(t)} --> {_fmt(stop)}\n{c}\n")
            n += 1
            t += d
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
