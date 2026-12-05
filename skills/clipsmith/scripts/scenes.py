"""Hard cuts (scene changes) in a time range, to snap clip edges and layout switches onto real cuts.
Usage: python3 scenes.py <video> <start_s> <end_s> [threshold=0.3]"""
import re, subprocess, sys
src, s, e = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); th = sys.argv[4] if len(sys.argv) > 4 else "0.3"
r = subprocess.run(["ffmpeg", "-nostdin", "-ss", f"{s}", "-i", src, "-t", f"{e - s}", "-an", "-vf",
                    f"scale=320:-2,select='gt(scene,{th})',showinfo", "-f", "null", "-"], capture_output=True, text=True).stderr
for m in re.finditer(r"pts_time:([\d.]+)", r):
    print(f"{s + float(m.group(1)):.2f}")
