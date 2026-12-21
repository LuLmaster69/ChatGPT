"""A precisely centred, north-up map with optional matching Terrarium elevation."""

import argparse, io, json, math, time, urllib.request, concurrent.futures
from pathlib import Path
from PIL import Image


def pixel(lat, lon, z):
    n = 256 * (2**z)
    return (lon + 180) / 360 * n, (
        1 - math.asinh(math.tan(math.radians(lat))) / math.pi
    ) / 2 * n


def fetch(task):
    layer, z, x, y = task
    root = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile"
    url = (
        f"{root}/{z}/{y}/{x}"
        if layer == "sat"
        else f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"
    )
    for attempt in range(3):
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "OrdinaryTimeMachine/2.0 (editorial locator)"},
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                im = Image.open(io.BytesIO(resp.read())).convert("RGB")
            if im.size != (256, 256) or all(lo == hi for lo, hi in im.getextrema()):
                raise ValueError("Empty or invalid tile")
            return x, y, im
        except Exception as e:
            if attempt == 2:
                raise RuntimeError(f"Map tile failed {url} {e}") from e
            time.sleep(1 + attempt)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--lat", type=float, required=True)
    ap.add_argument("--lon", type=float, required=True)
    ap.add_argument("--zoom", type=int, default=13)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--terrain", action="store_true")
    ap.add_argument("--name", default="map")
    a = ap.parse_args()
    if not a.name.replace("-", "").isalnum():
        ap.error("Use a short alphanumeric name")
    if not (-85 <= a.lat <= 85 and -180 <= a.lon <= 180 and 3 <= a.zoom <= 18):
        ap.error("Check coordinates and zoom")
    if a.terrain and a.zoom > 14:
        ap.error("Select zoom 14 or lower for elevation")
    size = 1536
    x, y = pixel(a.lat, a.lon, a.zoom)
    x0, y0 = round(x - size / 2), round(y - size / 2)
    if min(x0, y0) < 0 or max(x0, y0) + size > 256 * (2**a.zoom):
        ap.error(
            "Map crosses a Web Mercator boundary. Move the centre or increase zoom."
        )
    a.out.mkdir(exist_ok=True, parents=True)
    if list(a.out.glob(a.name + ".*")):
        raise FileExistsError("Choose another map name")

    def stitch(layer):
        im = Image.new("RGB", (size, size))
        tasks = [
            (layer, a.zoom, i, j)
            for i in range(x0 // 256, (x0 + size - 1) // 256 + 1)
            for j in range(y0 // 256, (y0 + size - 1) // 256 + 1)
        ]
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            for k, (i, j, tile) in enumerate(pool.map(fetch, tasks), 1):
                im.paste(tile, (i * 256 - x0, j * 256 - y0))
                if k % 10 == 0 or k == len(tasks):
                    print(layer, k, "of", len(tasks), flush=True)
        return im

    meta = dict(
        lat=a.lat,
        lon=a.lon,
        zoom=a.zoom,
        width=size,
        height=size,
        x0=x0,
        y0=y0,
        image=a.name + ".jpg",
        source="Esri World Imagery",
        credit="Check current provider and contributing imagery credits for this location.",
    )
    sat = stitch("sat")
    if a.terrain:
        import numpy as np

        rgb = np.asarray(stitch("dem"), dtype=np.float32)
        m = rgb[:, :, 0] * 256 + rgb[:, :, 1] + rgb[:, :, 2] / 256 - 32768
        dem = m[::6, ::6].astype("<f4")
        meta.update(
            elevation=a.name + ".bin",
            shape=[256, 256],
            encoding="float32 little-endian metres, north to south, 6 px stride",
            terrainSource="Mapzen Terrarium",
        )
        dem.tofile(a.out / meta["elevation"])
    sat.save(a.out / meta["image"], quality=95)
    (a.out / (a.name + ".json")).write_text(
        json.dumps(meta, indent=2), encoding="utf-8"
    )
    print(meta)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError) as e:
        raise SystemExit(
            f"Map unavailable. {e}. Use a checked local map or a labelled schematic."
        )
