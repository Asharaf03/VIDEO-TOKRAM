#!/usr/bin/env python3
"""Cut one part out of the long source video.

plan.json part entry:
  {"part":1, "ranges":[[start,end], ...], "drop":[[start,end], ...], ...}
Ranges are kept in order; drop removes sub-spans (filler, off-topic);
gaps in speech longer than MAX_GAP are tightened. Writes the H.264 clip
and a spec JSON with words remapped to the new timeline.
"""
import json
import subprocess
import sys
from pathlib import Path

MAX_GAP = 0.7   # silence longer than this gets trimmed
PAD = 0.18      # breathing room kept on each side of speech


def subtract(ranges, drops):
    out = []
    for s, e in ranges:
        pieces = [(s, e)]
        for ds, de in drops:
            nxt = []
            for ps, pe in pieces:
                if de <= ps or ds >= pe:
                    nxt.append((ps, pe))
                else:
                    if ds > ps:
                        nxt.append((ps, ds))
                    if de < pe:
                        nxt.append((de, pe))
            pieces = nxt
        out.extend(pieces)
    return [p for p in out if p[1] - p[0] > 0.25]


def tighten(segs, words):
    out = []
    for s, e in segs:
        ws = [w for w in words if w["start"] >= s - 0.05 and w["end"] <= e + 0.05]
        if not ws:
            continue
        cur_s = max(s, ws[0]["start"] - PAD)
        prev_end = ws[0]["end"]
        for w in ws[1:]:
            if w["start"] - prev_end > MAX_GAP:
                out.append((cur_s, min(prev_end + PAD, e)))
                cur_s = max(w["start"] - PAD, s)
            prev_end = w["end"]
        out.append((cur_s, min(prev_end + PAD, e)))
    # merge overlaps
    merged = []
    for s, e in out:
        if merged and s <= merged[-1][1] + 0.01:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    return merged


def main(src, words_path, plan_path, part_no, out_dir):
    words = json.loads(Path(words_path).read_text())
    plan = next(p for p in json.loads(Path(plan_path).read_text())["parts"] if p["part"] == part_no)
    segs = tighten(subtract(plan["ranges"], plan.get("drop", [])), words)

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    clip = out / f"part{part_no}_cut.mp4"

    # cut each segment with input seeking (low memory), then concat + loudness normalise
    seg_files = []
    for i, (s, e) in enumerate(segs):
        f = out / f"part{part_no}_seg{i:02d}.mp4"
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-ss", f"{s:.3f}", "-t", f"{e - s:.3f}", "-i", src,
            "-af", f"afade=t=in:d=0.02,afade=t=out:st={max(e - s - 0.03, 0):.3f}:d=0.03",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30",
            "-c:a", "pcm_s16le", "-ar", "48000", "-f", "mov", str(f.with_suffix(".mov"))], check=True)
        seg_files.append(f.with_suffix(".mov"))
    lst = out / f"part{part_no}_list.txt"
    lst.write_text("".join(f"file '{f.resolve()}'\n" for f in seg_files))
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
        "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", str(clip)], check=True)
    for f in seg_files:
        f.unlink()

    # remap words
    new_words, offset = [], 0.0
    for s, e in segs:
        for w in words:
            if w["start"] >= s - 0.02 and w["end"] <= e + 0.02:
                new_words.append({"text": w["text"], "start": round(max(w["start"] - s, 0) + offset, 3),
                                  "end": round(min(w["end"], e) - s + offset, 3)})
        offset += e - s
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(clip)],
                               capture_output=True, text=True, check=True).stdout)

    def remap(t):
        acc = 0.0
        for s, e in segs:
            if s <= t <= e:
                return acc + t - s
            acc += e - s
        return None

    tags = []
    for tag in plan.get("tags", []):
        at = remap(tag["at"])
        if at is not None:
            tags.append({**tag, "at": round(at, 2)})

    spec = {"part": part_no, "total": plan.get("total", 5), "clip": str(clip.resolve()), "duration": dur,
            "words": new_words, "hook": plan["hook"], "hook_dur": plan.get("hook_dur", 3.4), "tags": tags,
            "segments": segs}
    (out / f"part{part_no}.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1))
    print(f"part {part_no}: {len(segs)} segments, {dur:.1f}s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5])
