"""Self-check one reel: filmstrip at start / internal cuts / layout switches / end, black frames, loudness.
Usage: check_v.py config.json <clip> <reel.mp4> <out.jpg>"""
import json, re, subprocess, sys

cfg_path, name, reel, out_jpg = sys.argv[1:5]
clip = json.load(open(cfg_path))["clips"][name]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", reel],
                           capture_output=True, text=True).stdout)
events, off = [], 0.0
for i, (s, e) in enumerate(clip["ranges"]):
    if i:
        events.append(off)
    for w in clip.get("windows", []):
        for t in (w["a"], w["b"]):
            if s < t < e:
                events.append(t - s + off)
    off += e - s
times = [0.05, 1.0, 1.9, 2.3] + [x for t in sorted(events) for x in (t - 0.2, t + 0.05, t + 0.4)] + [dur - 1.5, dur - 0.1]
times = [min(max(t, 0.0), dur - 0.05) for t in times]
args, fc, labels = [], [], ""
for i, t in enumerate(times):
    args += ["-ss", f"{t:.3f}", "-i", reel]
    fc.append(f"[{i}:v]trim=end_frame=1,scale=200:-2[f{i}]"); labels += f"[f{i}]"
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *args, "-filter_complex",
                ";".join(fc) + f";{labels}hstack={len(times)}", "-frames:v", "1", out_jpg], check=True)
black = subprocess.run(["ffmpeg", "-nostdin", "-i", reel, "-vf", "blackdetect=d=0.05:pix_th=0.08", "-an", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", black)
loud = subprocess.run(["ffmpeg", "-nostdin", "-i", reel, "-af", "ebur128=peak=true", "-f", "null", "-"],
                      capture_output=True, text=True).stderr
I = re.findall(r"I:\s+(-?[\d.]+) LUFS", loud)[-1]
TP = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", loud)[-1]
probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                        "-of", "csv=p=0", reel], capture_output=True, text=True).stdout.strip()
print(f"{name}: {dur:.2f}s {probe} | I {I} LUFS, TP {TP} dBTP | black: {blacks or 'none'} | "
      f"strip: {', '.join(f'{t:.2f}' for t in times)}")
