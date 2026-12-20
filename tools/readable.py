#!/usr/bin/env python3
"""Turn word timestamps (progress.log lines or a words JSON array) into timed lines."""
import json, sys
src = open(sys.argv[1]).read().strip()
words = []
if src.startswith("["):
    words = json.loads(src)
else:
    for line in src.splitlines():
        try:
            ev = json.loads(line)
        except Exception:
            continue
        if ev.get("type") == "words":
            words += ev["words"]
line, t0 = [], None
for i, w in enumerate(words):
    if t0 is None: t0 = w["start"]
    line.append(w["text"])
    nxt = words[i+1] if i+1 < len(words) else None
    if not nxt or nxt["start"] - w["end"] > 0.8 or (w["text"][-1:] in ".?!" and len(line) > 6) or len(line) > 22:
        print(f"[{int(t0//60)}:{t0%60:05.2f}-{w['end']:.1f}] {' '.join(line)}")
        line, t0 = [], None
