# /// script
# dependencies = ["numpy"]
# ///
"""Loudness peaks: moments where the audio stays well above its local 90 s baseline (yelling, explosions = something happened).
Usage: uv run peaks.py <video> [top_n=40]   -> lines "seconds  H:MM:SS  +dB"  sorted by time"""
import subprocess, sys
import numpy as np
src = sys.argv[1]; top_n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
SR, WIN = 8000, 0.5
raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
n = int(SR * WIN); k = len(x) // n
db = 20 * np.log10(np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(1) + 1e-10))
B = int(90 / WIN); pad = np.pad(db, (B // 2, B // 2), mode="edge")
base = np.array([np.median(pad[i:i + B]) for i in range(len(db))])
S = int(3 / WIN); sus = np.convolve(db - base, np.ones(S) / S, mode="same")
picked = []
for i in np.argsort(-sus):
    t = i * WIN
    if all(abs(t - p) > 45 for p, _ in picked):
        picked.append((t, sus[i]))
    if len(picked) >= top_n:
        break
for t, v in sorted(picked):
    print(f"{t:9.1f}  {int(t)//3600}:{int(t)%3600//60:02}:{int(t)%60:02}  +{v:.1f} dB")
