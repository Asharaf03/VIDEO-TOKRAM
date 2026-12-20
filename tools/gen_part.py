#!/usr/bin/env python3
"""Generate a HyperFrames project (index.html) for one TikTok part.

Input: a part spec JSON with the cut clip path, duration, remapped words,
hook title, name-tag times and part number. Output: a project folder with
index.html, the clip, local GSAP and fonts.
"""
import html
import json
import shutil
import sys
from pathlib import Path

DEPS = Path(sys.argv[3]) if len(sys.argv) > 3 else None


def caption_groups(words, max_words=4, max_gap=0.6, max_chars=22):
    groups, cur = [], []
    for w in words:
        if cur:
            gap = w["start"] - cur[-1]["end"]
            chars = sum(len(x["text"]) + 1 for x in cur) + len(w["text"])
            ends_sentence = cur[-1]["text"].endswith((".", "?", "!")) and len(cur) >= 3
            if len(cur) >= max_words or gap > max_gap or chars > max_chars or ends_sentence:
                groups.append(cur)
                cur = []
        cur.append(w)
    if cur:
        groups.append(cur)
    return groups


def build(spec, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "assets").mkdir(exist_ok=True)
    shutil.copy(spec["clip"], out / "assets" / "clip.mp4")
    if DEPS:
        nm = DEPS / "node_modules"
        shutil.copy(nm / "gsap/dist/gsap.min.js", out / "assets/gsap.min.js")
        shutil.copy(nm / "@fontsource/anton/files/anton-latin-400-normal.woff2", out / "assets/anton.woff2")
        for wgt in (600, 800, 900):
            shutil.copy(nm / f"@fontsource/montserrat/files/montserrat-latin-{wgt}-normal.woff2",
                        out / f"assets/montserrat-{wgt}.woff2")

    dur = round(spec["duration"], 3)
    n, total = spec["part"], spec["total"]
    groups = caption_groups(spec["words"])

    cap_html, cap_js = [], []
    for gi, g in enumerate(groups):
        start = g[0]["start"]
        end = min(g[-1]["end"] + 0.35, dur)
        if gi + 1 < len(groups):
            nxt_start = groups[gi + 1][0]["start"]
            end = nxt_start if nxt_start - g[-1]["end"] < 0.9 else min(end, nxt_start)
        end = max(end, start + 0.2)
        spans = []
        for wi, w in enumerate(g):
            word = w["text"].strip().rstrip(",")
            spans.append(f'<span class="w" id="c{gi}w{wi}">{html.escape(word.upper())}</span>')
        cap_html.append(
            f'<div class="cap clip" id="c{gi}" data-start="{start:.3f}" data-duration="{end - start:.3f}" '
            f'data-track-index="3">{" ".join(spans)}</div>')
        cap_js.append(f'tl.fromTo("#c{gi}", {{scale:0.86, opacity:0, y:18}}, {{scale:1, opacity:1, y:0, duration:0.16, ease:"back.out(2.2)"}}, {start:.3f});')
        for wi, w in enumerate(g):
            cap_js.append(f'tl.set("#c{gi}w{wi}", {{color:"#FFD23F", scale:1.08}}, {w["start"]:.3f});')
            if wi + 1 < len(g):
                cap_js.append(f'tl.set("#c{gi}w{wi}", {{color:"#FFFFFF", scale:1}}, {g[wi + 1]["start"]:.3f});')

    tags_html, tags_js = [], []
    for ti, tag in enumerate(spec.get("tags", [])):
        t0, td = tag["at"], tag.get("dur", 3.6)
        tags_html.append(f'''
      <div class="tag clip" id="tag{ti}" data-start="{t0:.3f}" data-duration="{td}" data-track-index="2">
        <div class="tag-bar"></div>
        <div class="tag-body">
          <div class="tag-name">{html.escape(tag["name"])}</div>
          <div class="tag-role">{html.escape(tag["role"])}</div>
        </div>
      </div>''')
        tags_js.append(f'''
      tl.fromTo("#tag{ti} .tag-bar", {{scaleY:0}}, {{scaleY:1, duration:0.25, ease:"power3.out"}}, {t0:.3f});
      tl.fromTo("#tag{ti} .tag-body", {{x:-420, opacity:0}}, {{x:0, opacity:1, duration:0.45, ease:"power4.out"}}, {t0 + 0.1:.3f});
      tl.to("#tag{ti}", {{x:-60, opacity:0, duration:0.3, ease:"power2.in"}}, {t0 + td - 0.32:.3f});''')

    hook_lines = spec["hook"]
    hook_html = "".join(f'<div class="hook-line" id="h{i}"><span>{html.escape(l)}</span></div>' for i, l in enumerate(hook_lines))
    hook_js = "\n".join(
        f'tl.fromTo("#h{i} span", {{yPercent:110}}, {{yPercent:0, duration:0.5, ease:"power4.out"}}, {0.15 + i * 0.12:.2f});'
        for i in range(len(hook_lines)))
    hook_end = spec.get("hook_dur", 3.4)
    cta_t = max(dur - 3.0, hook_end + 1)
    nxt = f"BAHAGIAN {n + 1} SETERUSNYA" if n < total else "TERIMA KASIH TOK RAM!"

    doc = f'''<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Anton"; src: url(assets/anton.woff2) format("woff2"); }}
      @font-face {{ font-family: "Mont"; font-weight: 600; src: url(assets/montserrat-600.woff2) format("woff2"); }}
      @font-face {{ font-family: "Mont"; font-weight: 800; src: url(assets/montserrat-800.woff2) format("woff2"); }}
      @font-face {{ font-family: "Mont"; font-weight: 900; src: url(assets/montserrat-900.woff2) format("woff2"); }}
      :root {{ --felt:#0E7A43; --felt-dark:#06341D; --red:#D7262E; --gold:#FFD23F; --ink:#fff; }}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }}
      #root {{ position:relative; width:1080px; height:1920px; font-family:"Mont", sans-serif; }}
      .clip {{ position:absolute; }}
      #footage {{ left:0; top:0; width:1080px; height:1920px; object-fit:cover; }}
      #vignette {{ left:0; top:0; width:1080px; height:1920px; pointer-events:none;
        background: linear-gradient(180deg, rgba(0,0,0,.55) 0%, rgba(0,0,0,0) 18%, rgba(0,0,0,0) 62%, rgba(0,0,0,.55) 100%); }}

      #badge {{ left:48px; top:210px; display:flex; align-items:center; gap:14px; }}
      #badge .pill {{ background:var(--red); color:#fff; font-weight:900; font-size:30px; letter-spacing:.06em;
        padding:10px 20px; border-radius:10px; }}
      #badge .series {{ color:#fff; font-weight:800; font-size:28px; letter-spacing:.08em; text-shadow:0 2px 8px rgba(0,0,0,.6); }}
      #ball {{ left:940px; top:202px; width:72px; height:72px; border-radius:50%;
        background: radial-gradient(circle at 32% 30%, #ff8a8a 0 10%, #D7262E 32%, #7a0d12 100%);
        box-shadow: 0 6px 16px rgba(0,0,0,.5); }}

      #hook {{ left:60px; top:360px; width:960px; }}
      .hook-line {{ overflow:hidden; line-height:1.02; margin-bottom:8px; }}
      .hook-line span {{ display:inline-block; font-family:"Anton"; font-size:104px; color:#fff; text-transform:uppercase;
        padding:4px 22px 10px; background:var(--felt); box-shadow: 10px 10px 0 var(--red); }}
      .hook-line:nth-child(2) span {{ background:#fff; color:var(--felt-dark); }}

      .cap {{ left:60px; top:1270px; width:960px; text-align:center; font-weight:900; font-size:76px; line-height:1.12;
        color:#fff; letter-spacing:.01em;
        -webkit-text-stroke: 3px #000; paint-order: stroke fill;
        text-shadow: 0 6px 0 rgba(0,0,0,.55), 0 0 24px rgba(0,0,0,.5); }}
      .w {{ display:inline-block; }}

      .tag {{ left:48px; top:1080px; display:flex; align-items:stretch; }}
      .tag-bar {{ width:14px; background:var(--red); transform-origin: top; }}
      .tag-body {{ background:rgba(6,52,29,.92); padding:16px 30px 18px 24px; }}
      .tag-name {{ font-family:"Anton"; font-size:64px; color:#fff; letter-spacing:.02em; line-height:1; }}
      .tag-role {{ font-weight:800; font-size:26px; color:var(--gold); letter-spacing:.14em; margin-top:8px; text-transform:uppercase; }}

      #progress-track {{ left:0; top:1906px; width:1080px; height:14px; background:rgba(255,255,255,.18); }}
      #progress {{ left:0; top:1906px; width:1080px; height:14px; background:var(--red); transform-origin:left; }}

      #cta {{ left:90px; top:420px; width:900px; text-align:center; }}
      #cta .t1 {{ display:inline-block; font-weight:900; font-size:38px; color:#fff; letter-spacing:.16em; background:var(--felt-dark); padding:8px 20px; }}
      #cta .t2 {{ display:inline-block; margin-top:14px; font-family:"Anton"; font-size:92px; color:#fff;
        background:var(--red); padding:6px 30px 12px; box-shadow: 10px 10px 0 var(--felt-dark); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="1080" data-height="1920">
      <video id="footage" class="clip" src="assets/clip.mp4" data-start="0" data-duration="{dur}" data-has-audio="true" data-track-index="0"></video>
      <div id="vignette" class="clip" data-start="0" data-duration="{dur}" data-track-index="1"></div>

      <div id="badge" class="clip" data-start="0" data-duration="{dur}" data-track-index="1">
        <div class="pill">BAHAGIAN {n}/{total}</div>
        <div class="series">TIP CUE TOK RAM</div>
      </div>
      <div id="ball" class="clip" data-start="0" data-duration="{dur}" data-track-index="1"></div>

      <div id="hook" class="clip" data-start="0" data-duration="{hook_end}" data-track-index="2">{hook_html}</div>
      {"".join(tags_html)}
      {"".join(cap_html)}

      <div id="cta" class="clip" data-start="{cta_t:.3f}" data-duration="{dur - cta_t:.3f}" data-track-index="2">
        <div class="t1">{"FOLLOW UNTUK" if n < total else "TAMAT"}</div>
        <div class="t2">{nxt}</div>
      </div>

      <div id="progress-track" class="clip" data-start="0" data-duration="{dur}" data-track-index="1"></div>
      <div id="progress" class="clip" data-start="0" data-duration="{dur}" data-track-index="1"></div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#badge", {{x:-300, opacity:0}}, {{x:0, opacity:1, duration:0.5, ease:"power4.out"}}, 0);
      tl.fromTo("#ball", {{x:200, rotation:-360}}, {{x:0, rotation:0, duration:0.8, ease:"power3.out"}}, 0.1);
      tl.fromTo("#progress", {{scaleX:0}}, {{scaleX:1, duration:{dur}, ease:"none"}}, 0);
      {hook_js}
      tl.to("#hook", {{opacity:0, y:-40, duration:0.3, ease:"power2.in"}}, {hook_end - 0.3:.2f});
      {"".join(tags_js)}
      {chr(10).join(cap_js)}
      tl.fromTo("#cta .t1", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:0.3}}, {cta_t:.3f});
      tl.fromTo("#cta .t2", {{scale:0.6, opacity:0}}, {{scale:1, opacity:1, duration:0.45, ease:"back.out(2)"}}, {cta_t + 0.1:.3f});
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
'''
    (out / "index.html").write_text(doc)
    (out / "hyperframes.json").write_text(json.dumps({"paths": {"assets": "assets"}, "media": {"autoProxy": True}}, indent=2))
    (out / "meta.json").write_text(json.dumps({"id": f"tokram-part-{n}", "name": f"Tip Cue Tok Ram - Bahagian {n}"}))


if __name__ == "__main__":
    spec = json.loads(Path(sys.argv[1]).read_text())
    build(spec, sys.argv[2])
