"""Double-bridge ant model: choice by Deneubourg's rule ((k+a)^n / ((k+a)^n + (k+b)^n)),
deposit 1 unit per completed bridge crossing, exponential evaporation. Fixed seed, not tuned per outcome.
Vertical layout for the Short: nest at the top, food at the bottom, the short bridge bowing right, the long one left."""
import math
import numpy as np

NEST, FORK, JOIN, FOOD = (240, 150), (240, 230), (240, 600), (240, 676)
CTRL = {"short": (300, 415), "long": (-70, 415)}


def bez(p0, p1, p2, u):
    return ((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
            (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])


def blen(c):
    pts = [bez(FORK, c, JOIN, u) for u in np.linspace(0, 1, 200)]
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


LEN = {b: blen(c) for b, c in CTRL.items()}
STUB = math.dist(NEST, FORK)


def simulate(t0, t1, fps=30, n_ants=70, speed=110.0, k=6.0, n=2.0, evap=25.0, seed=1989):
    rng = np.random.default_rng(seed)
    dt = 1.0 / fps
    tau = {"short": 0.0, "long": 0.0}
    ants = []  # dict(stage, branch, d, out)
    frames = []
    spawn_every = 0.25
    t = 0.0
    next_spawn = 0.0
    picks = []
    while t <= t1 - t0 + 1e-9:
        if len(ants) < n_ants and t >= next_spawn:
            ants.append(dict(stage="stub", d=0.0, out=True, branch=None))
            next_spawn += spawn_every
        for a in ants:
            a["d"] += speed * dt
            if a["stage"] == "stub" and a["d"] >= STUB:
                ps = (k + tau["short"]) ** n
                pl = (k + tau["long"]) ** n
                a["branch"] = "short" if rng.random() < ps / (ps + pl) else "long"
                picks.append((t, a["branch"]))
                a["stage"], a["d"] = "bridge", a["d"] - STUB
            elif a["stage"] == "bridge" and a["d"] >= LEN[a["branch"]]:
                tau[a["branch"]] += 1.0
                a["stage"], a["d"] = "stub", a["d"] - LEN[a["branch"]]
                a["stage2"] = True
            if a.get("stage2") and a["stage"] == "stub" and a["d"] >= STUB:
                # reached food or nest: turn around
                a["out"] = not a["out"]
                a["stage2"] = False
                a["d"] = 0.0
                a["stage"] = "stub"
        for b in tau:
            tau[b] *= math.exp(-dt / evap)
        pos = []
        for a in ants:
            if a["stage"] == "stub":
                if a.get("stage2"):
                    # on the far stub after a bridge
                    p0, p1 = (JOIN, FOOD) if a["out"] else (FORK, NEST)
                else:
                    p0, p1 = (NEST, FORK) if a["out"] else (FOOD, JOIN)
                u = min(1, a["d"] / STUB)
                pos.append((p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, 0))
            else:
                u = min(1, a["d"] / LEN[a["branch"]])
                if not a["out"]:
                    u = 1 - u
                x, y = bez(FORK, CTRL[a["branch"]], JOIN, u)
                pos.append((x, y, 1 if a["branch"] == "short" else 2))
        recent = [b for (tt, b) in picks if tt > t - 8]
        share = (sum(1 for b in recent if b == "short") / len(recent)) if recent else 0.5
        frames.append((pos, dict(tau), share))
        t += dt
    return frames
