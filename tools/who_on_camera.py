#!/usr/bin/env python3
"""Detect who is on camera per 0.25s in a cut clip.
Tok Ram wears a bright blue T-shirt; Acap Trump a dark denim shirt + maroon cap.
Prints windows and writes <clip>.who.json: [[t, "tok"|"acap"], ...]."""
import json, subprocess, sys
import numpy as np
clip = sys.argv[1]
W, H, FPS = 90, 160, 4
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", clip, "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo",
                      "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
frames = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(int)
out = []
for i, f in enumerate(frames):
    reg = f[int(H*.25):int(H*.62), :]
    r, g, b = reg[..., 0], reg[..., 1], reg[..., 2]
    blue = ((b > 150) & (b - r > 60) & (g > 90)).mean()
    out.append([round(i / FPS, 2), "tok" if blue > 0.008 else "acap", round(float(blue), 3)])
json.dump(out, open(clip + ".who.json", "w"))
# summarise runs
runs, cur = [], None
for t, who, _ in out:
    if cur and cur[0] == who: cur[2] = t
    else:
        if cur: runs.append(cur)
        cur = [who, t, t]
runs.append(cur)
print(" ".join(f"{w}:{a:.1f}-{b:.1f}" for w, a, b in runs if b - a >= 1.5))
