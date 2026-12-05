"""Print transcript words with exact timings in one or more windows (to place cut points and caption fixes).
Usage: python3 words.py <transcript.json> START END [START END ...]
The [start] of a word is the key used in reels.json "fix" (formatted to 2 decimals)."""
import json, sys
W = [w for w in json.load(open(sys.argv[1]))["words"] if w.get("type", "word") == "word"]
for a, b in zip(sys.argv[2::2], sys.argv[3::2]):
    print(f"--- {a}-{b}")
    print(" ".join(f"{w['text'].strip()}[{w['start']:.2f}-{w['end']:.2f}]" for w in W if float(a) <= w["start"] <= float(b)))
