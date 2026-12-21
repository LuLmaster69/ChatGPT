"""Parallel frame rendering to H.264, contact sheets, and the final voice + music mix."""
import math, multiprocessing as mp, os, subprocess, time
import json
import numpy as np
from PIL import Image, ImageDraw
from . import core
from .core import W, H, FPS

TEXT_EVERY = max(1, FPS // 4)       # log on-screen text 4 times a second for QA

_FN = None


def _chunk(args):
    ci, k0, k1, tmp = args
    path = f"{tmp}/seg{ci:03d}.mp4"
    p = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-maxrate", "2200k", "-bufsize", "4400k", "-pix_fmt", "yuv420p",
         "-threads", "1", "-x264-params", f"keyint={FPS * 2}", path], stdin=subprocess.PIPE)
    log = []
    for k in range(k0, k1):
        sample = k % TEXT_EVERY == 0
        core.TEXTLOG = [] if sample else None
        f = _FN(k / FPS, k)
        if sample:
            log.append({"t": round(k / FPS, 3), "k": k, "text": core.TEXTLOG})
        core.TEXTLOG = None
        p.stdin.write(np.ascontiguousarray(f, dtype=np.uint8).tobytes())
    p.stdin.close()
    p.wait()
    json.dump(log, open(f"{tmp}/text{ci:03d}.json", "w"))
    return path


def video(frame_fn, dur, out, tmp, workers=4, chunks=16):
    """frame_fn(t, k) -> HxWx3 uint8."""
    global _FN
    _FN = frame_fn
    os.makedirs(tmp, exist_ok=True)
    n = int(round(dur * FPS))
    b = [round(n * j / chunks) for j in range(chunks + 1)]
    t0 = time.time()
    with mp.get_context("fork").Pool(workers) as pool:
        segs = pool.map(_chunk, [(j, b[j], b[j + 1], tmp) for j in range(chunks)], chunksize=1)
    with open(f"{tmp}/list.txt", "w") as fh:
        fh.writelines(f"file '{s}'\n" for s in segs)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt",
                    "-c", "copy", out], check=True)
    frames = []
    for j in range(chunks):
        frames += json.load(open(f"{tmp}/text{j:03d}.json"))
    json.dump({"design": [core.DW, core.DH], "safe": core.SAFE, "buttons": core.BUTTONS, "frames": frames},
              open(os.path.splitext(out)[0] + ".text.json", "w"))
    return time.time() - t0


def sheet(frame_fn, times, path, cols=4, tw=427):
    global _FN
    _FN = frame_fn
    th = int(tw * H / W)
    with mp.get_context("fork").Pool(4) as pool:
        ims = pool.map(_sheet1, times)
    rows = math.ceil(len(ims) / cols)
    S = Image.new("RGB", (cols * tw, rows * th), (20, 20, 20))
    for j, (im, t) in enumerate(zip(ims, times)):
        im = Image.fromarray(im).resize((tw, th), Image.LANCZOS)
        ImageDraw.Draw(im).text((5, 3), f"{t:.1f}", fill=(255, 255, 0))
        S.paste(im, ((j % cols) * tw, (j // cols) * th))
    S.save(path, quality=85)


def _sheet1(t):
    return _FN(t, int(t * FPS))


def mix(voice, music, out, duck=True, music_gain=1.0, voice_gain=1.0):
    """Old single-bed mix, kept so overnight films still run. New films go through pipeline.mix."""
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from pipeline import mix as PM
    T = []
    if voice and os.path.exists(os.path.splitext(voice)[0] + ".timings.json"):
        T = json.load(open(os.path.splitext(voice)[0] + ".timings.json"))["timings"]
    return PM.mix(voice, {"music": music}, T, out)


def mux(video_path, audio, out, srt=None, dur=None):
    args = ["ffmpeg", "-v", "error", "-y", "-i", video_path, "-i", audio]
    maps = ["-map", "0:v", "-map", "1:a"]
    if srt:
        args += ["-i", srt]
        maps += ["-map", "2:s", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng"]
    args += maps + ["-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart"]
    if dur:
        args += ["-t", f"{dur:.3f}"]
    subprocess.run(args + [out], check=True)


def loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    tail = r[r.rfind("Summary:"):]
    return " ".join(l.strip() for l in tail.splitlines() if l.strip().startswith(("I:", "Peak:", "LRA:")))
