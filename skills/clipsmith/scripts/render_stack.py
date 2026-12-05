"""Render one 1080x1920 reel from a 1920x1080 facecam+gameplay stream.

Panels are crop rectangles [w,h,x,y] in source pixels, scaled to the panel size.
  layout "stack": top 1080x640 = face, bottom 1080x1280 = game
  layout "flip" : top 1080x640 = game_top, bottom 1080x1280 = face_big (reaction-weighted)
windows: [{"a":s,"b":e,"mode":"fs","crop":[w,h,x,y]}]                  full-screen crop (aspect 9:16)
         [{"a":s,"b":e,"mode":"stack"|"flip", "face":..,"game":..}]     alternate panels for that stretch
Per-range extract (+30ms fades) -> concat copy -> ASS (hook title + captions) LAST -> 2-pass loudnorm.
Usage: render_stack.py config.json <clip> <out.mp4>
"""
import json, re, subprocess, sys
from pathlib import Path

cfg_path, name, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
cfg = json.load(open(cfg_path))
# paths in the config may be relative to the config file
_base = Path(cfg_path).resolve().parent
cfg["source"] = str(_base / cfg["source"]); cfg["transcript"] = str(_base / cfg["transcript"])
FONT = cfg.get("font", "Helvetica")  # any installed font family; must cover every character (no emoji)
clip = cfg["clips"][name]
W, H, TOP = 1080, 1920, 640
FPS = cfg.get("fps", "60")
work = out.parent / f"{out.stem}_work"; work.mkdir(parents=True, exist_ok=True)


def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if r.returncode:
        sys.exit(f"ffmpeg failed:\n{r.stderr[-2500:]}")


def rects(spec):
    lay = spec.get("layout", clip.get("layout", "stack"))
    if lay == "flip":
        return (spec.get("game", clip.get("game_top", cfg["game_top"])),
                spec.get("face", clip.get("face_big", cfg["face_big"])))
    return (spec.get("face", clip.get("face", cfg["face"])), spec.get("game", clip.get("game", cfg["game"])))


def panels(lbl, top, bot, out_lbl):
    tw, th, tx, ty = top; bw, bh, bx, by = bot
    return [f"[{lbl}]split=2[{lbl}a][{lbl}b]",
            f"[{lbl}a]crop={tw}:{th}:{tx}:{ty},scale={W}:{TOP},setsar=1[{lbl}t]",
            f"[{lbl}b]crop={bw}:{bh}:{bx}:{by},scale={W}:{H - TOP},setsar=1[{lbl}g]",
            f"[{lbl}t][{lbl}g]vstack[{out_lbl}]"]


ranges = clip["ranges"]
windows = clip.get("windows", [])
segs = []
for i, (s, e) in enumerate(ranges):
    d = e - s
    wins = [dict(w, a=max(w["a"], s) - s, b=min(w["b"], e) - s) for w in windows if w["a"] < e and w["b"] > s]
    n = 1 + len(wins)
    g = [f"[0:v]split={n}" + "".join(f"[s{k}]" for k in range(n))] if n > 1 else ["[0:v]null[s0]"]
    g += panels("s0", *rects({}), "v0")
    cur = "[v0]"
    for k, w in enumerate(wins, start=1):
        if w["mode"] == "fs":
            cw, ch, cx, cy = w["crop"]
            g.append(f"[s{k}]crop={cw}:{ch}:{cx}:{cy},scale={W}:{H},setsar=1[v{k}]")
        else:
            g += panels(f"s{k}", *rects(dict(w, layout=w["mode"])), f"v{k}")
        g.append(f"{cur}[v{k}]overlay=enable='between(t,{w['a']:.3f},{w['b']:.3f})'[o{k}]")
        cur = f"[o{k}]"
    g.append(f"{cur}null[v]")
    seg = work / f"seg_{i:02}.mp4"
    run(["ffmpeg", "-y", "-ss", f"{s:.3f}", "-i", cfg["source"], "-t", f"{d:.3f}",
         "-filter_complex", ";".join(g), "-map", "[v]", "-map", "0:a",
         "-af", f"afade=t=in:st=0:d=0.03,afade=t=out:st={d - 0.03:.3f}:d=0.03",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", FPS,
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(seg)])
    segs.append(seg)
lst = work / "concat.txt"
lst.write_text("".join(f"file '{p.resolve()}'\n" for p in segs))
base = work / "base.mp4"
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(base)])

# --- captions (output timeline) ---
GLOBAL_FIX = {}  # common mishears go in the config's "global_fix"
GLOBAL_FIX.update(cfg.get("global_fix", {}))
fix = clip.get("fix", {})
words = [w for w in json.load(open(cfg["transcript"]))["words"] if w["type"] == "word"]
timed, offset = [], 0.0
for s, e in ranges:
    for w in words:
        if w["start"] >= s - 0.01 and w["end"] <= e + 0.05:
            raw = w["text"].strip()
            key = f"{w['start']:.2f}"
            disp = fix[key] if key in fix else GLOBAL_FIX.get(raw.lower(), raw)
            timed.append({"t": disp, "raw": raw, "a": w["start"] - s + offset,
                          "b": min(w["end"], e) - s + offset, "cut": False})
    if timed:
        timed[-1]["cut"] = True
    offset += e - s
unused = [k for k in fix if not any(f"{w['start']:.2f}" == k for w in words)]
if unused:
    sys.exit(f"fix keys match no word: {unused}")
timed = [w for w in timed if w["t"] != ""]
# Whisper splits numbers ("$3" ",000"): glue a token that starts with "," onto the previous word
glued_nums = []
for w in timed:
    if glued_nums and re.match(r"^,\d", w["raw"]) and not glued_nums[-1]["cut"]:
        p = glued_nums[-1]
        p["t"] += w["t"]; p["raw"] += w["raw"]; p["b"] = w["b"]; p["cut"] = w["cut"]
    else:
        glued_nums.append(w)
timed = glued_nums

# 1) phrases: break at punctuation, pauses >= 0.3s, and range cuts
phrases, cur = [], []
for i, w in enumerate(timed):
    cur.append(w)
    nxt = timed[i + 1] if i + 1 < len(timed) else None
    norm = lambda x: re.sub(r"[^a-z0-9']", "", x["t"].lower())
    # repeated unit ahead ("watch out watch out", "have it back have it back"): break before it repeats
    rep = False
    if nxt is not None:
        for k in (1, 2, 3, 4):
            if len(cur) >= k and i + k < len(timed) and                [norm(x) for x in cur[-k:]] == [norm(x) for x in timed[i + 1:i + 1 + k]] and k > 1 or                (k == 1 and len(cur) >= 2 and nxt is not None and norm(cur[-1]) == norm(nxt) and norm(cur[-1]) in ("hey", "go", "get")):
                rep = True; break
    end_word = norm(w) in ("bro", "chat", "man") and nxt is not None and norm(nxt) not in ("bro", "chat")
    if nxt is None or w["cut"] or re.search(r"[.,?!]$", w["t"] or w["raw"]) or nxt["a"] - w["b"] >= 0.3             or rep or end_word:
        phrases.append(cur); cur = []
# 2) glue a 1-word phrase onto a neighbour when the result stays <= 4 words and they're close in time
glued = []
for p in phrases:
    if glued and (len(p) == 1 or len(glued[-1]) == 1) and len(glued[-1]) + len(p) <= 4 \
            and p[0]["a"] - glued[-1][-1]["b"] < 0.35 and not glued[-1][-1]["cut"]:
        glued[-1] = glued[-1] + p
    else:
        glued.append(p)
# 3) split long phrases into balanced chunks of 2-4 words
merged = []
for p in glued:
    n = len(p)
    k = max(1, -(-n // 4))
    sizes = [n // k + (1 if j < n % k else 0) for j in range(k)]
    i = 0
    for sz in sizes:
        merged.append(p[i:i + sz]); i += sz
# 4) a chunk shown < 0.35s flashes by: fold it into a neighbour if that stays <= 4 words
j = 0
while j < len(merged):
    c = merged[j]
    if c[-1]["b"] - c[0]["a"] < 0.35 and len(merged) > 1:
        if j > 0 and len(merged[j - 1]) + len(c) <= 4 and not merged[j - 1][-1]["cut"]:
            merged[j - 1] += c; del merged[j]; continue
        if j + 1 < len(merged) and len(merged[j + 1]) + len(c) <= 4 and not c[-1]["cut"]:
            merged[j + 1] = c + merged[j + 1]; del merged[j]; continue
    j += 1
total = offset
fs_out = []  # output-time fs windows, for caption placement
off = 0.0
for s, e in ranges:
    for w in windows:
        if w["mode"] == "fs" and w["a"] < e and w["b"] > s:
            fs_out.append((max(w["a"], s) - s + off, min(w["b"], e) - s + off))
    off += e - s


def clean(t):
    t = re.sub(r"[,.]+$", "", t).upper()
    t = t.replace(" -", "-").replace(" %", "%")
    return t


ev = []
for i, c in enumerate(merged):
    a, b = c[0]["a"], c[-1]["b"]
    nxt = merged[i + 1][0]["a"] if i + 1 < len(merged) else total
    b = min(max(b, a + 0.45), nxt - 0.02, total)
    text = " ".join(clean(w["t"]) for w in c).replace("  ", " ").strip()
    text = re.sub(r"\s+([?!])", r"\1", text).replace(" -", "-").replace(" %", "%")
    mid = (a + b) / 2
    y = 1480 if any(a < y2 and b > x for x, y2 in fs_out) else 640
    ev.append((a, b, y, text))


def ass_t(t):
    cs = int(round(t * 100)); h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); s, cs = divmod(cs, 100)
    return f"{h}:{m:02}:{s:02}.{cs:02}"


ty = clip.get("title_y", 820)
ass = work / "captions.ass"
ass.write_text(
    "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n"
    "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
    "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
    f"Style: Cap,{FONT},88,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,8,3,5,70,70,0,1\n"
    f"Style: Title,{FONT},96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,9,4,8,70,70,0,1\n\n"
    "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    f"Dialogue: 1,{ass_t(0)},{ass_t(2.0)},Title,,0,0,0,,{{\\pos(540,{ty})\\fad(0,200)}}{clip['title']}\n"
    + "".join(f"Dialogue: 0,{ass_t(a)},{ass_t(b)},Cap,,0,0,0,,{{\\pos(540,{y})}}{t}\n" for a, b, y, t in ev))
(work / "cues.txt").write_text("".join(f"{a:7.2f}-{b:7.2f} {t}\n" for a, b, _, t in ev))

subbed = work / "subbed.mp4"
ass_esc = str(ass.resolve()).replace(":", r"\:").replace("'", r"\'")
run(["ffmpeg", "-y", "-i", str(base), "-vf", f"ass='{ass_esc}'", "-c:v", "libx264", "-preset", "medium",
     "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", str(subbed)])
LN = "loudnorm=I=-14:TP=-1.5:LRA=11"
m = subprocess.run(["ffmpeg", "-i", str(subbed), "-af", LN + ":print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
af = (f"{LN}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
run(["ffmpeg", "-y", "-i", str(subbed), "-af", af, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
     "-movflags", "+faststart", str(out)])
print(f"{name}: {total:.2f}s, {len(ev)} captions -> {out}")
