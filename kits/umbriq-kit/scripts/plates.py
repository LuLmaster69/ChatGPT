"""Prepare a local video for exact frame seeking in a scene."""

import argparse
import json
import math
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def prepare(project, name, source, start, seconds, credit=""):
    if not all(re.fullmatch(r"[a-z0-9][a-z0-9-]*", s) for s in [project, name]):
        raise ValueError("Use lowercase project and clip names")
    src = ROOT / "projects" / project
    film = json.loads((src / "film.json").read_text(encoding="utf-8-sig"))
    if not (
        source.is_file()
        and math.isfinite(start)
        and math.isfinite(seconds)
        and start >= 0
        and seconds > 0
    ):
        raise ValueError(
            "Supply a local file, start time, positive duration."
        )
    folder = src / "assets"
    folder.mkdir(exist_ok=True)
    dest = folder / name
    if dest.exists():
        raise ValueError("Choose a new clip name to keep the earlier import.")
    fps = film["fps"]
    target = math.ceil(seconds * fps - 1e-7)
    args = [
        "ffmpeg",
        "-v",
        "error",
        "-nostdin",
        "-ss",
        str(start),
        "-i",
        str(source.resolve()),
        "-map",
        "0:v:0",
        "-an",
        "-sn",
        "-dn",
        "-frames:v",
        str(target),
        "-vf",
        f"fps={fps},scale=iw*sar:ih,setsar=1",
        "-q:v",
        "2",
        "-start_number",
        "0",
    ]
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        base = Path(tmp)
        subprocess.run([*args, str(base / "%06d.jpg")], check=True)
        count = len(list(base.glob("*.jpg")))
        if count != target:
            raise ValueError(
                f"Only {count} of {target} frames available. Shorten the excerpt or change the start."
            )
        info = dict(
            source=source.name,
            start=start,
            count=count,
            fps=fps,
            change="Picture only. Constant frame rate and square pixels.",
        )
        (base / "plate.json").write_text(
            json.dumps(info, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        base.rename(dest)
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project")
    parser.add_argument("name")
    parser.add_argument("source", type=Path)
    parser.add_argument("--start", type=float, default=0)
    parser.add_argument("--seconds", type=float, required=True)
    parser.add_argument("--credit", default="")
    try:
        print(prepare(**vars(parser.parse_args())))
    except (ValueError, OSError, subprocess.CalledProcessError) as ex:
        parser.error(str(ex))
