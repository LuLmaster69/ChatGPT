"""Print a director's board from a comparison outline. Advice only, no export gate."""
import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.voice import script_plan


def board(plan):
    beats = plan["beats"]
    if not beats:
        raise ValueError("supply at least one beat")
    yield "# " + plan["question"]
    yield "Review references/visual-portfolio.md before choosing techniques. Test the hardest action muted."
    last = None
    elapsed = 0
    for i,b in enumerate(beats):
        cue = b.get("cue","").strip()
        scene = b.get("scene","").strip()
        line = b.get("line","").strip()
        yield f"\n## {elapsed//60:02d}:{elapsed%60:02d} · {b['turn']}"
        if scene:
            query = " ".join([plan["film"], scene, "production still"])
            yield "[Find the shot](https://www.google.com/search?" + urlencode(dict(tbm="isch",q=query)) + ")"
        elif i in (0,len(beats)-1) or not beats[i-1].get("scene"):
            yield "Edit suggestion — bring the film back through a choice or consequence."
        yield f"\n{scene} ↔ {b.get('real','')}"
        yield "\n" + line
        takes = script_plan(line)
        if len(takes) != 1:
            raise ValueError(f"beat {i+1} needs one sample line")
        note, words, gap = takes[0]
        mode = note.partition(",")[0].strip().lower()
        if not mode or mode == last:
            yield "Listen for a repeated delivery. Try changing intention on the pivot."
        last = mode
        yield f"\nSpeech gap {gap:.2f}s under music. On “{cue}” — {b.get('action','')}"
        if not cue or cue.casefold() not in words.casefold():
            yield "Choose a cue word in the take."
        motion = str(b.get("motion") or "").strip()
        action = str(b.get("action") or "").strip()
        if not action or motion.casefold() in {"", "zoom", "pan", "dissolve", "drift", "still", "ken burns"}:
            if b.get("hold_reason"):
                yield "Intentional hold — " + b["hold_reason"]
            else:
                yield "Give the viewer an action beyond a camera move. Try a new participant, a moving prop or a change in the environment."
        if motion:
            yield "Technique — " + motion
        for field, label in (("original", "Original scene"), ("assets", "Build"), ("result", "Visible consequence")):
            if b.get(field):
                yield f"{label} — {b[field]}"
        if scene and not b.get("original") and not b.get("hold_reason"):
            yield "What would an original bystander see or do as a result?"
        if not b.get("insight"):
            yield "What does one story make us reconsider in the other?"
        else:
            yield "\n" + b["insight"]
        elapsed += int(b["seconds"])


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("plan", type=Path)
    args=ap.parse_args()
    print("\n".join(board(json.loads(args.plan.read_text(encoding="utf-8")))))
