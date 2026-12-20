#!/usr/bin/env python3
"""Place name tags in a part spec where each person is actually on camera."""
import json, sys
spec_path = sys.argv[1]
spec = json.load(open(spec_path))
who = json.load(open(spec["clip"] + ".who.json"))
runs, cur = [], None
for t, w, _ in who:
    if cur and cur[0] == w: cur[2] = t + 0.25
    else:
        if cur: runs.append(cur)
        cur = [w, t, t + 0.25]
runs.append(cur)
names = {"tok": ("TOK RAM", "Pengasas Tip & Cok"), "acap": ("ACAP TRUMP", "Host")}
tags, busy_until = [], spec.get("hook_dur", 3.4) + 0.2
order = sorted(names, key=lambda k: next((max(r[1], busy_until) for r in runs if r[0] == k and r[2] - max(r[1], busy_until) >= 1.8), 1e9))
for key in order:
    for w, a, b in runs:
        a2 = max(a, busy_until)
        if w == key and b - a2 >= 1.8:
            dur = round(min(3.6, b - a2), 2)
            tags.append({"at": round(a2 + 0.1, 2), "dur": dur - 0.1, "name": names[key][0], "role": names[key][1]})
            busy_until = a2 + dur + 0.3
            break
spec["tags"] = tags
json.dump(spec, open(spec_path, "w"), ensure_ascii=False, indent=1)
print(spec["part"], tags)
