"""List candidate photographs. Download only an explicitly selected Commons file."""

import time, argparse, html, io, json, re, urllib.parse, urllib.request, hashlib
from pathlib import Path
from PIL import Image, ImageOps

API = "https://commons.wikimedia.org/w/api.php"


def get(url):
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in {
        "commons.wikimedia.org",
        "upload.wikimedia.org",
    }:
        raise ValueError("Use a Commons file title")
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "OrdinaryTimeMachine/2.0 (private editorial research; Python urllib)"
        },
    )
    with urllib.request.urlopen(req, timeout=45) as r:
        data = r.read(50 * 1024**2 + 1)
    if len(data) > 50 * 1024**2:
        raise ValueError("Use a smaller image")
    return data


def plain(t):
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", t)).split())


def file_url(title):
    name = title.removeprefix("File:").replace(" ", "_")
    key = hashlib.md5(name.encode("utf-8")).hexdigest()
    return (
        f"https://upload.wikimedia.org/wikipedia/commons/{key[0]}/{key[:2]}/"
        + urllib.parse.quote(name, safe="")
    )


def fetch(args):
    settings = dict(
        action="query",
        format="json",
        formatversion=2,
        prop="imageinfo",
        iiprop="url|size|mime|extmetadata",
        iiurlwidth=2000,
    )
    if args.query:
        settings.update(
            generator="search",
            gsrsearch=args.query + " filetype:bitmap",
            gsrnamespace=6,
            gsrlimit=10,
        )
    else:
        settings["titles"] = "File:" + args.title.removeprefix("File:")
    for attempt in range(3):
        data = json.loads(get(API + "?" + urllib.parse.urlencode(settings)))
        if (
            "error" not in data
            or "busy" not in str(data["error"]).lower()
            or attempt == 2
        ):
            break
        time.sleep(2 ** (attempt + 1))
    if "error" in data:
        raise RuntimeError(data["error"].get("info"))
    photos = []
    for page in data.get("query", {}).get("pages", []):
        info = page.get("imageinfo", [{}])[0]
        if info.get("mime") not in ("image/jpeg", "image/png", "image/webp"):
            continue
        fields = info.get("extmetadata", {})
        record = {
            k: plain(fields.get(k, {}).get("value", ""))
            for k in (
                "Artist",
                "Credit",
                "LicenseShortName",
                "LicenseUrl",
                "Attribution",
                "DateTimeOriginal",
                "ImageDescription",
                "Restrictions",
            )
        }
        record.update(
            title=page["title"],
            url=info["descriptionurl"],
            original=info["url"],
            width=info["width"],
            height=info["height"],
        )
        photos.append(
            (
                record,
                (
                    info.get("thumburl")
                    if info["width"] > 2000 and info.get("thumburl")
                    else info["url"]
                ),
            )
        )
    if not photos:
        raise ValueError("No suitable image returned")
    return photos


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--query")
    g.add_argument("--title")
    g.add_argument(
        "--direct",
        help="Exact canonical filename, including extension. Credit metadata must be checked manually.",
    )
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    if a.direct:
        title = "File:" + a.direct.removeprefix("File:")
        info = {
            "title": title,
            "url": "https://commons.wikimedia.org/wiki/"
            + urllib.parse.quote(title.replace(" ", "_")),
            "rights": "UNVERIFIED",
        }
        url = file_url(title)
    else:
        photos = fetch(a)
        if a.query:
            print(json.dumps([p[0] for p in photos], indent=2, ensure_ascii=False))
            return
        info, url = photos[0]
    if not a.out or a.out.suffix.lower() != ".jpg":
        ap.error("Specify --out ending in .jpg")
    dest = a.out
    meta = dest.with_suffix(".source.json")
    if dest.exists() or meta.exists():
        raise FileExistsError("Select a fresh output name")
    raw = get(url)
    dest.parent.mkdir(exist_ok=True, parents=True)
    with Image.open(io.BytesIO(raw)) as im:
        if im.width * im.height > 60000000:
            raise ValueError("Image too large")
        image = ImageOps.exif_transpose(im).convert("RGB")
        image.save(dest, quality=95)
    info.update(
        downloaded=url,
        sha256=hashlib.sha256(raw).hexdigest(),
        changes="EXIF orientation applied. Converted to RGB JPEG.",
        verified=False,
    )
    meta.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    print(dest, meta, "Inspect the pixels and date before inclusion.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError) as e:
        raise SystemExit(
            f"Image unavailable. {e}. For a known file use --title or --direct with its exact filename."
        )
