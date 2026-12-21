"""Audition the same performance with and without the example sound plan."""
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import sound


def main():
    example = ROOT / "references/examples"
    folder = ROOT / "out/coast-study"
    for name in ("speech", "shore"):
        dest = folder / name
        dest.mkdir(parents=True, exist_ok=True)
        if name == "shore":
            shutil.copyfile(example / "sound-plan.json", dest / "sound-plan.json")
            shutil.copytree(example / "assets", dest / "assets", dirs_exist_ok=True)
        elif (dest / "sound-plan.json").exists():
            raise ValueError("Keep the speech comparison clear of extra cues.")
        sound.ff(["-loglevel", "error", "-i", ROOT / "projects/lighthouse3/voice-edit.flac",
                  "-t", "21.45", "-ar", "48000", "-ac", "1", dest / "excerpt.wav"])
        film = dict(voice="excerpt.wav", delayMs=400, duration=21.9,
                    score=dict(music=0, effects=1, duckDb=3, fade=.15))
        sound.mix(film, dest, dest)
        stats = sound.analyze(dest / "mix.wav")
        print(name, stats["input_i"], "LUFS,", stats["input_tp"], "dBTP")
    print("Compare speech/premix.wav with shore/premix.wav for identical voice gain.")


if __name__ == "__main__":
    main()
