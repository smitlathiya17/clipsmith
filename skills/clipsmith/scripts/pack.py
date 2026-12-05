"""Readable transcript for picking clips: one line per phrase with [start-end] in source seconds and H:MM:SS.
Usage: python3 pack.py <transcript.json> <out.md> [--offset SECONDS]   (offset = add to times, e.g. stream part start)"""
import json, sys
src, out = sys.argv[1], sys.argv[2]
off = float(sys.argv[sys.argv.index("--offset") + 1]) if "--offset" in sys.argv else 0.0
W = [w for w in json.load(open(src))["words"] if w.get("type", "word") == "word"]
def hms(t): t = int(t + off); return f"{t//3600}:{t%3600//60:02}:{t%60:02}"
lines, cur = [], []
for i, w in enumerate(W):
    cur.append(w)
    nxt = W[i + 1] if i + 1 < len(W) else None
    if nxt is None or nxt["start"] - w["end"] > 0.8 or (w["text"][-1:] in ".?!" and len(cur) >= 6) or len(cur) >= 30:
        lines.append(f"[{cur[0]['start']:8.2f}-{cur[-1]['end']:8.2f}] {hms(cur[0]['start'])}  " + " ".join(x["text"] for x in cur))
        cur = []
open(out, "w").write("\n".join(lines) + "\n")
print(f"{len(lines)} lines -> {out}")
