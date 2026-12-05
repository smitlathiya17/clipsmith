# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["faster-whisper>=1.1", "numpy"]
# ///
"""Word-level transcript with local Whisper (free, offline).
Usage: uv run transcribe.py <video> <out.json> [--model small|medium|large-v3] [--language en]
Output: {"language": ..., "duration": ..., "words": [{"type": "word", "text": "hello", "start": 1.23, "end": 1.5}, ...]}
Audio is decoded with ffmpeg (avoids the PyAV/faster-whisper decode incompatibility).
"""
import argparse, json, subprocess, sys, time
import numpy as np
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("out")
ap.add_argument("--model", default="small"); ap.add_argument("--language", default=None)
ap.add_argument("--device", default="auto"); ap.add_argument("--compute-type", default="int8")
a = ap.parse_args()
raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", a.video, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
dur = len(audio) / 16000
print(f"audio {dur/60:.1f} min, model {a.model}", file=sys.stderr)
model = WhisperModel(a.model, device=a.device, compute_type=a.compute_type)
segs, info = model.transcribe(audio, language=a.language, word_timestamps=True, vad_filter=True)
words, t0 = [], time.time()
for seg in segs:
    for w in seg.words or []:
        words.append({"type": "word", "text": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)})
    print(f"\r{seg.end/60:6.1f}/{dur/60:.1f} min  ({time.time()-t0:.0f}s)", end="", file=sys.stderr)
print(file=sys.stderr)
json.dump({"language": info.language, "duration": dur, "words": words}, open(a.out, "w"))
print(f"{len(words)} words -> {a.out}")
