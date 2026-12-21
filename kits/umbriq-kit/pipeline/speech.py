"""Text for the ear: the mandatory step between a script and any voice.

Every narration line passes through `prepare()` before it reaches a voice (the channel's Fish Audio web app
or a human narrator). It does three things, in order:

1. Inline overrides. `{written|spoken}` keeps the written form for captions and sends the spoken form to the
   voice, e.g. `{Dvořák|DVOR-zhahk}` or `{2000|two thousand}`.
2. The pronunciation dictionary (`pipeline/lexicon.json`, plus an optional `lexicon.json` in the project).
   Each entry gives a respelling (`say`) that the voice receives and, where known, a reference IPA (`ipa`) for
   checking the take by ear. No engine reads the IPA.
3. Number and abbreviation normalisation: years read as years ("nineteen seventy", "two thousand five",
   "twenty twenty-six"), decades ("the nineteen nineties"), ranges, ordinals, centuries, decimals,
   percentages, currency (dollars, pounds, euros, roubles, tenge), units (km, dB, Hz, °C ...), times,
   common fractions and abbreviations (Dr., St., e.g., c. 1900 ...).

Unexpanded text passes through to the voice engine.

    python3 -m pipeline.speech "In 1970 the 1990s began at 21.6 % and 3 km."
"""
import json, os, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen " \
       "seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
SCALES = [(10 ** 12, "trillion"), (10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")]
ORD_IRREG = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth",
             "nine": "ninth", "twelve": "twelfth"}


# ------------------------------------------------------------------ numbers
def cardinal(n):
    n = int(n)
    if n < 0:
        return "minus " + cardinal(-n)
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("" if n % 10 == 0 else "-" + ONES[n % 10])
    if n < 1000:
        rest = n % 100
        return ONES[n // 100] + " hundred" + ("" if rest == 0 else " and " + cardinal(rest))
    for v, name in SCALES:
        if n >= v:
            head, rest = divmod(n, v)
            tail = "" if rest == 0 else (" and " if rest < 100 else " ") + cardinal(rest)
            return cardinal(head) + " " + name + tail
    return str(n)


def ordinal(n):
    w = cardinal(n)
    head, _, last = w.rpartition("-") if "-" in w.split()[-1] else w.rpartition(" ")
    sep = "-" if "-" in w.split()[-1] else " "
    if last in ORD_IRREG:
        last = ORD_IRREG[last]
    elif last.endswith("y"):
        last = last[:-1] + "ieth"
    else:
        last += "th"
    return (head + sep if head else "") + last


def year(n):
    n = int(n)
    if 2000 <= n <= 2009:
        return "two thousand" + ("" if n == 2000 else " " + cardinal(n - 2000))
    hi, lo = divmod(n, 100)
    if n < 1000:
        return cardinal(n)
    if lo == 0:
        return cardinal(hi) + " hundred"
    if lo < 10:
        return cardinal(hi) + " oh " + cardinal(lo)
    return cardinal(hi) + " " + cardinal(lo)


def decade(n):
    """1990 -> nineteen nineties, 1900 -> nineteen hundreds, 2000 -> two thousands, 2010 -> twenty tens."""
    n = int(n)
    if n % 100 == 0:
        return (cardinal(n // 100) + " hundreds") if n != 2000 else "two thousands"
    w = year(n)
    head, _, last = w.rpartition(" ")
    last = last[:-1] + "ies" if last.endswith("y") else last + "s"
    return head + " " + last


def decimal(s):
    whole, _, frac = s.partition(".")
    w = cardinal(int(whole.replace(",", "") or 0))
    return w + " point " + " ".join(ONES[int(c)] for c in frac) if frac else w


def number(s):
    s = s.replace(",", "")
    return decimal(s) if "." in s else cardinal(int(s))


# ------------------------------------------------------------------ dictionary
def load_lexicon(extra=None):
    lex = json.loads((HERE / "lexicon.json").read_text(encoding="utf-8"))["words"]
    for p in [extra] if extra else []:
        if p and Path(p).exists():
            lex.update(json.loads(Path(p).read_text(encoding="utf-8")).get("words", {}))
    return lex


def _lex_pattern(lex):
    keys = sorted(lex, key=len, reverse=True)
    return re.compile(r"(?<![\w'])(" + "|".join(re.escape(k) for k in keys) + r")(?![\w])",
                      re.IGNORECASE) if keys else None


# ------------------------------------------------------------------ normalisation
YEAR_CUE = r"(?:in|since|by|from|until|till|year|circa|before|after|during|early|late|mid|" \
           r"summer|winter|spring|autumn|fall|january|february|march|april|may|june|july|august|september|" \
           r"october|november|december|the)"
UNITS = {
    "km/h": "kilometres per hour", "mph": "miles per hour", "km²": "square kilometres", "m²": "square metres",
    "km": "kilometres", "cm": "centimetres", "mm": "millimetres", "m": "metres", "kg": "kilograms",
    "g": "grams", "mg": "milligrams", "t": "tonnes", "l": "litres", "ml": "millilitres", "ft": "feet",
    "mi": "miles", "lb": "pounds", "lbs": "pounds", "dB": "decibels", "Hz": "hertz", "kHz": "kilohertz",
    "MHz": "megahertz", "GHz": "gigahertz", "°C": "degrees Celsius", "°F": "degrees Fahrenheit", "°": "degrees",
    "K": "kelvin", "s": "seconds", "ms": "milliseconds", "min": "minutes", "h": "hours", "yr": "years",
    "kW": "kilowatts", "MW": "megawatts", "W": "watts", "V": "volts", "kmh": "kilometres per hour",
}
ONE_UNIT = {"kilometres": "kilometre", "metres": "metre", "centimetres": "centimetre", "millimetres": "millimetre",
            "kilograms": "kilogram", "grams": "gram", "tonnes": "tonne", "litres": "litre", "feet": "foot",
            "miles": "mile", "pounds": "pound", "decibels": "decibel", "degrees": "degree", "seconds": "second",
            "minutes": "minute", "hours": "hour", "years": "year", "watts": "watt", "volts": "volt",
            "kilowatts": "kilowatt", "milligrams": "milligram", "millilitres": "millilitre",
            "milliseconds": "millisecond", "megawatts": "megawatt"}
CURRENCY = {"$": "dollars", "£": "pounds", "€": "euros", "₸": "tenge", "₽": "roubles", "¥": "yen"}
ABBREV = [
    (r"\be\.g\.", "for example"), (r"\bi\.e\.", "that is"), (r"\betc\.", "et cetera"), (r"\bvs\.?", "versus"),
    (r"\bapprox\.", "approximately"), (r"\bDr\.", "Doctor"), (r"\bMr\.", "Mister"), (r"\bMrs\.", "Missus"),
    (r"\bProf\.", "Professor"), (r"\bSt\.(?=\s+[A-Z])", "Saint"), (r"\bMt\.(?=\s+[A-Z])", "Mount"),
    (r"\bNo\.(?=\s*\d)", "number"), (r"\bc\.(?=\s*\d)", "around"), (r"\bca\.(?=\s*\d)", "around"),
    (r"\bkm/h\b", "kilometres per hour"), (r"&", " and "),
]
FRACTIONS = {"1/2": "one half", "1/3": "one third", "2/3": "two thirds", "1/4": "one quarter",
             "3/4": "three quarters", "1/5": "one fifth", "1/10": "one tenth", "½": "one half", "¼": "one quarter",
             "¾": "three quarters", "⅓": "one third", "⅔": "two thirds"}
LETTER_CUE = r"(?:note|key|grade|plan|type|vitamin|section|row|column|option|class|group|point|letter|blood type)"
DASH = "[-–—]"
PLURAL_HINT = re.compile(r"^[a-z]+s$")
NOT_PLURAL = {"is", "was", "has", "this", "its", "as", "us", "does", "says", "plus", "thus", "always", "towards", "whereas", "perhaps"}


def _years(text, notes):
    # decades: 1990s, 1900s, '90s
    text = re.sub(r"\b(1[0-9]|20)([0-9])0['’]?s\b", lambda m: decade(int(m.group(1) + m.group(2) + "0")), text)
    short = {"2": "twenties", "3": "thirties", "4": "forties", "5": "fifties", "6": "sixties", "7": "seventies",
             "8": "eighties", "9": "nineties", "0": "noughties", "1": "tens"}
    text = re.sub(r"(?<![\w])['’]?([0-9])0s\b", lambda m: short[m.group(1)], text)
    # centuries / ordinals: 19th, 21st, 3rd
    text = re.sub(r"\b(\d+)(st|nd|rd|th)\b", lambda m: ordinal(int(m.group(1))), text)
    # year ranges: 1914–1918, 1914-18, 1939 to 1945
    def rng(m):
        a, b = m.group(1), m.group(2)
        if len(b) == 2:
            b = a[:2] + b
        notes.append(f"range {m.group(0)}")
        return f"{year(a)} to {year(b)}"
    text = re.sub(rf"\b(1[0-9]{{3}}|20[0-9]{{2}})\s*{DASH}\s*(1[0-9]{{3}}|20[0-9]{{2}}|[0-9]{{2}})\b(?![.,]\d)", rng, text)
    # era suffixes
    text = re.sub(r"\b(\d{1,4})\s*(BCE|BC|CE|AD)\b", lambda m: f"{year(m.group(1))} {' '.join(m.group(2))}", text)
    text = re.sub(r"\bAD\s*(\d{1,4})\b", lambda m: f"A D {year(m.group(1))}", text)

    def one(m):
        s = m.group(0)
        n = int(s)
        before = text[max(0, m.start() - 14):m.start()].lower()
        after = text[m.end():m.end() + 16]
        nxt = re.match(r"\s*([A-Za-z°%²/]+)", after)
        nxt = nxt.group(1) if nxt else ""
        cue = re.search(rf"\b{YEAR_CUE}\s*$", before) or re.search(r"[‘'(]\s*$", before)
        counted = nxt and (nxt in UNITS or nxt.lower() in UNITS or nxt == "%" or
                           (PLURAL_HINT.match(nxt) and nxt not in NOT_PLURAL))
        if counted or not (1100 <= n <= 2099):
            return cardinal(n)
        if not cue:
            notes.append(f"read {s} as a year (no cue word); write {{{s}|...}} to override")
        return year(n)
    return re.sub(r"(?<![\d.,])\b(1[1-9][0-9]{2}|20[0-9]{2})\b(?![.,]?\d)", one, text)


def _money_units(text):
    def money(m):
        sym, amt, scale = m.group(1), m.group(2), m.group(3)
        words = number(amt) + (" " + scale.lower() if scale else "")
        unit = CURRENCY[sym]
        if amt.replace(",", "") in ("1", "1.0") and not scale:
            unit = unit[:-1] if unit.endswith("s") else unit
        return f"{words} {unit}"
    text = re.sub(r"([$£€₸₽¥])\s?(\d[\d,]*(?:\.\d+)?)(?:\s?(million|billion|trillion|thousand)\b)?", money, text)
    text = re.sub(r"(\d[\d,]*(?:\.\d+)?)\s?(tenge|₸)", lambda m: f"{number(m.group(1))} tenge", text)
    text = re.sub(r"(\d[\d,]*(?:\.\d+)?)\s?%", lambda m: f"{number(m.group(1))} percent", text)
    keys = sorted(UNITS, key=len, reverse=True)
    pat = r"([-−]?\d[\d,]*(?:\.\d+)?)\s?(" + "|".join(re.escape(k) for k in keys) + r")(?![\w])"

    def unit(m):
        amt, u = m.group(1).replace("−", "-"), m.group(2)
        w = UNITS[u]
        if amt in ("1", "-1"):
            w = " ".join(ONE_UNIT.get(x, x) for x in w.split(" ", 1)[:1]) + (" " + w.split(" ", 1)[1]
                                                                               if " " in w else "")
        return f"{number(amt.lstrip('-')) if not amt.startswith('-') else 'minus ' + number(amt[1:])} {w}"
    return re.sub(pat, unit, text)


def _plain_numbers(text):
    for k, v in FRACTIONS.items():
        text = re.sub(rf"(?<![\d/]){re.escape(k)}(?![\d/])", v, text)
    text = re.sub(r"\b(\d{1,2}):(\d{2})\b", lambda m: cardinal(int(m.group(1))) + (
        " o'clock" if m.group(2) == "00" else (" oh " + cardinal(int(m.group(2))) if m.group(2)[0] == "0"
                                               else " " + cardinal(int(m.group(2))))), text)
    text = re.sub(r"(\d+)\s?[x×](?=\s|$)", lambda m: cardinal(int(m.group(1))) + " times", text)
    text = re.sub(r"[-−](\d[\d,]*(?:\.\d+)?)", lambda m: "minus " + number(m.group(1)), text)
    text = re.sub(r"\d[\d,]*\.\d+|\d{1,3}(?:,\d{3})+|\d+", lambda m: number(m.group(0)), text)
    return text


def _letters(text):
    # "note A", "plan B": a single capital letter after a cue word is the letter's name, not the article.
    names = {"A": "ay", "B": "bee", "C": "see", "D": "dee", "E": "ee", "F": "eff", "G": "gee"}
    return re.sub(rf"\b({LETTER_CUE})\s+([A-G])\b(?![\w'])", lambda m: f"{m.group(1)} {names[m.group(2)]}",
                  text, flags=re.IGNORECASE)


def caption_text(line):
    """What the captions and on-screen text show: written halves of {written|spoken}."""
    return re.sub(r"\{([^|{}]*)\|[^{}]*\}", r"\1", split_note(line)[1])


NOTE = re.compile(r"^\s*\[([^\[\]]{1,200})\]\s*")
PAUSE = re.compile(r"^\s*\[pause\s+([0-9]+(?:\.[0-9]+)?)\s*s?\]\s*$", re.I)


def split_note(line):
    """'[slower, lean in on the number] Text.' -> ('slower, lean in on the number', 'Text.').
    The note directs the delivery of that line only. It is never spoken or captioned."""
    m = NOTE.match(line)
    if not m or PAUSE.match(line):
        return "", line.strip()
    return m.group(1).strip(), line[m.end():].strip()


def spoken_lines(text):
    """Script lines without notes, blank lines or pause markers (what the listener hears)."""
    out = []
    for l in text.splitlines():
        if not l.strip() or PAUSE.match(l):
            continue
        t = split_note(l)[1]
        if t:
            out.append(t)
    return out


def prepare(line, lexicon=None):
    """-> (spoken, segments, notes). Lexicon `say` respellings are inlined into `spoken`; `segments` is a list of
    ('text', str) pieces, kept so a caller can see where dictionary words were substituted."""
    lex = lexicon if lexicon is not None else load_lexicon()
    notes = []
    s = re.sub(r"\{[^|{}]*\|([^{}]*)\}", r"\1", split_note(line)[1])
    for pat, rep in ABBREV:
        s = re.sub(pat, rep, s)
    s = _letters(s)
    s = _years(s, notes)
    s = _money_units(s)
    s = _plain_numbers(s)
    s = re.sub(r"\s+", " ", s).strip()
    segs, spoken, pos = [], [], 0
    pat = _lex_pattern(lex)
    if pat:
        for m in pat.finditer(s):
            key = next(k for k in lex if k.lower() == m.group(1).lower())
            e = lex[key]
            if e.get("context") and not re.search(e["context"], s[max(0, m.start() - 40):m.end() + 40], re.I):
                continue
            if m.start() > pos:
                segs.append(("text", s[pos:m.start()]))
            segs.append(("text", e["say"]))
            spoken.append(key)
            pos = m.end()
    segs.append(("text", s[pos:]))
    segs = [(k, v) for k, v in segs if v]
    text = "".join(v if k == "text" else "[" + v + "]" for k, v in segs)
    if spoken:
        notes.append("dictionary: " + ", ".join(spoken))
    return text, segs, notes


def respell(line, lexicon=None):
    """Plain spoken text for the voice (Fish Audio, a human narrator)."""
    return prepare(line, lexicon)[0]


def lexicon_words(text, lexicon=None):
    lex = lexicon if lexicon is not None else load_lexicon()
    pat = _lex_pattern(lex)
    return sorted({m.group(1).lower() for m in pat.finditer(text)}) if pat else []


if __name__ == "__main__":
    for arg in sys.argv[1:] or [sys.stdin.read()]:
        sp, segs, notes = prepare(arg)
        print(sp)
        for n in notes:
            print("  -", n)
