#!/usr/bin/env python3
"""Fix ASR mishearings in the Whisper word list (names, snooker terms)."""
import json, re, sys
FIX = {
    "tram": "Trump", "rao": "Ram", "q": "cue", "queue": "cue", "qstation": "Cue Station",
    "e-motor": "Immortal", "imotor": "Immortal", "misku": "miscue", "talk": "Tok", "tuk": "Tok",
    "teat": "tip", "height": "hard", "berajar": "mengajar", "spot": "sport", "rengan": "ringan",
    "perry": "Parris", "brunch": "branch", "nawak": "nawaitu", "nawai": "nawaitu", "nauai": "nawaitu",
    "nawar": "nawaitu", "dilabis": "habis", "17,5": "17.5", "koh": "Tok",
}
words = json.load(open(sys.argv[1]))
for w in words:
    m = re.match(r"^([\W_]*)(.*?)([.,?!]*)$", w["text"])
    pre, core, post = m.groups()
    rep = FIX.get(core.lower())
    if rep:
        w["text"] = pre + rep + post
json.dump(words, open(sys.argv[2], "w"), ensure_ascii=False)
