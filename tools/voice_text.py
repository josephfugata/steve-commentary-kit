#!/usr/bin/env python3
"""Turn a script line into what ElevenLabs should be given, so numbers, money, times and initials are said the way friends say them in Taglish.
  python3 tools/voice_text.py NAME      -> docs/scripts/NAME.voice.txt, one line per script line (script_check.py also makes it)
  python3 tools/voice_text.py --test    -> check the rules
Without it the voice read "24 hours" as "dalawampu't apat na hours". The script and the captions keep the normal spelling."""
import re, sys
import oskit   # Mac and Windows
from pathlib import Path
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "- - twenty thirty forty fifty sixty seventy eighty ninety".split()
ORD = dict(one="first", two="second", three="third", five="fifth", eight="eighth", nine="ninth", twelve="twelfth")
IKA = "- una pangalawa pangatlo pang-apat panlima pang-anim pampito pangwalo pansiyam pansampu".split()
UNIT = dict(km="kilometers", kg="kilos", m="meters", cm="centimeters", ft="feet", hrs="hours", hr="hours", mins="minutes", min="minutes", secs="seconds", sec="seconds")
INITIALS = "PBB OFW CR TV ID ATM DM MV GF BF LRT MRT NAIA SM GMA ABS CBN USB PDA HR VIP DIY AI FB IG YT".split()
SAY = {}   # any other word -> spelling that sounds right; add one only after hearing it go wrong
def names():   # docs/pbb/say-SEASON.txt: name | what the voice gets | how it sounds | who said it. Checked on the show, never guessed
    out = {}
    for f in sorted((Path(__file__).resolve().parent.parent/"docs/pbb").glob("say-*.txt")):
        for l in f.read_text().splitlines():
            if l.strip() and l[0] != "#": a, b = [x.strip() for x in l.split("|")[:2]]; out[a] = b
    return out
NAMES = names()

def num(n):
    n = int(n)
    if n < 20: return ONES[n]
    if n < 100: return TENS[n//10] + (" " + ONES[n%10] if n%10 else "")
    for size, name in ((10**9, "billion"), (10**6, "million"), (1000, "thousand"), (100, "hundred")):
        if n >= size: return num(n//size) + " " + name + (" " + num(n%size) if n%size else "")
def dec(s):
    a, _, b = s.replace(",", "").partition("."); return num(a) + (" point " + " ".join("oh" if c == "0" else ONES[int(c)] for c in b) if b else "")
def ordinal(n): *a, z = num(n).split(); return " ".join(a + [ORD.get(z) or (z[:-1]+"ieth" if z.endswith("y") else z+"th")])
def year(n):
    a, b = divmod(int(n), 100)
    if 2000 <= int(n) < 2010: return num(n)
    return num(a) + " " + ("hundred" if not b else "oh " + num(b) if b < 10 else num(b))
def clock(h, m, ap): return num(h) + (" " + ("oh " if int(m) < 10 else "") + num(m) if int(m or 0) else "" if ap else " o'clock") + (" " + " ".join(ap.replace(".", "").upper()) if ap else "")

def say(t):
    """only the spoken part changes; [tags] pass through"""
    return "".join(p if p.startswith("[") else plain(p) for p in re.split(r"(\[.*?\])", t))

def plain(t):
    N = r"\d+(?:,\d{3})*(?:\.\d+)?"; big = dict(k="thousand", m="million", b="billion")
    def sub(p, f, flags=re.I):
        nonlocal t; t = re.sub(p, f, t, flags=flags)
    sub(r"\b24/7\b", "twenty four seven")
    sub(rf"(?:₱|\bPhp ?|\bP(?=\d))({N})(?: ?([kKmMbB])\b)?", lambda m: dec(m[1]) + (" "+big[m[2].lower()] if m[2] else "") + " pesos", 0)
    sub(rf"\$({N})(?: ?([kmb])\b)?", lambda m: dec(m[1]) + (" "+big[m[2].lower()] if m[2] else "") + " dollars")
    sub(r"\b(\d{1,2}):([0-5]\d)(?: ?([ap]\.?m\b\.?))?", lambda m: clock(m[1], m[2], m[3]))
    sub(r"\b(\d{1,2}) ?([ap]\.?m\b\.?)", lambda m: clock(m[1], 0, m[2]))
    sub(r"\bika-?(\d+)\b", lambda m: IKA[int(m[1])] if 0 < int(m[1]) <= 10 else "pang " + num(m[1]))
    sub(r"\b(\d+)(?:st|nd|rd|th)\b", lambda m: ordinal(m[1]))
    sub(r"(?<![\w])'?(\d0)'?s\b", lambda m: (num(m[1])[:-1] + "ies") if int(m[1]) >= 20 else num(m[1]) + "s")
    sub(rf"({N}) ?%", lambda m: dec(m[1]) + " percent")
    sub(rf"#({N})", lambda m: "number " + dec(m[1]))
    sub(rf"\b({N}) ?x\b", lambda m: dec(m[1]) + " times")
    sub(rf"\b({N}) ?([kKMB])\b", lambda m: dec(m[1]) + " " + big[m[2].lower()], 0)
    sub(rf"\b({N})[ -]?({'|'.join(sorted(UNIT, key=len, reverse=True))})\b\.?(?! [a-z])", lambda m: dec(m[1]) + " " + (UNIT[m[2].lower()][:-1] if m[1] == "1" and m[2].lower() != "ft" else UNIT[m[2].lower()]))
    sub(rf"\b({N}) ?(km|kg|cm|ft|hrs?|mins?|secs?)\b", lambda m: dec(m[1]) + " " + UNIT[m[2].lower()])
    sub(r"\b(\d+) ?[-–] ?(\d+)\b", lambda m: num(m[1]) + " to " + num(m[2]))
    sub(r"\b(1[89]\d\d|20\d\d)\b(?! ?(?:pesos|hours|minutes|days|km))", lambda m: year(m[1]))
    sub(rf"(?<=[a-z])-({N})", lambda m: " " + dec(m[1]))      # naka-2 -> naka two
    sub(rf"({N})-(?=[a-z])", lambda m: dec(m[1]) + " ")       # 10-minute -> ten minute
    sub(N, lambda m: dec(m[0]))
    sub(r"\b(?:[A-Z]\.){2,}", lambda m: " ".join(m[0].replace(".", "")), 0)
    sub(rf"\b({'|'.join(INITIALS)})\b", lambda m: " ".join(m[0]), 0)
    sub(r" ?& ?", " and "); sub(r" ?\+ ?", " plus ")
    for a, b in {**SAY, **NAMES}.items(): sub(rf"\b{re.escape(a)}\b", b)
    return re.sub(r"  +", " ", t)

def problems(t): return re.findall(r"\d+|[₱$%#&+=/<>_*@~^]", re.sub(r"\[.*?\]", "", t))

def rows(name):
    for l in open(f"scripts/{name}.txt"):
        l = l.strip()
        if l and l[0] not in "#=": i, t, _ = [x.strip() for x in l.split("|")]; yield i, t

def write(name):
    out = [(i, say(t)) for i, t in rows(name)]
    open(f"docs/scripts/{name}.voice.txt", "w").write("".join(f"{i} | {t}\n" for i, t in out)); return out

TESTS = {"kay Jeo": "kay Jeyo", "si Gehlee at si Mikee": "si Jelly at si Mikey", "JeoLee": "JeoLee", "bawal magsalita for 24 hours.": "bawal magsalita for twenty four hours.", "[excited] 10 hours": "[excited] ten hours", "600 km ang layo": "six hundred kilometers ang layo",
 "₱1,500 lang": "one thousand five hundred pesos lang", "P500 agad": "five hundred pesos agad", "2:30 PM na": "two thirty P M na", "9:05 pa lang": "nine oh five pa lang", "2:00 na": "two o'clock na",
 "7pm": "seven P M", "50% off": "fifty percent off", "Day 61": "Day sixty one", "Collab 3.0": "Collab three point oh", "1st time": "first time", "21st birthday": "twenty first birthday", "20th": "twentieth",
 "ika-3 beses": "pangatlo beses", "isang C.R. break": "isang C R break", "nasa CR siya": "nasa C R siya", "OFW na siya!": "O F W na siya!", "taong 2026": "taong twenty twenty six", "noong 2005": "noong two thousand five",
 "24/7": "twenty four seven", "2-3 days": "two to three days", "10-minute break": "ten minute break", "naka-2 na": "naka two na", "90s": "nineties", "100K views": "one hundred thousand views", "1.2M": "one point two million",
 "#1 fan": "number one fan", "3x": "three times", "15 mins": "fifteen minutes", "2 min na lang": "two minutes na lang", "1 hr": "one hour", "si Mama & Daddy": "si Mama and Daddy", "LECHON! DULAS!": "LECHON! DULAS!", "'Pag 0 na": "'Pag zero na", "2000 pesos": "two thousand pesos"}
if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        bad = [(a, say(a), b) for a, b in TESTS.items() if say(a) != b or problems(say(a))]
        for a, got, b in bad: print(f"FAIL {a!r}: got {got!r}, want {b!r}")
        print(f"{len(TESTS)-len(bad)} of {len(TESTS)} pass"); sys.exit(bool(bad))
    if len(sys.argv) != 2: sys.exit(__doc__)
    for i, t in write(sys.argv[1]): print(i, "|", t)
