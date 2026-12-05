"""Render one 1080x1920 reel from a 1920x1080 source with a cutout facecam (bottom-left).

Default "stack": face crop (top 760px) over gameplay crop (1006x1080 source, game_x; game_x2 pans).
Shot modes: "fs" full-screen 9:16 crop (x, x2), "blur" blurred bg + full 16:9 frame.
Optional "counter": [x,y,w,h] source box (e.g. an on-screen money counter) re-pinned top-right of the game panel.

Details:

Video per source time:
  default: full-height 9:16 crop (608x1080) at clip["x"] (else cfg["x"]), scaled to 1080x1920
  shots: [{"a":src_s,"b":src_e,"x":crop_x}]                 static crop for that shot
         [{"a":..,"b":..,"x":x0,"x2":x1}]                   linear pan x0 -> x1 across the shot
         [{"a":..,"b":..,"mode":"blur"}]                    blurred zoomed bg + full 16:9 frame centered
Per-range extract (+30ms fades) -> concat copy -> ASS (hook title + captions) LAST -> 2-pass loudnorm.

Captions: transcript words in range; fixes via clip["fix"] {"<start>": "REPLACEMENT" | ""}; chunked 2-4 words.
cap_y: clip["cap_y"] (default 1400); shots may override with "cap_y".
Usage: render_cutout.py config.json <clip> <out.mp4>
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
W, H = 1080, 1920
SW, SH = 1920, 1080
TOP = 760                 # face panel height
GW = round(SH * W / (H - TOP))   # 1006: source width of the gameplay crop
CW = 608                  # full-screen 9:16 crop width
FPS = cfg.get("fps", "60")
work = out.parent / f"{out.stem}_work"; work.mkdir(parents=True, exist_ok=True)


def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if r.returncode:
        sys.exit(f"ffmpeg failed:\n{r.stderr[-2500:]}")


def xexpr(x, x2, a, b, w):
    cl = lambda v: max(0, min(SW - w, int(v)))
    if x2 is None or b <= a:
        return str(cl(x))
    x, x2 = cl(x), cl(x2)
    p = f"clip((t-{a:.3f})/{b - a:.3f}\\,0\\,1)"
    return f"{x}+({x2 - x})*(3*pow({p}\\,2)-2*pow({p}\\,3))"


def stacked(lbl, out_lbl, face, gx, gx2=None, a=0.0, b=0.0):
    fw, fh, fx, fy = face
    return [f"[{lbl}]split=3[{lbl}a][{lbl}b][{lbl}c]",
            f"[{lbl}a]crop={fw}:{fh}:{fx}:{fy},scale={W}:{TOP}:flags=lanczos,setsar=1[{lbl}t]",
            f"[{lbl}b]crop={GW}:{SH}:{xexpr(gx, gx2, a, b, GW)}:0,scale={W}:{H - TOP}:flags=lanczos,setsar=1[{lbl}g]",
            f"[{lbl}t][{lbl}g]vstack[{lbl}st]"] + (
           [f"[{lbl}c]crop={CX[2]}:{CX[3]}:{CX[0]}:{CX[1]},scale={CSW}:-2:flags=lanczos[{lbl}cn]",
            f"[{lbl}st][{lbl}cn]overlay={W - CSW - 12}:{TOP + 10}[{out_lbl}]"] if CX else
           [f"[{lbl}c]nullsink", f"[{lbl}st]null[{out_lbl}]"])


CX = cfg.get("counter")       # source money counter box (x, y, w, h); null = none
CSW = round(CX[2] * (H - TOP) / SH) if CX else 0    # same scale as the gameplay panel


def fullscreen(lbl, out_lbl, x, x2=None, a=0.0, b=0.0):
    return [f"[{lbl}]crop={CW}:{SH}:{xexpr(x, x2, a, b, CW)}:0,scale={W}:{H}:flags=lanczos,setsar=1[{out_lbl}]"]


def blur_chain(lbl, out_lbl):
    return [f"[{lbl}]split=2[{lbl}p][{lbl}q]",
            f"[{lbl}p]scale=-2:{H},crop={W}:{H},boxblur=30:3,eq=brightness=-0.08[{lbl}bg]",
            f"[{lbl}q]scale={W}:-2:flags=lanczos[{lbl}fg]",
            f"[{lbl}bg][{lbl}fg]overlay=0:(H-h)/2,setsar=1[{out_lbl}]"]


def shot_chain(lbl, out_lbl, w, a=0.0, b=0.0):
    mode = w.get("mode", "stack")
    if mode == "blur":
        return blur_chain(lbl, out_lbl)
    if mode == "fs":
        return fullscreen(lbl, out_lbl, w["x"], w.get("x2"), a, b)
    return stacked(lbl, out_lbl, w.get("face", clip.get("face", cfg["face"])),
                   w.get("game_x", clip.get("game_x", cfg["game_x"])), w.get("game_x2"), a, b)


ranges = clip["ranges"]
shots = clip.get("shots", [])
segs = []
for i, (s, e) in enumerate(ranges):
    d = e - s
    wins = [dict(w, a=max(w["a"], s) - s, b=min(w["b"], e) - s) for w in shots if w["a"] < e and w["b"] > s]
    n = 1 + len(wins)
    g = [f"[0:v]split={n}" + "".join(f"[s{k}]" for k in range(n))] if n > 1 else ["[0:v]null[s0]"]
    g += shot_chain("s0", "v0", {})
    cur = "[v0]"
    for k, w in enumerate(wins, start=1):
        g += shot_chain(f"s{k}", f"v{k}", w, w["a"], w["b"])
        g.append(f"{cur}[v{k}]overlay=enable='between(t,{w['a']:.3f},{w['b'] - 0.001:.3f})'[o{k}]")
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
GLOBAL_FIX.update({k.lower(): v for k, v in cfg.get("global_fix", {}).items()})
fix = clip.get("fix", {})
words = [w for w in json.load(open(cfg["transcript"]))["words"] if w["type"] == "word"]
timed, offset = [], 0.0
for s, e in ranges:
    for w in words:
        if w["start"] >= s - 0.01 and w["end"] <= e + 0.05:
            raw = w["text"].strip()
            key = f"{w['start']:.2f}"
            disp = fix[key] if key in fix else GLOBAL_FIX.get(raw.lower(), raw)
            timed.append({"t": disp, "raw": raw, "src": w["start"], "a": w["start"] - s + offset,
                          "b": min(w["end"], e) - s + offset, "cut": False})
    if timed:
        timed[-1]["cut"] = True
    offset += e - s
unused = [k for k in fix if not any(f"{w['start']:.2f}" == k for w in words)]
if unused:
    sys.exit(f"fix keys match no word: {unused}")
timed = [w for w in timed if w["t"] != ""]
glued_nums = []
for w in timed:
    if glued_nums and re.match(r"^,?\d{3}\b", w["raw"]) and re.search(r"\d,?$", glued_nums[-1]["t"]) \
            and w["raw"].startswith(",") and not glued_nums[-1]["cut"]:
        p = glued_nums[-1]
        p["t"] += w["t"]; p["raw"] += w["raw"]; p["b"] = w["b"]; p["cut"] = w["cut"]
    else:
        glued_nums.append(w)
timed = glued_nums

phrases, cur = [], []
for i, w in enumerate(timed):
    cur.append(w)
    nxt = timed[i + 1] if i + 1 < len(timed) else None
    if nxt is None or w["cut"] or re.search(r"[.,?!]$", w["t"] or w["raw"]) or nxt["a"] - w["b"] >= 0.3:
        phrases.append(cur); cur = []
glued = []
for p in phrases:
    if glued and (len(p) == 1 or len(glued[-1]) == 1) and len(glued[-1]) + len(p) <= 4 \
            and p[0]["a"] - glued[-1][-1]["b"] < 0.35 and not glued[-1][-1]["cut"]:
        glued[-1] = glued[-1] + p
    else:
        glued.append(p)
merged = []
for p in glued:
    n = len(p)
    k = max(1, -(-n // 4))
    sizes = [n // k + (1 if j < n % k else 0) for j in range(k)]
    i = 0
    for sz in sizes:
        merged.append(p[i:i + sz]); i += sz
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

cap_y = clip.get("cap_y", cfg.get("cap_y", 1260))


def y_for(src_t):
    for w in shots:
        if w["a"] <= src_t < w["b"]:
            if "cap_y" in w:
                return w["cap_y"]
            if w.get("mode") == "blur":
                return 1500
            if w.get("mode") == "fs":
                return 1420
    return cap_y


def clean(t):
    return re.sub(r"[,.]+$", "", t).upper()


ev = []
for i, c in enumerate(merged):
    a, b = c[0]["a"], c[-1]["b"]
    nxt = merged[i + 1][0]["a"] if i + 1 < len(merged) else total
    b = min(max(b, a + 0.45), nxt - 0.02, total)
    text = " ".join(clean(w["t"]) for w in c).replace("  ", " ").strip()
    text = re.sub(r"\s+([?!])", r"\1", text).replace(" -", "-").replace(" %", "%")
    ev.append((a, b, y_for(c[0]["src"]), text))


def ass_t(t):
    cs = int(round(t * 100)); h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); s, cs = divmod(cs, 100)
    return f"{h}:{m:02}:{s:02}.{cs:02}"


ty = clip.get("title_y", 930)
ass = work / "captions.ass"
ass.write_text(
    "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n"
    "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
    "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
    f"Style: Cap,{FONT},86,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,8,3,5,60,60,0,1\n"
    f"Style: Title,{FONT},92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,9,4,8,60,60,0,1\n\n"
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
