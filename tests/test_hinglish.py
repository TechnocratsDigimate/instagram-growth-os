"""Regression checks for the Hinglish promises the README makes.

No dependencies. Run from the repo root:

    python3 tests/test_hinglish.py
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.path.join(ROOT, "skills")
sys.path.insert(0, os.path.join(SK, "insta-humanize"))
sys.path.insert(0, os.path.join(SK, "insta-reel"))

import detect  # noqa: E402

FAILS = []


def check(name, ok, detail=""):
    print(("PASS  " if ok else "FAIL  ") + name + (f"  ({detail})" if detail else ""))
    if not ok:
        FAILS.append(name)


def hook_score(line):
    out = subprocess.run(
        [sys.executable, "-I", os.path.join(SK, "insta-reel", "hookscore.py"), "--hook", line],
        capture_output=True, text=True).stdout
    m = re.search(r"HOOK SCORE\s+\S+\s+([\d.]+)", out)
    if not m:
        raise ValueError(out)
    return float(m.group(1))


# 1. README hook examples keep their verdicts.
check("Asli Wajah hook is STRONG",
      hook_score("Aapka visa reject nahi hua, aapki SOP ne karwaya.") >= 70)
check("Hello dosto preamble is WEAK",
      hook_score("Hello dosto, aaj hum baat karenge digital marketing ke baare mein") < 50)

# 2. A natural Hinglish caption must not lose VOICE for missing English contractions.
LEX = json.load(open(os.path.join(SK, "insta-humanize", "slop.json"), encoding="utf-8"))
hinglish = ("Maine apne client ka 4 lakh ka budget bachaya. Aap bhi yahi galti kar "
            "rahe ho, main batata hoon kaise. Humne form badla aur leads double ho gaye. "
            "Mera simple rule hai, pehle form fix karo. Aapka ad budget waste nahi hua, "
            "aapke form ne karwaya.")
voice, detail = detect.check_voice(hinglish, LEX)
check("Hinglish caption scores VOICE 70+", voice >= 70, f"{voice:.1f}, {detail}")

# 3. English still needs contractions or pronouns.
flat = ("The campaign structure was optimised across all ad sets. Performance "
        "improved significantly after the creative refresh. The cost per lead "
        "decreased and the lead quality increased across every market tested in the period.")
voice_flat, _ = detect.check_voice(flat, LEX)
check("Flat corporate English still scores low VOICE", voice_flat < 50, f"{voice_flat:.1f}")

# 4. Five hashtags is the Instagram cap, not a wall. Six is.
wall = next(s for s in LEX["structures"] if s["id"] == "hashtag-wall")
rx = re.compile(wall["regex"])
check("5 hashtags not flagged", not rx.search("#a #b #c #d #e"))
check("6 hashtags flagged", bool(rx.search("#a #b #c #d #e #f")))
check("No LinkedIn leftovers in slop.json", "linkedin" not in json.dumps(LEX).lower())

print()
print("ALL PASS" if not FAILS else f"{len(FAILS)} FAILED")
sys.exit(1 if FAILS else 0)
