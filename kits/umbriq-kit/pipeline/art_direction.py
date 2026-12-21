"""Turn one approved, editable shot brief into a clean still-image prompt."""
import json
import re

GENERIC = re.compile(r"\b(?:masterpiece|ultra[- ]?detailed|award[- ]winning|best quality|"
                     r"cinematic|[48]k|trending on artstation|stunning|"
                     r"hyper[- ]?realistic)\b", re.I)
CREATE = ("subject", "framing", "medium", "detail", "light")
EDIT = ("base", "change", "preserve")
COMMON = ("mode", "firstRead", "aspect", "references", "constraints")


def review_text(text):
    """Suggestions for the operator. No word is banned or silently rewritten."""
    notes = []
    tags = list(dict.fromkeys(m.group(0).lower() for m in GENERIC.finditer(text)))
    if len(tags) >= 2:
        notes.append("Replace stacked praise (" + ", ".join(tags) +
                     ") with the visible action, framing, material and light source.")
    if len(re.findall(r"\b(?:avoid|without|no|never|exclude)\b", text, re.I)) >= 4:
        notes.append("Describe the desired visible result. Keep only essential exclusions.")
    return notes


def compile_brief(text, files):
    """Keep firstRead private for an independent reading of the returned image."""
    brief = json.loads(text)
    if not isinstance(brief, dict) or brief.get("mode") not in ("create", "edit"):
        raise ValueError("Use a create or edit art brief")
    edit = brief["mode"] == "edit"
    fields = EDIT if edit else CREATE
    extra = set(brief) - set(COMMON + fields)
    if extra:
        raise ValueError("Unknown art fields: " + ", ".join(sorted(extra)))
    for key in ("aspect", "firstRead", *fields):
        if not isinstance(brief.get(key), str) or not brief[key].strip():
            raise ValueError(f"Describe {key} in the art brief")
    if not re.fullmatch(r"[1-9]\d{0,3}:[1-9]\d{0,3}", brief["aspect"]):
        raise ValueError("Choose the actual frame ratio, e.g. 9:16")
    names = [p.name for p in files]
    refs = brief.get("references", {})
    if (not isinstance(refs, dict) or set(refs) != set(names)
            or any(not isinstance(role, str) or not role.strip() for role in refs.values())):
        raise ValueError("Give every attached filename one reference role and attach each named file")
    if any(p.suffix.lower() not in (".png", ".webp", ".jpg", ".jpeg") for p in files):
        raise ValueError("Use images for still-image references")
    if not isinstance(brief.get("constraints", ""), str):
        raise ValueError("Use a short string for essential constraints")
    lines = [f'Frame {brief["aspect"]}.']
    if edit:
        if brief["base"] not in names:
            raise ValueError("Attach the base image for a local edit")
        lines += [f'Edit image {names.index(brief["base"])+1} ({brief["base"]}).',
                  'Change only ' + brief["change"], 'Preserve ' + brief["preserve"]]
    else:
        lines.extend(brief[k].strip() for k in CREATE)
    for i, name in enumerate(names):
        lines.append(f"Image {i+1} ({name}) guides {refs[name]}")
    if brief.get("constraints"):
        lines.append(brief["constraints"])
    return "\n".join(lines), brief


def aspect_note(size, aspect):
    w, h = map(int, aspect.split(":"))
    if abs((size[0] / size[1]) / (w/h) - 1) > .025:
        return f"Inspect framing. Requested {aspect}, received {size[0]} × {size[1]}."
